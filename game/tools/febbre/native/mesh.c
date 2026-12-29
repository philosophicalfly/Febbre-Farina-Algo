/* The heavy loops over triangles and land of the generator. Each does what the Python beside its call does, in the same
 * order of operations, so that both give the same numbers. Plain C11: no globals, no threads, no memory of its own. */
#include <math.h>
#include <stdint.h>

static double dot(const double *a, const double *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

/* Share of the sun a face takes (build_tracks.daylight), times the colours of sun and shade. */
static void light(const double *normal, const double sun[3], const double sun_col[3], const double amb[3], double *out) {
    double facing = dot(normal, sun), day = 0.8 * fmax(facing, 0.0) + 0.1 * (facing + 1.0);
    for (int c = 0; c < 3; c++) out[c] = amb[c] + sun_col[c] * day * 0.95;
}

/* Turns the triangles that must face `outward` (one entry for each of those) and lights those that are dull.
 * v: x y z r g b at each corner. */
void febbre_shade(double *v, int64_t triangles, const uint8_t *turned, const double *outward, const uint8_t *dull,
                  const double sun[3], const double sun_col[3], const double amb[3]) {
    for (int64_t t = 0; t < triangles; t++, v += 18) {
        if (!turned[t] && !dull[t]) continue;
        double a[3], b[3], n[3];
        for (int i = 0; i < 3; i++) a[i] = v[6 + i] - v[i], b[i] = v[12 + i] - v[i];
        for (int i = 0; i < 3; i++) n[i] = a[(i + 1) % 3] * b[(i + 2) % 3] - a[(i + 2) % 3] * b[(i + 1) % 3];
        if (turned[t]) {
            if (dot(n, outward) < 0) {
                for (int i = 0; i < 6; i++) {
                    double keep = v[6 + i];
                    v[6 + i] = v[12 + i];
                    v[12 + i] = keep;
                }
                for (int i = 0; i < 3; i++) n[i] = -n[i];
            }
            outward += 3;
        }
        if (dull[t]) {
            double size = fmax(sqrt(dot(n, n)), 1e-9), lit[3];
            for (int i = 0; i < 3; i++) n[i] /= size;
            light(n, sun, sun_col, amb, lit);
            for (int c = 0; c < 3; c++)
                for (int i = 0; i < 3; i++) v[6 * c + 3 + i] *= lit[i];
        }
    }
}

/* Triangles as the game reads them: colours on a finer scale for the dark, front faces clockwise; and their bounds. */
void febbre_pack(const double *v, int64_t triangles, float *out, double low[3], double high[3]) {
    static const int order[3] = {0, 2, 1};
    for (int i = 0; i < 3; i++) low[i] = INFINITY, high[i] = -INFINITY;
    for (int64_t t = 0; t < triangles; t++, v += 18)
        for (int c = 0; c < 3; c++, out += 6) {
            const double *from = v + 6 * order[c];
            for (int i = 0; i < 3; i++) {
                low[i] = from[i] < low[i] ? from[i] : low[i];
                high[i] = from[i] > high[i] ? from[i] : high[i];
                out[i] = (float)from[i];
                double shade = from[3 + i] / 1.6;
                out[3 + i] = (float)sqrt(shade < 0 ? 0 : shade > 1 ? 1 : shade);
            }
        }
}

/* preview.write: which triangles can be seen from the stretch (`samples` points of three), and the middle of each. */
void febbre_in_view(const float *v, int64_t triangles, const float *stretch, int32_t samples, const float centre[3], double radius,
                    float sight, float far, float big, float detail, float closer, uint8_t *seen, float *middle) {
    for (int64_t t = 0; t < triangles; t++, v += 18, middle += 3) {
        const float *corner[3] = {v, v + 6, v + 12};
        float edge = 0;
        for (int i = 0; i < 3; i++) middle[i] = (v[i] + v[6 + i] + v[12 + i]) / 3.0f;
        for (int c = 0; c < 3; c++) {
            const float *a = corner[c], *b = corner[(c + 1) % 3];
            float x = a[0] - b[0], y = a[1] - b[1], z = a[2] - b[2], size = sqrtf(x * x + y * y + z * z);
            edge = size > edge ? size : edge;
        }
        seen[t] = 0;
        double cx = middle[0] - centre[0], cz = middle[2] - centre[2], least = sqrt(cx * cx + cz * cz) - radius;
        if (least > far || edge < (least - closer) * detail) continue; /* not from any point of the circle round the stretch */
        float nearest = INFINITY;
        for (int s = 0; s < samples; s++) {
            float dx = middle[0] - stretch[3 * s], dz = middle[2] - stretch[3 * s + 2], d = dx * dx + dz * dz;
            nearest = d < nearest ? d : nearest;
        }
        float dist = sqrtf(nearest), beyond = dist - closer;
        seen[t] = edge > (beyond > 0 ? beyond : 0) * detail && (dist < sight || (edge > big && dist < far));
    }
}

/* What algo_tracks.intrusions has worked out about the road: squares of land with the samples that meet them. */
typedef struct {
    const double *pos, *hw, *fwd;          /* the road's samples */
    const int64_t *first, *samples;        /* where each square's samples begin in the list, and the list */
    const double *low, *high;              /* how low and how high the road runs round each square */
    const uint8_t *by_road;                /* wider squares: whether the road is near */
    double lo[2], square, cell, half, drive;
    int64_t wide, deep, cells_wide, cells_deep;
} Clearance;

/* How many points of the triangles, no further apart than about 2 m, stand inside the space a car can drive through.
 * v: triangles of corners `step` numbers long. */
int64_t febbre_intrusions(const double *v, int64_t triangles, int64_t step, const Clearance *c) {
    int64_t count = 0;
    for (int64_t t = 0; t < triangles; t++, v += 3 * step) {
        const double *p[3] = {v, v + step, v + 2 * step};
        double mid[3], reach = 0, longest = 0;
        for (int i = 0; i < 3; i++) mid[i] = (p[0][i] + p[1][i] + p[2][i]) / 3;
        double cx = floor((mid[0] - c->lo[0]) / c->cell), cz = floor((mid[2] - c->lo[1]) / c->cell);
        if (cx < 0 || cz < 0 || cx >= c->cells_wide || cz >= c->cells_deep || !c->by_road[(int64_t)cx * c->cells_deep + (int64_t)cz]) continue;
        for (int k = 0; k < 3; k++) reach = fmax(reach, fmax(fabs(p[k][0] - mid[0]), fabs(p[k][2] - mid[2])));
        int64_t at = (int64_t)((mid[0] - c->lo[0]) / c->square) * c->deep + (int64_t)((mid[2] - c->lo[1]) / c->square);
        double top = fmax(fmax(p[0][1], p[1][1]), p[2][1]), foot = fmin(fmin(p[0][1], p[1][1]), p[2][1]);
        if (reach <= 2 * c->square && !(top > c->low[at] + 0.16 && foot < c->high[at] + 5.5)) continue;
        for (int k = 0; k < 3; k++) {
            const double *a = p[k], *b = p[(k + 1) % 3];
            double x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2];
            longest = fmax(longest, sqrt(x * x + y * y + z * z));
        }
        int parts = (int)fmin(fmax(ceil(longest / 2.0), 1), 24);
        for (int i = 0; i <= parts; i++)
            for (int j = 0; j <= parts - i; j++) {
                double u = (double)i / parts, w = (double)j / parts, r = 1 - u - w, q[3];
                for (int k = 0; k < 3; k++) q[k] = r * p[0][k] + u * p[1][k] + w * p[2][k];
                double x = q[0] - c->lo[0], z = q[2] - c->lo[1];
                if (!(x > 0 && z > 0 && x < c->wide * c->square && z < c->deep * c->square)) continue;
                int64_t here = (int64_t)(x / c->square) * c->deep + (int64_t)(z / c->square);
                for (int64_t s = c->first[here]; s < c->first[here + 1]; s++) {
                    int64_t k = c->samples[s];
                    double rise = q[1] - c->pos[3 * k + 1];
                    if (!(rise > 0.16 && rise < 5.5)) continue;
                    double dx = q[0] - c->pos[3 * k], dz = q[2] - c->pos[3 * k + 2], fx = c->fwd[2 * k], fz = c->fwd[2 * k + 1];
                    if (fabs(dx * fx + dz * fz) <= c->half && fabs(dz * fx - dx * fz) < c->hw[k] - 0.3 + (rise > 0.75 ? c->drive : 0.0)) {
                        count++;
                        break;
                    }
                }
            }
    }
    return count;
}

/* One square of land (scenery.build) against `n` road samples x z y half-width: for each point the nearest sample, the metres
 * to the road's edge there and, up to `far`, the height of the smooth surface between roads and the lowest road beside it.
 * room: 2 n numbers. */
void febbre_beside_road(const double *xs, int32_t wide, const double *zs, int32_t deep, const double *road, int32_t n, double far, double verge,
                        double *room, int64_t *near, double *edge, double *under, double *lowest) {
    const double *px = road, *pz = road + n, *py = road + 2 * n, *hw = road + 3 * n;
    double *across = room, *d = room + n;
    for (int32_t j = 0; j < deep; j++) {
        for (int32_t k = 0; k < n; k++) across[k] = (zs[j] - pz[k]) * (zs[j] - pz[k]);
        for (int32_t i = 0; i < wide; i++, near++, edge++, under++, lowest++) {
            double least = INFINITY;
            for (int32_t k = 0; k < n; k++) {
                double x = xs[i] - px[k];
                d[k] = across[k] + x * x;
            }
            for (int32_t k = 0; k < n; k++) least = d[k] < least ? d[k] : least;
            int32_t at = 0;
            while (d[at] != least) at++;
            *near = at;
            *edge = sqrt(least) - hw[at];
            *under = 0, *lowest = INFINITY;
            if (*edge >= far) continue;
            double pull[4] = {0}, sum[4] = {0}, low = INFINITY;
            for (int32_t k = 0; k < n; k++) {
                double off = sqrt(d[k]) - hw[k], p = (off > 0 ? off : 0) + 3.0;
                p *= p;
                d[k] = 1.0 / (p * p);
                double height = off < verge + 4.0 ? py[k] - 0.5 : INFINITY;
                low = height < low ? height : low;
            }
            int32_t k = 0;
            for (; k + 4 <= n; k += 4)
                for (int l = 0; l < 4; l++) sum[l] += d[k + l], pull[l] += d[k + l] * py[k + l];
            for (; k < n; k++) sum[0] += d[k], pull[0] += d[k] * py[k];
            *under = (pull[0] + pull[1] + (pull[2] + pull[3])) / (sum[0] + sum[1] + (sum[2] + sum[3])) - 0.45;
            *lowest = low;
        }
    }
}

/* scenery.mesh_grid: a height grid as two lit triangles for each cell to keep (all first ones, then all second ones), and
 * the middle of each. lit: room for the light of every point. */
void febbre_grid(const double *x, const double *y, const double *z, const double *colour, const uint8_t *keep, int32_t deep, int32_t wide,
                    int64_t cells, const double sun[3], const double sun_col[3], const double amb[3], double *lit, double *out, double *middle) {
    double sx = x[1] - x[0], sz = z[wide] - z[0];
    for (int32_t j = 0; j < deep; j++)
        for (int32_t i = 0; i < wide; i++) {
            int64_t at = (int64_t)j * wide + i;
            double dx = i == 0 ? (y[at + 1] - y[at]) / sx : i == wide - 1 ? (y[at] - y[at - 1]) / sx : (y[at + 1] - y[at - 1]) / (2 * sx);
            double dz = j == 0 ? (y[at + wide] - y[at]) / sz : j == deep - 1 ? (y[at] - y[at - wide]) / sz : (y[at + wide] - y[at - wide]) / (2 * sz);
            double n[3] = {-dx, 1.0, -dz}, size = sqrt(dot(n, n)), shine[3];
            for (int k = 0; k < 3; k++) n[k] /= size;
            light(n, sun, sun_col, amb, shine);
            for (int k = 0; k < 3; k++) lit[3 * at + k] = colour[3 * at + k] * shine[k];
        }
    int64_t cell = 0;
    for (int32_t j = 0; j + 1 < deep; j++)
        for (int32_t i = 0; i + 1 < wide; i++) {
            if (!keep[(int64_t)j * (wide - 1) + i]) continue;
            int64_t at = (int64_t)j * wide + i, corner[2][3] = {{at, at + wide + 1, at + 1}, {at, at + wide, at + wide + 1}};
            for (int half = 0; half < 2; half++) {
                double *v = out + 18 * (cell + half * cells), *mid = middle + 3 * (cell + half * cells);
                for (int c = 0; c < 3; c++, v += 6) {
                    int64_t p = corner[half][c];
                    v[0] = x[p], v[1] = y[p], v[2] = z[p];
                    for (int k = 0; k < 3; k++) v[3 + k] = lit[3 * p + k];
                }
                v -= 18;
                for (int k = 0; k < 3; k++) mid[k] = (v[k] + v[6 + k] + v[12 + k]) / 3;
            }
            cell++;
        }
}

/* placer.Placer.clear: whether no road sample of `ids` lies within `need` metres (of its edge) of a floor. */
int32_t febbre_clear(const double *pos, const double *hw, const uint8_t *covered, const int64_t *ids, int64_t n, double x, double z, double ca, double sa,
                     double half_w, double half_d, double need, double under_cover) {
    for (int64_t k = 0; k < n; k++) {
        int64_t i = ids[k];
        double dx = pos[3 * i] - x, dz = pos[3 * i + 2] - z;
        double u = fmax(fabs(dx * ca - dz * sa) - half_w, 0), v = fmax(fabs(dx * sa + dz * ca) - half_d, 0);
        double away = sqrt(u * u + v * v) - hw[i];
        if (away < need || (covered[i] && away < under_cover)) return 0;
    }
    return 1;
}

/* placer.Placer.add: a model (three corners of x y z, and of r g b, a triangle) turned, sized and moved to its place. */
void febbre_stand(const double *model, const double *colours, int64_t triangles, double ca, double sa, double scale, const double at[3], double *out) {
    for (int64_t c = 0; c < 3 * triangles; c++, model += 3, colours += 3, out += 6) {
        out[0] = (model[0] * ca + model[2] * sa) * scale + at[0];
        out[1] = model[1] * scale + at[1];
        out[2] = (model[2] * ca - model[0] * sa) * scale + at[2];
        for (int k = 0; k < 3; k++) out[3 + k] = colours[k];
    }
}

/* shade_map.splat: raises `grid` to the highest point of the triangles in each texel. */
void febbre_splat(float *grid, int64_t rows, int64_t cols, const double *tris, int64_t triangles, double x0, double z0, double texel) {
    for (int64_t t = 0; t < triangles; t++, tris += 9) {
        double low_x = fmin(fmin(tris[0], tris[3]), tris[6]), high_x = fmax(fmax(tris[0], tris[3]), tris[6]);
        double low_z = fmin(fmin(tris[2], tris[5]), tris[8]), high_z = fmax(fmax(tris[2], tris[5]), tris[8]);
        if (high_x < x0 || high_z < z0 || low_x >= x0 + cols * texel || low_z >= z0 + rows * texel) continue;
        double longest = 0.0;
        for (int c = 0; c < 3; c++) {
            const double *a = tris + 3 * c, *b = tris + 3 * ((c + 2) % 3);
            double d[3] = {a[0] - b[0], a[1] - b[1], a[2] - b[2]};
            longest = fmax(longest, sqrt(dot(d, d)));
        }
        int k = (int)fmin(fmax(ceil(longest / (texel * 0.6)), 1.0), 256.0);
        for (int i = 0; i <= k; i++)
            for (int j = 0; j <= k - i; j++) {
                double u = (double)i / k, v = (double)j / k, w = 1.0 - (u + v), at[3];
                for (int x = 0; x < 3; x++) at[x] = w * tris[x] + u * tris[3 + x] + v * tris[6 + x];
                double col = floor((at[0] - x0) / texel), row = floor((at[2] - z0) / texel);
                if (col < 0 || col >= cols || row < 0 || row >= rows) continue;
                float *here = grid + (int64_t)row * cols + (int64_t)col;
                if (at[1] > *here) *here = (float)at[1];
            }
    }
}
