/* The search for a circuit (algo_tracks.py, `search`), done natively: which of up to 9000 tries wins.
 *
 * It throws the same dice and takes the same decisions as the Python code, step by step, but it does not hand back any
 * number of the lap: Python repeats the winning try itself. Its arithmetic may differ from numpy's in the last digits, so
 * wherever a decision is closer than such a difference could reach, it answers DOUBT and Python searches alone.
 *
 * Plain C11 with nothing but the maths library: no globals, no threads, no memory of its own, so that it builds anywhere. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include "exact.h"

#define PI 3.14159265358979323846
#define RAD (PI / 180.0)
#define TRIES 9000
#define PIECES 160
#define LONGEST 16384 /* samples of a lap */
#define RUN 8 /* samples */
#define FOUND 1
#define DOUBT 2

typedef struct { uint64_t count; int32_t has_half; uint32_t half; } Mark;
typedef struct {
    double shrink, min_r, apart, near_x, hard_radius, hard_under, window, closes, race;
    int32_t eight, musts, rests, must[8], rest[8];
} Plan;

/* The order of fast.MOTIFS. The first five are adjustable; SQUARE, MEDIUM and SWEEPER stay together. */
enum { HAIRPIN, SQUARE, MEDIUM, SWEEPER, KINK, CHICANE, ESSES, DOUBLE, TIGHTENING, OPENING, BAY };


/* a > b, unless they are too close to call */
static int over(int *doubt, double a, double b, double margin) {
    if (fabs(a - b) <= margin) *doubt = 1;
    return a > b;
}

static double whole(int *doubt, double x, double margin) { /* floor */
    if (fabs(x - nearbyint(x)) <= margin) *doubt = 1;
    return floor(x);
}

static double nearest(int *doubt, double x, double margin) {
    if (fabs(x - floor(x) - 0.5) <= margin) *doubt = 1;
    return nearbyint(x);
}

/* ------------------------------------------------------------------ dice: numpy's PCG64 */

typedef struct { uint64_t high, low; } Wide; /* 128 bits, which not every compiler has */
typedef struct { Wide state, inc; Mark mark; } Dice;

static uint64_t raw(Dice *d) {
    const uint64_t high = 0x2360ED051FC65DA4u, low = 0x4385DF649FCCF645u, a = d->state.low;
    uint64_t a0 = a & 0xFFFFFFFFu, a1 = a >> 32, b0 = low & 0xFFFFFFFFu, b1 = low >> 32;
    uint64_t mid = a1 * b0 + (a0 * b0 >> 32), other = a0 * b1 + (mid & 0xFFFFFFFFu);
    uint64_t top = a1 * b1 + (mid >> 32) + (other >> 32) + d->state.high * low + a * high;
    d->state.low = a * low + d->inc.low;
    d->state.high = top + d->inc.high + (d->state.low < d->inc.low);
    d->mark.count++;
    uint64_t x = d->state.high ^ d->state.low;
    unsigned turn = (unsigned)(d->state.high >> 58);
    return x >> turn | x << ((64 - turn) & 63);
}

static double chance(Dice *d) { return (double)(raw(d) >> 11) * 0x1p-53; }
static double uniform(Dice *d, double low, double high) { return low + (high - low) * chance(d); }

static int integers(Dice *d, int low, int high) {
    uint32_t size = (uint32_t)(high - low);
    if (size == 1) return low;
    for (;;) {
        uint64_t number;
        if (d->mark.has_half) {
            number = d->mark.half;
            d->mark.has_half = 0;
        } else {
            uint64_t both = raw(d);
            number = both & 0xFFFFFFFFu;
            d->mark.half = (uint32_t)(both >> 32);
            d->mark.has_half = 1;
        }
        number *= size;
        if ((number & 0xFFFFFFFFu) >= (1ULL << 32) % size) return low + (int)(number >> 32);
    }
}

/* ------------------------------------------------------------------ a lap in pieces */

static double clamp(double x, double low, double high) { return fmin(fmax(x, low), high); }

typedef struct { int corner; double size, r; } Piece; /* a corner: degrees and radius; a straight: metres */
typedef struct { int name, n; Piece part[8]; } Motif;

static Piece corner(double degrees, double r) { return (Piece){1, degrees, r}; }
static Piece straight(double metres) { return (Piece){0, metres, 0.0}; }

static void motif(Dice *d, Motif *m, int name, double way, double min_r) {
    double a, r, b, c;
    m->name = name;
    m->n = 0;
#define PART(p) m->part[m->n++] = (p)
#define SINGLE(low, high, r_low, r_high) a = way * uniform(d, low, high); r = uniform(d, r_low, r_high); PART(corner(a, r))
    switch (name) {
    case HAIRPIN: SINGLE(150, 180, min_r, 150); break;
    case SQUARE: SINGLE(75, 105, min_r, 165); break;
    case MEDIUM: SINGLE(45, 95, 150, 220); break;
    case SWEEPER: SINGLE(60, 130, 230, 320); break;
    case KINK: SINGLE(15, 32, 280, 450); break;
    case CHICANE:
        a = uniform(d, 36, 52);
        r = uniform(d, min_r, 150);
        PART(corner(way * a, r));
        PART(straight(uniform(d, 15, 40)));
        PART(corner(-way * a, r));
        break;
    case ESSES:
        for (int k = 0, n = integers(d, 3, 5); k < n; k++) {
            a = way * (k % 2 ? -1 : 1) * uniform(d, 38, 66);
            r = uniform(d, min_r, 190);
            PART(corner(a, r));
            PART(straight(uniform(d, 0, 25)));
        }
        m->n--;
        break;
    case DOUBLE:
        r = uniform(d, min_r, 165);
        PART(corner(way * uniform(d, 55, 75), r));
        PART(straight(uniform(d, 70, 120)));
        a = way * uniform(d, 55, 75);
        PART(corner(a, r * uniform(d, 0.9, 1.15)));
        break;
    default: /* one that tightens, or the same the other way about */
        for (int k = 0; k < 3; k++) {
            static const double low[] = {28, 34, 36}, high[] = {42, 50, 58}, r_high[] = {300, 190, 145};
            b = way * uniform(d, low[k], high[k]);
            c = uniform(d, k == 0 ? 240 : k == 1 ? 160 : min_r, r_high[k]);
            m->part[name == TIGHTENING ? k : 2 - k] = corner(b, c);
        }
        m->n = 3;
    }
}

static int adjustable(int name, double *low, double *high) {
    static const double range[][2] = {{130, 195}, {60, 125}, {30, 120}, {40, 160}, {10, 45}};
    if (name > KINK) return 0;
    *low = range[name][0];
    *high = range[name][1];
    return 1;
}

typedef struct { int n; Motif m[40]; } Side;
typedef struct { Side one, two; } Sides;

static void put(Dice *d, Side *s, int name, double way, double min_r) {
    int at = integers(d, 0, s->n + 1);
    memmove(&s->m[at + 1], &s->m[at], sizeof(Motif) * (size_t)(s->n - at));
    motif(d, &s->m[at], name, way, min_r);
    s->n++;
}

static int side(int *doubt, Dice *d, const Plan *p, Side *s, const int *must, int musts, int count, double target, int bay) {
    int names[40], n = 0;
    double way = target > 0 ? 1 : -1, low, high;
    s->n = 0;
    for (; n < musts; n++) names[n] = must[n];
    for (; n < count; n++) names[n] = p->rest[integers(d, 0, p->rests)];
    for (int k = 0; k < n; k++) {
        int against = names[k] >= SQUARE && names[k] <= SWEEPER && chance(d) < 0.15;
        put(d, s, names[k], against ? -way : way, p->min_r);
    }
    if (bay) put(d, s, BAY, -way, p->min_r);
    for (int extra = 0; extra < 4; extra++) {
        double left = 0;
        int free = 0;
        for (int k = 0; k < s->n; k++) free += adjustable(s->m[k].name, &low, &high);
        for (int step = 0; step < 6; step++) {
            left = target;
            for (int k = 0; k < s->n; k++)
                for (int j = 0; j < s->m[k].n; j++)
                    if (s->m[k].part[j].corner) left -= s->m[k].part[j].size;
            if (!over(doubt, fabs(left), 0.01, 1e-9) || !free) break;
            for (int k = 0; k < s->n; k++) {
                if (!adjustable(s->m[k].name, &low, &high)) continue;
                double *deg = &s->m[k].part[0].size, sign = copysign(1.0, *deg);
                *deg = sign * clamp(sign * *deg + sign * left / free, low, high);
            }
        }
        if (fabs(left) < 0.01) return 1;
        put(d, s, SQUARE + integers(d, 0, 3), left * way > 0 ? way : -way, p->min_r);
    }
    return 0;
}

typedef struct { int n, free, at[60]; double low[60], high[60]; Piece piece[PIECES]; } Lap;

static void add_straight(Dice *d, Lap *lap, double low, double high) {
    lap->at[lap->free] = lap->n;
    lap->low[lap->free] = low;
    lap->high[lap->free++] = high;
    lap->piece[lap->n++] = straight(uniform(d, low, high));
}

static void add_side(Dice *d, Lap *lap, const Side *s) {
    for (int k = 0; k < s->n; k++) {
        if (k) add_straight(d, lap, 20, 320);
        for (int j = 0; j < s->m[k].n; j++) lap->piece[lap->n++] = s->m[k].part[j];
    }
}

/* The straights' lengths, so that the lap closes at the length asked for. */
static int solve(int *doubt, Lap *lap, double total, double closes) {
    int n = lap->free;
    double arcs = 0, low = 0, high = 0;
    for (int k = 0, f = 0; k < lap->n; k++) {
        if (lap->piece[k].corner) arcs += lap->piece[k].r * fabs(lap->piece[k].size * RAD);
        else if (f < n && lap->at[f] == k) f++;
        else arcs += lap->piece[k].size;
    }
    for (int f = 0; f < n; f++) low += lap->low[f], high += lap->high[f];
    if (n < 3 || over(doubt, arcs + low, total, 1e-7) || over(doubt, total, arcs + high, 1e-7)) return 0;

    double heading = 0, a[2][60], b[3] = {0, 0, total - arcs}, x[60], g[3][60];
    double s = 0, c = 1;
    for (int k = 0, f = 0; k < lap->n; k++) {
        const Piece *p = &lap->piece[k];
        if (p->corner) {
            double turn = p->size * RAD, r = copysign(p->r, turn);
            heading += turn;
            double s2 = exact_sin(heading), c2 = exact_cos(heading);
            b[0] -= r * (s2 - s);
            b[1] -= r * (c - c2);
            s = s2, c = c2;
        } else if (f < n && lap->at[f] == k) {
            a[0][f] = c, a[1][f] = s, x[f++] = p->size;
        } else {
            b[0] -= p->size * c;
            b[1] -= p->size * s;
        }
    }
    /* no choice of straights reaches far enough some way: it cannot close */
    for (int w = 0; w < 24; w++) {
        double wx = exact_cos(w * PI / 12), wz = exact_sin(w * PI / 12);
        for (int j = -2; j <= 2; j++) {
            double k = j * 0.5, most = 0;
            for (int f = 0; f < n; f++) {
                double push = wx * a[0][f] + wz * a[1][f] + k;
                most += push > 0 ? push * lap->high[f] : push * lap->low[f];
            }
            if (most < wx * b[0] + wz * b[1] + k * b[2] - closes * (fabs(wx) + fabs(wz) + fabs(k)) - 1e-6) return 0;
        }
    }
    /* back and forth between lengths that close and lengths allowed; g: the pseudo-inverse, by its normal equations */
    double m[3][3] = {{0}};
    for (int f = 0; f < n; f++) {
        double v[3] = {a[0][f], a[1][f], 1.0};
        for (int i = 0; i < 3; i++)
            for (int j = 0; j < 3; j++) m[i][j] += v[i] * v[j];
    }
    double inv[3][3], det = 0;
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) {
            int p = (i + 1) % 3, q = (i + 2) % 3, u = (j + 1) % 3, v = (j + 2) % 3;
            inv[j][i] = m[p][u] * m[q][v] - m[p][v] * m[q][u];
        }
    for (int j = 0; j < 3; j++) det += m[0][j] * inv[j][0];
    if (fabs(det) < 1e-10) { /* all straights run in two directions: every lap ends in one plane, across `v` */
        int row = inv[1][1] > inv[0][0];
        if (inv[2][2] > inv[row][row]) row = 2;
        const double *v = inv[row];
        double off = fabs(v[0] * b[0] + v[1] * b[1] + v[2] * b[2]), size = fabs(v[0]) + fabs(v[1]) + fabs(v[2]);
        if (off < (closes + 1e-6) * size || size < 1e-6) *doubt = 1;
        return 0;
    }
    for (int i = 0; i < 3; i++)
        for (int f = 0; f < n; f++) g[i][f] = (inv[i][0] * a[0][f] + inv[i][1] * a[1][f] + inv[i][2]) / det;
    double e[3], worst;
    for (int to_go = 200;; to_go--) {
        e[0] = b[0], e[1] = b[1], e[2] = b[2];
        for (int f = 0; f < n; f++) e[0] -= a[0][f] * x[f], e[1] -= a[1][f] * x[f], e[2] -= x[f];
        worst = fmax(fmax(fabs(e[0]), fabs(e[1])), fabs(e[2]));
        if (!to_go) break;
        double change = 0;
        for (int f = 0; f < n; f++) {
            double was = x[f];
            x[f] = clamp(was + g[0][f] * e[0] + g[1][f] * e[1] + g[2][f] * e[2], lap->low[f], lap->high[f]);
            change += (x[f] - was) * (x[f] - was);
        }
        /* no later step is longer than this one, so this is as far as they can all go */
        double rest = to_go * sqrt(change * n);
        if (worst - rest > closes + 1e-6) return 0;
        if (rest < 1e-11) break;
    }
    if (over(doubt, worst, closes, 1e-6)) return 0;
    if (fabs(det) < 1e-5) *doubt = 1; /* its straights are nearly parallel: the lengths are not certain */
    for (int f = 0; f < n; f++) lap->piece[lap->at[f]].size = x[f];
    return 1;
}

/* How many motifs is worked out exactly as in Python, so there is no doubt about it. */
static int assemble(int *doubt, Dice *d, const Plan *p, Lap *lap, Sides *room, double total) {
    double scale = total / 3365.0, longer = clamp(scale, 0.75, 1.2);
    lap->n = lap->free = 0;
    if (!p->eight) {
        int count = (int)nearbyint(integers(d, 4, 7) * clamp(scale, 0.75, 1.6));
        int bay = chance(d) < 0.85;
        if (!side(doubt, d, p, &room->one, p->must, p->musts, count, 360.0, bay)) return 0;
        add_straight(d, lap, 450 * longer, 750 * longer);
        add_side(d, lap, &room->one);
        int k = integers(d, 1, lap->free);
        lap->low[k] = 250 * longer, lap->high[k] = 560 * longer;
    } else {
        int must[2][8], musts[2] = {0, 0}, sound = 1;
        for (int k = 0; k < p->musts; k++) must[k % 2][musts[k % 2]++] = p->must[k];
        double turn = uniform(d, 245, 290), more = clamp(scale, 1.0, 1.5);
        for (int k = 0; k < 2; k++) {
            int count = (int)nearbyint(integers(d, 2, 4) * more);
            int bay = chance(d) < 0.25;
            sound &= side(doubt, d, p, k ? &room->two : &room->one, must[k], musts[k], count, k ? -turn : turn, bay);
        }
        if (!sound) return 0;
        add_straight(d, lap, 300, 700);
        add_side(d, lap, &room->one);
        add_straight(d, lap, 300, 700);
        add_side(d, lap, &room->two);
    }
    return solve(doubt, lap, total, p->closes);
}

/* ------------------------------------------------------------------ the lap as points */

typedef struct { int n; double x[LONGEST + 1], z[LONGEST + 1]; } Line;

static void eased(double *k, double *work, int n) {
    for (int pass = 0; pass < 2; pass++) {
        memcpy(work, k + n - 8, 8 * sizeof(double));
        memcpy(work + 8, k, (size_t)n * sizeof(double));
        memcpy(work + 8 + n, k, 8 * sizeof(double));
        double sum = 0;
        for (int i = 0; i < 16; i++) sum += work[i];
        for (int i = 0; i < n; i++) {
            sum += work[i + 16];
            k[i] = sum / 17.0;
            sum -= work[i];
        }
    }
}

/* 1 and the lap, or 0 when it bends too sharply somewhere */
static int trace(int *doubt, const Lap *lap, double min_r, Line *line, double *k, double *work) {
    double at[PIECES + 1], turned[PIECES + 1];
    at[0] = turned[0] = 0;
    for (int i = 0; i < lap->n; i++) {
        const Piece *p = &lap->piece[i];
        at[i + 1] = at[i] + (p->corner ? p->r * fabs(p->size) * RAD : p->size);
        turned[i + 1] = turned[i] + (p->corner ? p->size * RAD : 0);
    }
    double total = at[lap->n], was = 0;
    int n = line->n = (int)nearest(doubt, total / 2.0, 1e-9);
    if (n > LONGEST) {
        *doubt = 1;
        return 0;
    }
    double ds = total / n;
    for (int i = 1, j = 0; i <= n; i++) {
        double here = i * ds, now;
        while (j < lap->n - 1 && at[j + 1] <= here) j++;
        now = i == n ? turned[lap->n] : turned[j] + (here - at[j]) * ((turned[j + 1] - turned[j]) / (at[j + 1] - at[j]));
        k[i - 1] = (now - was) / ds;
        was = now;
    }
    eased(k, work, n);
    double most = 0;
    for (int i = 0; i < n; i++) most = fmax(most, fabs(k[i]));
    if (over(doubt, most, 1.0 / (min_r - 1.0), 1e-11)) return 0;
    double heading = 0, x = 0, z = 0, c0 = 0, s0 = 0, mx = 0, mz = 0;
    for (int i = 0; i < n; i++) {
        heading += k[i] * ds;
        double c = exact_cos(heading), s = exact_sin(heading);
        if (i == 0) c0 = c, s0 = s;
        line->x[i] = x += c * ds;
        line->z[i] = z += s * ds;
    }
    double ox = line->x[n - 1] - line->x[0] + c0 * ds, oz = line->z[n - 1] - line->z[0] + s0 * ds;
    for (int i = 0; i < n; i++) {
        mx += line->x[i] -= ox * (i + 1) / n;
        mz += line->z[i] -= oz * (i + 1) / n;
    }
    for (int i = 0; i < n; i++) line->x[i] -= mx / n, line->z[i] -= mz / n;
    return 1;
}

static double bend(double a) { /* to -pi .. pi */
    a += PI;
    return a - 2 * PI * floor(a / (2 * PI)) - PI;
}

/* build_tracks.tighten; dh, net, gross and score: room to work in */
static void tighten(int *doubt, Line *line, const Plan *p, double *dh, double *net, double *gross, double *score) {
    int n = line->n, chosen = 0, mids[2];
    double *x = line->x, *z = line->z, step = 0, first = 0, turns[2];
    x[n] = x[0], z[n] = z[0];
    for (int i = 0; i < n; i++) step += sqrt((x[i + 1] - x[i]) * (x[i + 1] - x[i]) + (z[i + 1] - z[i]) * (z[i + 1] - z[i]));
    step /= n;
    double was = first = exact_atan2(z[1] - z[0], x[1] - x[0]);
    for (int i = 0; i < n; i++) {
        double now = i == n - 1 ? first : exact_atan2(z[i + 2] - z[i + 1], x[i + 2] - x[i + 1]);
        dh[i] = bend(now - was);
        was = now;
    }
    int w = (int)whole(doubt, p->window / step, 1e-9);
    net[0] = gross[0] = 0;
    for (int i = 0; i < n + w; i++) {
        net[i + 1] = net[i] + dh[i % n];
        gross[i + 1] = gross[i] + fabs(dh[i % n]);
    }
    for (int i = 0; i < n; i++) {
        double turn = fabs(net[i + w] - net[i]);
        score[i] = over(doubt, turn, 200 * RAD + 1e-6, 1e-10) ? -INFINITY : turn - 2.0 * (gross[i + w] - gross[i] - turn);
    }
    int runs[2];
    while (chosen < 2) { /* the best stretch that fits, the first of equals */
        double best = (chosen ? 80 : 50) * RAD;
        int fits = 0;
        for (int i = 0; i < n; i++) {
            if (fits ? score[i] <= best : !over(doubt, score[i], best, 1e-10)) continue;
            double turn = net[i + w] - net[i], half = (gross[i + w] - gross[i]) / 2;
            int low = i, high = i + w - 1; /* the sample where half of its turning is done */
            while (low < high) {
                int middle = (low + high) / 2;
                if (gross[middle + 1] - gross[i] < half) low = middle + 1;
                else high = middle;
            }
            if (fabs(gross[low + 1] - gross[i] - half) < 1e-10 || fabs(gross[low] - gross[i] - half) < 1e-10) *doubt = 1;
            int mid = low % n;
            if (over(doubt, fabs(turn), 200 * RAD, 1e-10)) continue;
            if (chosen) {
                int gap = abs(mid - mids[0]);
                if (over(doubt, 500.0, (gap < n - gap ? gap : n - gap) * step, 1e-8)) continue;
            }
            fits = 1, best = score[i];
            mids[chosen] = mid, runs[chosen] = i, turns[chosen] = turn;
        }
        if (!fits) break;
        int mid = mids[chosen++];
        for (int k = 0; k < n; k++) { /* no stretch wholly within 500 m of this corner can be the other one */
            double apart = fabs(k + w / 2.0 - mid);
            apart = fmin(apart, fabs(n - apart));
            if ((apart + w / 2.0 + 2) * step < 500.0) score[k] = -INFINITY;
        }
    }
    if (!chosen) return;
    for (int c = 0; c < chosen; c++) {
        for (int k = 0; k < w; k++) dh[(runs[c] + k) % n] = 0;
        int width = (int)nearest(doubt, fabs(turns[c]) * p->hard_radius / step, 1e-9);
        if (width < 8) width = 8;
        for (int k = 0; k < width + 5; k++) { /* flat, its ends eased over five samples */
            int from = k - 2 < 2 ? 2 : k - 2, to = k + 2 > width + 1 ? width + 1 : k + 2;
            if (to >= from) dh[((mids[c] - width / 2 - 2 + k) % n + n) % n] += turns[c] * ((to - from + 1) / 5.0) / width;
        }
    }
    double heading = first, px = 0, pz = 0, mx = 0, mz = 0, wx = 0, wz = 0;
    for (int i = 0; i < n; i++) wx += x[i], wz += z[i];
    for (int i = 0; i < n; i++) {
        x[i] = px, z[i] = pz;
        px += exact_cos(heading) * step, pz += exact_sin(heading) * step;
        heading += dh[i];
    }
    for (int i = 0; i < n; i++) {
        mx += x[i] -= px * i / n;
        mz += z[i] -= pz * i / n;
    }
    for (int i = 0; i < n; i++) x[i] += (wx - mx) / n, z[i] += (wz - mz) / n;
}

/* The closed line again, every 2 m; its length. */
static double resample(int *doubt, const Line *from, Line *to, double *d) {
    int n = from->n;
    const double *x = from->x, *z = from->z;
    d[0] = 0;
    for (int i = 0; i < n; i++) {
        int j = i + 1 < n ? i + 1 : 0;
        d[i + 1] = d[i] + sqrt((x[j] - x[i]) * (x[j] - x[i]) + (z[j] - z[i]) * (z[j] - z[i]));
    }
    to->n = (int)whole(doubt, d[n] / 2.0, 1e-9);
    if (to->n > LONGEST) to->n = LONGEST, *doubt = 1;
    for (int i = 0, j = 0; i < to->n; i++) {
        double here = i * d[n] / to->n;
        while (j < n - 1 && d[j + 1] <= here) j++;
        double t = (here - d[j]) / (d[j + 1] - d[j]);
        int k = j + 1 < n ? j + 1 : 0;
        to->x[i] = x[j] + (x[k] - x[j]) * t;
        to->z[i] = z[j] + (z[k] - z[j]) * t;
    }
    return d[n];
}

static int hard_corners(int *doubt, const Line *l, double step, double under) {
    int n = l->n, first = -1, last = -1, count = 0;
    double least = 6 * step / under;
    for (int i = 0; i < n; i++) {
        int a = i >= 6 ? i - 6 : i - 6 + n, b = i + 6 < n ? i + 6 : i + 6 - n;
        double bx = l->x[i] - l->x[a], bz = l->z[i] - l->z[a], fx = l->x[b] - l->x[i], fz = l->z[b] - l->z[i];
        double across = fabs(bx * fz - bz * fx), ahead = bx * fx + bz * fz;
        if (across < 0.7 * least * ahead) continue; /* the tangent of a turn this small is no more than that */
        double turn = exact_atan2(across, ahead);
        if (!over(doubt, under, 6 * step / fmax(turn, 1e-6), 1e-7)) continue;
        if (first < 0) first = i;
        else count += over(doubt, (i - last) * step, 100.0, 1e-9);
        last = i;
    }
    if (first < 0) return 0;
    count += over(doubt, (first + n - last) * step, 100.0, 1e-9);
    return count ? count : 1;
}

/* ------------------------------------------------------------------ is it sound? */

static double arc_gap(double a, double b, double length) {
    double d = fabs(a - b);
    return fmin(d, length - d);
}

static double widest(const Line *l) { /* the longest piece between two samples */
    double most = 0;
    for (int i = 0; i < l->n; i++) {
        int j = i + 1 < l->n ? i + 1 : 0;
        double dx = l->x[j] - l->x[i], dz = l->z[j] - l->z[i];
        most = fmax(most, dx * dx + dz * dz);
    }
    return sqrt(most) + 1e-9;
}

static int separated(int *doubt, const Line *l, double length, const int *cross, double apart, double near_x) {
    int n = l->n;
    double step = widest(l), metre = length / n;
    for (int i = 0; i < n; i++)
        for (int j = i + (int)(230.0 / metre); j < n;) {
            double dx = l->x[j] - l->x[i], dz = l->z[j] - l->z[i], dist = sqrt(dx * dx + dz * dz);
            if (dist > apart + 1e-8) { /* no sample before this one can be nearer */
                int skip = (int)((dist - apart) / step);
                j += skip > 1 ? skip : 1;
                continue;
            }
            if (over(doubt, apart, dist, 1e-8) && over(doubt, arc_gap(i * metre, j * metre, length), 230.0, 1e-8)) {
                if (!cross) return 0;
                int in[2][2];
                for (int c = 0; c < 2; c++) {
                    in[0][c] = over(doubt, near_x, arc_gap(i * metre, cross[c] * metre, length), 1e-8);
                    in[1][c] = over(doubt, near_x, arc_gap(j * metre, cross[c] * metre, length), 1e-8);
                }
                if (!((in[0][0] && in[1][1]) || (in[0][1] && in[1][0]))) return 0;
            }
            j++;
        }
    return 1;
}

/* How often the line crosses itself, up to two; where, and the angle in degrees, of the last found. */
static int crossings(int *doubt, const Line *l, int *at, double *angle) {
    int n = l->n, found = 0;
    double step = widest(l), reach = 2 * step + 1;
    for (int from = 0; from < n; from += RUN)
    for (int to = from; to < n; to += RUN) { /* runs of samples first, by their first ones */
        double rx = l->x[to] - l->x[from], rz = l->z[to] - l->z[from], far = reach + 2 * RUN * step;
        if (rx * rx + rz * rz > far * far) continue;
        for (int i = from; i < from + RUN && i < n; i++)
        for (int j = to > i + 2 ? to : i + 2; j < to + RUN && j < n - (i == 0); j++) {
            double ax = l->x[j] - l->x[i], az = l->z[j] - l->z[i];
            if (ax * ax + az * az > reach * reach) continue;
            int i2 = i + 1, j2 = j + 1 < n ? j + 1 : 0;
            double x1 = l->x[i2] - l->x[i], z1 = l->z[i2] - l->z[i], x2 = l->x[j2] - l->x[j], z2 = l->z[j2] - l->z[j];
            double den = x1 * z2 - z1 * x2, t = (ax * z2 - az * x2) / den, u = (ax * z1 - az * x1) / den;
            if (fabs(den) > 0.9e-9 && t > -1e-6 && t < 1 + 1e-6 && u > -1e-6 && u < 1 + 1e-6) {
                if (fabs(den) < 1e-6 || fabs(t) < 1e-6 || fabs(t - 1) < 1e-6 || fabs(u) < 1e-6 || fabs(u - 1) < 1e-6) *doubt = 1;
                double c = fabs(x1 * x2 + z1 * z2) / (sqrt(x1 * x1 + z1 * z1) * sqrt(x2 * x2 + z2 * z2));
                *angle = exact_acos(fmin(c, 1.0)) / RAD;
                at[0] = i, at[1] = j;
                if (++found == 2) return 2;
            }
        }
    }
    return found;
}

/* Whether the road runs nearly straight 80 m either side of a sample. */
static int straight_at(int *doubt, const Line *l, int c, double metre) {
    int n = l->n;
    double was = 0;
    for (int i = c - 40; i <= c + 41; i++) {
        int a = (i % n + n) % n, b = (a + 1) % n;
        double h = exact_atan2(l->z[b] - l->z[a], l->x[b] - l->x[a]);
        if (i > c - 40 && over(doubt, fabs(bend(h - was)) / metre, 1.0 / 220.0, 1e-9)) return 0;
        was = h;
    }
    return 1;
}

/* ------------------------------------------------------------------ how much there is to drive */

typedef struct {
    Line drawn, flat, even, coarse;
    double k[LONGEST + 1], work[4][2 * LONGEST + 64];
    int order[LONGEST / 6 + 2], hull[LONGEST / 3 + 8];
    Lap lap;
    Sides sides;
} Room;

static double hull_area(const Line *l, int *order, int *hull) {
    int m = 0, n = 0;
    for (int i = 0; i < l->n; i += 6) order[m++] = i;
#define BEFORE(a, b) (l->x[a] < l->x[b] || (l->x[a] == l->x[b] && l->z[a] < l->z[b]))
    for (int gap = m / 2; gap > 0; gap = gap == 2 ? 1 : (int)(gap / 2.2)) /* shell sort */
        for (int i = gap; i < m; i++) {
            int v = order[i], j = i;
            for (; j >= gap && BEFORE(v, order[j - gap]); j -= gap) order[j] = order[j - gap];
            order[j] = v;
        }
    for (int half = 0, floor_ = 0; half < 2; half++, floor_ = n - 1)
        for (int i = 0; i < m; i++) {
            int c = order[half ? m - 1 - i : i];
            while (n >= floor_ + 2) {
                int a = hull[n - 2], b = hull[n - 1];
                if ((l->x[b] - l->x[a]) * (l->z[c] - l->z[a]) - (l->z[b] - l->z[a]) * (l->x[c] - l->x[a]) > 0) break;
                n--;
            }
            hull[n++] = c;
        }
    double area = 0;
    for (int i = 0; i < n; i++) {
        int a = hull[i], b = hull[(i + 1) % n];
        area += l->x[a] * l->z[b] - l->z[a] * l->x[b];
    }
    return fabs(area) / 2;
}

static double interest(int *doubt, const Line *l, const double *k, const Lap *lap, Room *room) {
    int n = l->n, bands[7] = {0}, changes = 0, corners = 0, straights = 0;
    double entropy = 0, longest = 0, first = 0, was = 0;
    for (int i = 0; i < n; i++) {
        double a = fabs(k[i]);
        int band = !over(doubt, 1.0 / 600, a, 1e-13) + !over(doubt, 1.0 / 220, a, 1e-13) + !over(doubt, 1.0 / 140, a, 1e-13);
        bands[k[i] >= 0 ? 3 + band : 3 - band]++;
        straights += band == 0;
    }
    for (int i = 0; i < 7; i++)
        if (bands[i]) entropy -= (double)bands[i] / n * exact_log((double)bands[i] / n);
    for (int i = 0; i < lap->n; i++) {
        double size = lap->piece[i].size;
        if (!lap->piece[i].corner) {
            longest = fmax(longest, size);
            continue;
        }
        if (corners++) changes += was * size < 0;
        else first = size;
        was = size;
    }
    changes += was * first < 0;
    double area = 0, xx = 0, xz = 0, zz = 0;
    for (int i = 0; i < n; i++) {
        int j = i + 1 < n ? i + 1 : 0;
        area += l->x[i] * l->z[j] - l->z[i] * l->x[j];
        xx += l->x[i] * l->x[i], xz += l->x[i] * l->z[i], zz += l->z[i] * l->z[i];
    }
    double bays = 1.0 - fmin(fabs(area) / 2 / hull_area(l, room->order, room->hull), 1.0);
    double mid = (xx + zz) / 2, off = sqrt((xx - zz) * (xx - zz) / 4 + xz * xz);
    double span = sqrt((mid + off) / (mid - off));
    return 2.0 * entropy + 0.25 * fmin(changes, 8) + fmin(longest, 650) / 260.0 + 7.0 * fmin(bays, 0.30)
        - 4.0 * fabs((double)straights / n - 0.40) - 0.8 * fmax(span - 2.2, 0.0);
}

/* ------------------------------------------------------------------ the search */

/* How many bytes of room a search needs. */
size_t febbre_search_room(void) { return sizeof(Room); }

/* state: the generator's state and increment, high halves first. won: the dice before the winning try (as given: before the
 * first); end: after the last one. FOUND, 0 when no lap was sound, or DOUBT. */
int32_t febbre_search(const Plan *p, const uint64_t state[4], Mark *won, Mark *end, void *memory) {
    Room *room = memory;
    Line *drawn = &room->drawn, *flat = &room->flat, *even = &room->even, *coarse = &room->coarse;
    Dice d = {{state[0], state[1]}, {state[2], state[3]}, *won};
    double best = 0, angle = 0;
    int found = 0, doubtful = 0, *doubt = &doubtful, at[2] = {0, 0};
    for (int try = 0; try < TRIES && found < (p->eight ? 14 : 30) && !doubtful; try++) {
        Mark before = d.mark;
        double total = uniform(&d, 0.98, 1.02) * p->race / p->shrink;
        if (!assemble(doubt, &d, p, &room->lap, &room->sides, total)) continue;
        if (!trace(doubt, &room->lap, p->min_r, drawn, room->k, room->work[0])) continue;
        /* built smaller, then one or two corners sharpened into hard ones */
        flat->n = drawn->n;
        for (int i = 0; i < drawn->n; i++) flat->x[i] = drawn->x[i] * p->shrink, flat->z[i] = drawn->z[i] * p->shrink;
        tighten(doubt, flat, p, room->work[0], room->work[1], room->work[2], room->work[3]);
        double length = resample(doubt, flat, even, room->work[0]), metre = length / even->n;
        int hard = hard_corners(doubt, even, metre, p->hard_under);
        if (hard < 1 || hard > 2) continue;
        coarse->n = (even->n + 1) / 2;
        for (int i = 0; i < coarse->n; i++) coarse->x[i] = even->x[2 * i], coarse->z[i] = even->z[2 * i];
        if (!p->eight) {
            if (!separated(doubt, coarse, length, 0, p->apart, p->near_x) || crossings(doubt, coarse, at, &angle)) continue;
        } else {
            if (crossings(doubt, coarse, at, &angle) != 1 || over(doubt, 55.0, angle, 1e-7)) continue;
            if (arc_gap(2 * at[0], 2 * at[1], even->n) * 2.0 < 900.0) continue;
            if (!straight_at(doubt, even, 2 * at[0], metre) || !straight_at(doubt, even, 2 * at[1], metre)) continue;
            if (!separated(doubt, coarse, length, at, p->apart, p->near_x)) continue;
        }
        double score = interest(doubt, drawn, room->k, &room->lap, room);
        if (!found++ || over(doubt, score, best, 1e-9)) best = score, *won = before;
    }
    *end = d.mark;
    return doubtful ? DOUBT : found ? FOUND : 0;
}
