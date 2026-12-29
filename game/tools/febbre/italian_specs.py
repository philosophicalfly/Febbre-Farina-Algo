"""Shapes of the Italian cars, read by build_italians.py. All metres: x from the centre line,
y forward of mid-wheelbase (axles at +1.27 / -1.28), z above ground.

  wheelbase     the real car's; the finished body is fitted to it (Shape.fit)
  nose / tail   side profile of that end, (z, y) from the bumper's bottom up to the bonnet lip /
                the boot edge (or the top of a tailgate). This is the face the lamps sit on.
  sweep         (depth, power): how far the corners of that end fall back in the top view
  round         (nose, wing, dome): the front is one rounded shape. Radius of the edge between bonnet and
                face, radius of the edge between bonnet and flank, fall of the bonnet towards its sides
  nose_w/tail_w width of that end as a share of the car's width
  top           belt line from tail to nose as (y, z); it passes UNDER the glass
  wing          how far the wings rise over that line, (y, rise);  plan: width along the car, (y, share)
  waist         the fold along the flank, (y, z);  step: how far the metal steps in under it
  shoulder      height of the rounded edge between the top and the flank;  tuck: sills drawn in
  skirt         both ends are black up to this height;  clad: so are the flanks;  chin: not in front
  edge          that height at the very ends (0.045)
  flare         wheel arches pushed out;  arch_lip: thickness of a rolled lip round them
  roof          cabin outline (y, z) from the base of the rear glass to the base of the windscreen
  ledge         width of the shoulder left between the glass and the flank (0.045)
  taper         how far the feet of the front and rear pillars draw in (0.07, 0.07)
  rscreen       (share of the roof's width, y of the lower edge) of the rear glass (0.90, the whole slope)
  rtop          y of its upper edge (rglass)
  rglass/fglass where the roof flat starts / ends;  bow: bulge of the two screens in the top view
  cut_front/rear  openings cut into an end: (outline, depth, mirrored)
  front, rear   3D parts on the two ends, seen head on (italian_shapes.py)
  *_wrap        the same, but following the body round the corner
  top_parts     parts on bonnet and deck (x, y);  side_parts: on both flanks (y, z)
  bonnet_lamps  the real car has its headlamps on the bonnet
  bands         strips right round an end: (end, z0, z1, material, depth)
  lines         strips on both flanks: (material, width, depth, [(y, z)...])
  seams         thin strips on a view: (view, [(a, b)...], mirrored)
  wing_rear     rear wing (rear_wing in build_italians.py)
  buttresses    sections of the pillar on each side, (y, x, top, bottom)
  popup         open lamp lids (popup in build_italians.py)
"""
from italian_shapes import (M, P, badge, bars, between, box, lamp, mesh, oval, plate, projector, rings, round_lamp,
                            shrink, soft, sym, tail_round)

CARS = {}


def seam(view, pts, both=True):
    return (view, pts, both)


def rubbing(z0, z1, mat="Trim", depth=0.022, ends=("front", "rear")):
    return [(e, z0, z1, mat, depth) for e in ends]


def shut(z, ends=("front", "rear")):
    """The thin gap between a bumper and the body."""
    return rubbing(z - 0.006, z + 0.006, depth=0.004, ends=ends)


def ink(*line):
    """A drawn line that makes a fold in the metal readable from afar."""
    return ("Trim", 0.015, 0.005, list(line))


def repeater(y, z, mat="Accent"):
    return P(mat, 0.010, box(y - 0.045, z - 0.016, y + 0.045, z + 0.016, 0.012))


def fuel_flap(y, z, r=0.080):
    return P("Trim", 0.003, oval(y, z, r)) + P("Paint", 0.006, oval(y, z, r - 0.007))


# ------------------------------------------------------------------ Fido Cupola
# measured on the factory drawing: 4250 long, 966 front overhang, 1355 high
_coupe_slot = sym([(0.0, 0.628), (0.48, 0.622), (0.555, 0.600), (0.605, 0.555), (0.615, 0.512), (0.0, 0.505)])
_coupe_end_lamp = [(0.385, 0.618), (0.48, 0.614), (0.548, 0.593), (0.594, 0.553), (0.603, 0.522), (0.385, 0.515)]
_coupe_lamp = soft([(0.420, 2.030), (0.510, 2.018), (0.610, 1.965), (0.668, 1.890), (0.700, 1.655), (0.455, 1.730)], 1)
# a row of nine openings, narrower and leaning more towards the corners
_coupe_vents = [box(-0.070, 0.340, 0.070, 0.412, 0.010)] + [
    [(x0, 0.412), (x0 + 0.008, 0.340), (x1 + 0.008, 0.340), (x1, 0.412)]
    for x0, x1 in ((0.083, 0.190), (0.222, 0.277), (0.312, 0.357), (0.398, 0.424))]
CARS["fido_cupola"] = dict(
    paint="#1b3fa6", wheel="swirl", wheelbase=2.54, width=0.88, cabin=(0.79, 0.59),
    nose=[(0.19, 2.150), (0.24, 2.200), (0.32, 2.236), (0.42, 2.250), (0.52, 2.242), (0.60, 2.218), (0.65, 2.180), (0.695, 2.110), (0.735, 2.010)],
    sweep_f=(0.36, 2.2), nose_w=0.90, round=(0.20, 0.14, 0.050),
    tail=[(0.27, -1.93), (0.36, -2.02), (0.60, -2.045), (0.65, -2.005), (0.93, -2.01), (1.01, -1.93)],
    sweep_r=(0.22, 2.8), sill=0.21,
    top=[(-1.75, 1.03), (-1.20, 1.00), (-0.5, 0.955), (0.3, 0.940), (0.9, 0.945), (1.10, 0.940), (1.27, 0.922), (1.52, 0.880), (1.80, 0.805)],
    waist=[(-2.0, 0.66), (-1.28, 0.74), (0.0, 0.70), (1.27, 0.74), (2.1, 0.55)], shoulder=0.105, tuck=0.05,
    roof=[(-1.68, 1.02), (-1.30, 1.150), (-0.76, 1.310), (-0.30, 1.352), (0.0, 1.345), (0.24, 1.300), (0.55, 1.145), (0.93, 0.945)],
    rglass=-0.76, fglass=0.24, taper=(0.07, 0.0), rscreen=(0.84, -1.68),
    side=[[(-1.09, 1.025), (-0.82, 1.165), (-0.50, 1.250), (-0.53, 0.970)],
          [(-0.42, 0.965), (-0.38, 1.268), (-0.02, 1.272), (0.14, 1.240), (0.50, 1.075), (0.72, 0.965)]],
    doors=(0.84, -0.42),
    # the slashes over the wheel arches
    lines=[("Trim", 0.022, 0.006, [(-1.72, 0.860), (-1.28, 0.760), (-0.85, 0.620), (-0.42, 0.500)]),
           ("Trim", 0.022, 0.006, [(1.90, 0.590), (1.60, 0.680), (1.27, 0.755), (0.66, 0.830)]),
           ("Trim", 0.060, 0.010, [(-0.82, 0.255), (0.82, 0.255)])],
    side_parts=P("Chrome", 0.006, oval(-1.50, 0.885, 0.060)) + P("Paint", 0.010, oval(-1.50, 0.885, 0.048))
    + repeater(0.94, 0.665),
    bands=[("front", 0.198, 0.262, "Trim", 0.016), ("rear", 0.27, 0.315, "Trim", 0.010)] + shut(0.625, ("rear",)),
    bonnet_lamps=True,
    # one clear cover each side, two round lamps under it
    top_parts=P("Rubber", 0.004, _coupe_lamp, True) + P("Rim", 0.009, shrink(_coupe_lamp, 0.010), True)
    + rings(0.600, 1.850, ((0.062, "Chrome"), (0.052, "HeadLight"), (0.020, "Chrome")), 0.014, True)
    + rings(0.500, 1.925, ((0.052, "Chrome"), (0.043, "HeadLight"), (0.017, "Chrome")), 0.014, True)
    + P("Chrome", 0.006, [(-0.055, 2.015), (0.040, 2.015), (0.055, 2.080), (-0.040, 2.080)])
    + [p for k in range(5) for p in P("Glass", 0.010, [(0.016 * k - 0.046, 2.022), (0.016 * k - 0.036, 2.022),
                                                       (0.016 * k - 0.022, 2.073), (0.016 * k - 0.032, 2.073)])],
    cut_front=[(_coupe_slot, 0.045, False), (_coupe_vents[0], 0.05, False)] + [(v, 0.05, True) for v in _coupe_vents[1:]],
    front=(
        # one slim slot: the grille between two clear lamps with the indicators at their outer ends
        mesh(box(-0.37, 0.512, 0.37, 0.622), 0, 6, "Trim", 0.030, thick=0.008)
        + P("Chrome", 0.040, _coupe_end_lamp, True)
        + rings(0.440, 0.566, ((0.044, "Trim"), (0.039, "HeadLight"), (0.016, "Chrome")), 0.044, True)
        + P("Accent", 0.046, [(0.505, 0.600), (0.545, 0.586), (0.586, 0.551), (0.594, 0.527), (0.505, 0.524)], True)
        + plate(0.458, h=0.085, w=0.46)
    ),
    rear=(
        tail_round(0.640, 0.865, 0.074, edge="Trim") + tail_round(0.690, 0.715, 0.074, "Accent", edge="Trim")
        + plate(0.470) + badge(0.925, 0.030)
        + P("TailLight", 0.010, box(0.50, 0.385, 0.70, 0.415, 0.010), True)
        + P("Trim", 0.010, box(-0.10, 0.655, 0.10, 0.672, 0.006))
    ),
    seams=[seam("rear", [(0.535, 1.00), (0.535, 0.68), (0.0, 0.67)]), seam("top", [(0.0, -1.80), (0.56, -1.78)]),
           seam("top", [(0.56, 1.05), (0.475, 1.50), (0.435, 1.78), (0.395, 2.10)])],
    exhaust=[(-0.45, 0.055)],
)

# ------------------------------------------------------------------ Elfa GVT
# the front is measured on the factory drawing: 4285 long, 975 front overhang, 1318 high
_gvt_shield = [(0.0, 0.704), (0.075, 0.698), (0.128, 0.680), (0.138, 0.655), (0.120, 0.622), (0.045, 0.545), (0.0, 0.532)]
_gvt_slot = [(0.150, 0.548), (0.200, 0.561), (0.500, 0.563), (0.580, 0.552), (0.610, 0.532), (0.575, 0.504), (0.210, 0.498), (0.165, 0.515)]
_gvt_duct = sym([(0.0, 0.425), (0.40, 0.425), (0.445, 0.405), (0.425, 0.350), (0.0, 0.346)])
_gvt_lip = sym([(0.0, 0.298), (0.40, 0.298), (0.37, 0.256), (0.0, 0.256)])
_gvt_side = soft([(0.500, 0.262), (0.490, 0.300), (0.690, 0.304), (0.715, 0.285), (0.690, 0.262)], 1)
_gvt_fog = soft([(0.500, 0.362), (0.520, 0.424), (0.730, 0.424), (0.765, 0.398), (0.745, 0.358)], 1)
CARS["elfa_gvt"] = dict(
    paint="#a80f1c", wheel="teledial", wheelbase=2.54, width=0.885, cabin=(0.80, 0.58),
    nose=[(0.17, 2.10), (0.32, 2.180), (0.42, 2.240), (0.48, 2.245), (0.53, 2.215), (0.58, 2.165), (0.72, 2.065), (0.785, 1.940)],
    sweep_f=(0.52, 3.4), nose_w=0.92, round=(0.15, 0.13, 0.050),
    tail=[(0.26, -1.93), (0.38, -2.03), (0.64, -2.055), (0.69, -2.02), (0.93, -1.985), (1.03, -1.93)],
    sweep_r=(0.26, 2.4), sill=0.21, clad=0.325, skirt=0.325, chin=True,
    top=[(-1.75, 1.055), (-1.20, 1.01), (-0.5, 0.950), (0.3, 0.915), (0.70, 0.915), (1.05, 0.915), (1.49, 0.866), (1.78, 0.816)],
    # the wedge: one fold from the front bumper up into the rear pillar
    waist=[(-2.0, 0.965), (-1.2, 0.945), (-0.3, 0.865), (0.6, 0.795), (1.27, 0.755), (1.75, 0.660), (2.1, 0.600)],
    step=0.016, shoulder=0.090, tuck=0.055,
    roof=[(-1.62, 1.045), (-1.20, 1.175), (-0.80, 1.265), (-0.35, 1.312), (0.05, 1.300), (0.36, 1.215), (0.62, 1.085), (0.98, 0.918)],
    rglass=-0.76, fglass=0.20,
    side=[[(-1.00, 1.025), (-0.84, 1.165), (-0.58, 1.225), (-0.52, 0.965)],
          [(-0.41, 0.955), (-0.44, 1.235), (-0.05, 1.240), (0.24, 1.165), (0.50, 1.030), (0.76, 0.905)]],
    doors=(0.84, -0.52),
    lines=[ink((1.92, 0.605), (1.75, 0.645), (1.27, 0.741), (0.6, 0.781), (-0.3, 0.851), (-1.2, 0.931))],
    side_parts=repeater(0.93, 0.70) + fuel_flap(-1.42, 0.80),
    # the shut line of the clamshell; black skirts under both bumpers
    bands=shut(0.590, ("front",)) + shut(0.665, ("rear",)),
    cut_front=[(_gvt_slot, 0.045, True), (_gvt_duct, 0.05, False), (_gvt_lip, 0.04, False), (_gvt_side, 0.03, True)],
    front=(
        # two small round lamps a side straight in the bonnet's edge, as on the real clamshell
        round_lamp(0.632, 0.648, 0.052, d=0.004, edge="Trim") + round_lamp(0.500, 0.648, 0.052, d=0.004, edge="Trim")
        # the painted V the shield sits in, running down between the slots
        + M("Trim", 0.006, [(0.0, 0.722), (0.10, 0.717), (0.158, 0.692), (0.164, 0.645), (0.135, 0.596), (0.060, 0.512), (0.0, 0.496)])
        + M("Paint", 0.014, [(0.0, 0.718), (0.10, 0.713), (0.153, 0.690), (0.159, 0.647), (0.131, 0.600), (0.058, 0.517), (0.0, 0.502)])
        + M("Chrome", 0.024, _gvt_shield) + P("Rubber", 0.028, shrink(sym(_gvt_shield), 0.010))
        + bars("Trim", 0.032, shrink(sym(_gvt_shield), 0.014), 7, 0.006)
        + badge(0.652, 0.032, core="Accent", d=0.034)
        + mesh(_gvt_slot, 5, 2, "Trim", 0.028, both=True, thick=0.008)
        + mesh(_gvt_duct, 7, 2, "Trim", 0.030, thick=0.007) + mesh(_gvt_lip, 5, 1, "Trim", 0.024, thick=0.007)
        + plate(0.392, h=0.105)
    ),
    front_wrap=lamp(_gvt_fog, 0.010, edge="Trim") + P("Chrome", 0.018, box(0.660, 0.370, 0.667, 0.414), True)
    + rings(0.590, 0.392, ((0.024, "Chrome"), (0.018, "HeadLight")), 0.018, True) + rings(0.705, 0.392, ((0.020, "Chrome"), (0.014, "Accent")), 0.018, True),
    rear=badge(0.950, 0.036, core="Accent") + plate(0.500),
    # one lamp right across the boot lid, clear for reversing a third of the way out
    rear_wrap=(
        P("Trim", 0.006, [(0.0, 0.860), (0.655, 0.852), (0.672, 0.838), (0.660, 0.738), (0.640, 0.728), (0.0, 0.720)], True)
        + P("TailLight", 0.012, [(0.0, 0.848), (0.648, 0.840), (0.660, 0.830), (0.648, 0.746), (0.632, 0.740), (0.0, 0.732)], True)
        + P("Chrome", 0.016, box(0.27, 0.742, 0.40, 0.836, 0.006), True)
        + bars("Trim", 0.018, box(0.27, 0.740, 0.65, 0.840), 5, 0.005, True, both=True)
        + P("Trim", 0.016, box(0.0, 0.785, 0.645, 0.790), True)
    ),
    wing_rear=dict(path=[(0.0, -1.80, 1.135), (0.45, -1.785, 1.130), (0.68, -1.755, 1.110), (0.78, -1.70, 1.055)],
                   chord=0.17, thick=0.032, mat="Paint", legs=[(0.60, -1.79, 1.11)], lamp=0.30),
    seams=[seam("rear", [(0.66, 1.02), (0.68, 0.72)]), seam("top", [(0.74, 0.96), (0.65, 1.15), (0.43, 1.65), (0.28, 1.88), (0.17, 2.05)])],
    exhaust=[(-0.50, 0.040), (-0.41, 0.040)],
)

# ------------------------------------------------------------------ Fido Bravata HT
_bravata_lamp = soft([(0.300, 0.592), (0.350, 0.668), (0.50, 0.690), (0.70, 0.698), (0.86, 0.686), (0.915, 0.645), (0.86, 0.602), (0.60, 0.588)])
_bravata_slot = soft([(0.085, 0.655), (0.235, 0.650), (0.255, 0.630), (0.225, 0.614), (0.085, 0.616)], 1)
_bravata_vent = [(0.270, 0.468), (0.560, 0.462), (0.575, 0.440), (0.555, 0.352), (0.270, 0.352)]
_bravata_mouth = sym([(0.0, 0.312), (0.50, 0.312), (0.47, 0.262), (0.0, 0.262)])
_bravata_tail = soft([(0.512, 0.780), (0.517, 0.742), (0.550, 0.720), (0.610, 0.712), (0.690, 0.716), (0.790, 0.742), (0.880, 0.790), (0.960, 0.850),
               (1.015, 0.905), (1.020, 0.945), (0.980, 0.967), (0.880, 0.972), (0.780, 0.970), (0.700, 0.955), (0.620, 0.910), (0.550, 0.845)], 1)
_bravata_handle = [(0.0, 0.800), (0.23, 0.786), (0.315, 0.758), (0.300, 0.702), (0.0, 0.692)]
CARS["fido_bravata"] = dict(
    paint="#c4161c", wheel="petal", wheelbase=2.54, width=0.875, cabin=(0.835, 0.62), ledge=0.015,
    nose=[(0.19, 2.02), (0.27, 2.10), (0.48, 2.125), (0.58, 2.100), (0.70, 2.035), (0.770, 1.91)],
    sweep_f=(0.42, 2.3), nose_w=0.90, round=(0.15, 0.13, 0.045),
    tail=[(0.25, -1.83), (0.36, -1.90), (0.57, -1.915), (0.62, -1.900), (0.65, -1.855), (0.86, -1.825), (1.02, -1.765), (1.37, -1.53)],
    sweep_r=(0.26, 2.4), sill=0.22,
    top=[(-1.60, 1.015), (-0.6, 0.970), (0.3, 0.935), (0.85, 0.920), (1.3, 0.875), (1.65, 0.820)],
    waist=[(-1.9, 0.72), (0.0, 0.70), (2.0, 0.62)], shoulder=0.090, tuck=0.035,
    roof=[(-1.66, 1.000), (-1.55, 1.20), (-1.43, 1.375), (-0.95, 1.425), (-0.30, 1.425), (0.12, 1.375), (0.36, 1.270), (0.90, 0.925)],
    rglass=-1.405, rscreen=(0.77, -1.66), fglass=0.16, bow=(0.12, 0.09), taper=(0.07, 0.0),
    side=[[(-0.44, 0.985), (-0.44, 1.345), (-1.08, 1.335), (-1.27, 1.130), (-1.20, 1.03), (-1.10, 1.00)],
          [(-0.33, 0.975), (-0.33, 1.350), (-0.06, 1.345), (0.16, 1.285), (0.70, 0.945)]],
    doors=(0.84, -0.42),
    lines=[("Trim", 0.060, 0.016, [(-0.78, 0.535), (0.84, 0.520)]),
           ("Paint", 0.110, 0.020, [(-0.84, 0.275), (0.84, 0.275)])],
    side_parts=repeater(1.02, 0.765) + fuel_flap(-1.42, 0.77),
    bands=shut(0.572, ("front",)) + rubbing(0.500, 0.535, depth=0.014, ends=("rear",)) + shut(0.612, ("rear",))
    + [("front", 0.188, 0.212, "Trim", 0.014)],
    cut_front=[(_bravata_mouth, 0.05, False), (_bravata_vent, 0.045, True), (_bravata_slot, 0.035, True)],
    front=(
        # two slots with the five slanted bars between them
        [p for k in range(5) for p in P("Chrome", 0.008, [(0.022 * k - 0.058, 0.612), (0.022 * k - 0.044, 0.612),
                                                          (0.022 * k - 0.030, 0.660), (0.022 * k - 0.044, 0.660)])]
        + mesh(_bravata_vent, 3, 3, "Paint", 0.040, both=True, thick=0.014)
        + mesh(_bravata_mouth, 7, 0, "Paint", 0.044, thick=0.016)
        + plate(0.430, w=0.48)
    ),
    front_wrap=(
        # one clear fluted glass: indicator, main bowl, side lamp
        lamp(_bravata_lamp, 0.012, edge="Trim")
        + P("Chrome", 0.019, soft([(0.440, 0.604), (0.455, 0.674), (0.725, 0.684), (0.755, 0.645), (0.725, 0.602)]), True)
        + rings(0.600, 0.643, ((0.036, "HeadLight"), (0.016, "Chrome")), 0.024, True)
        + bars("HeadLight", 0.023, box(0.455, 0.610, 0.745, 0.676), 9, 0.005, True, both=True)
        + P("Chrome", 0.019, soft([(0.785, 0.612), (0.785, 0.676), (0.855, 0.670), (0.885, 0.645), (0.850, 0.614)]), True)
        + P("Trim", 0.021, [(0.405, 0.596), (0.425, 0.680), (0.433, 0.680), (0.413, 0.596)], True)
        + P("Trim", 0.016, soft([(0.600, 0.506), (0.615, 0.540), (0.98, 0.540), (0.98, 0.506)], 1), True)
        + P("Trim", 0.006, oval(0.690, 0.405, 0.056), True) + round_lamp(0.690, 0.405, 0.042, d=0.010)
    ),
    rear=(
        # the pressed handle in the tailgate; plate and reflectors in the bumper
        P("Trim", 0.003, sym(_bravata_handle)) + P("Paint", 0.006, shrink(sym(_bravata_handle), 0.004))
        + P("Trim", 0.010, box(-0.13, 0.738, 0.13, 0.760, 0.010)) + plate(0.405)
        + rings(0.560, 0.445, ((0.040, "Trim"), (0.034, "Accent")), 0.006, True)
    ),
    # smoked teardrops leaning outwards round the corners, three round lamps in each
    rear_wrap=(
        P("Trim", 0.006, _bravata_tail, True) + P("Glass", 0.012, shrink(_bravata_tail, 0.010), True)
        + rings(0.750, 0.848, ((0.094, "TailLight"), (0.060, "Trim"), (0.056, "Accent"), (0.020, "TailLight")), 0.018, True)
        + rings(0.890, 0.900, ((0.042, "TailLight"), (0.018, "Trim"), (0.014, "TailLight")), 0.018, True)
        + rings(0.606, 0.778, ((0.044, "Chrome"), (0.018, "Trim"), (0.014, "Chrome")), 0.018, True)
    ),
    wing_rear=dict(path=[(0.0, -1.46, 1.415), (0.42, -1.45, 1.408), (0.55, -1.44, 1.385), (0.60, -1.45, 1.320)], chord=0.18, thick=0.040,
                   mat="Paint", legs=[], lamp=0.26),
    seams=[seam("rear", [(0.62, 0.99), (0.58, 0.66), (0.0, 0.64)]), seam("top", [(0.74, 1.00), (0.66, 1.50), (0.42, 1.88)])],
    exhaust=[(-0.45, 0.045)],
)

# ------------------------------------------------------------------ Lanza Cappa Coupé
_cappa_lamp = [(0.345, 0.565), (0.330, 0.690), (0.355, 0.735), (0.60, 0.728), (0.78, 0.712), (0.92, 0.670), (0.94, 0.610), (0.86, 0.572)]
_cappa_mouth = sym([(0.0, 0.385), (0.50, 0.385), (0.46, 0.280), (0.0, 0.275)])
_cappa_tail_in = [(0.415, 0.700), (0.395, 0.895), (0.565, 0.900), (0.605, 0.700)]
_cappa_tail_out = [(0.635, 0.700), (0.595, 0.900), (0.80, 0.905), (0.90, 0.870), (0.945, 0.790), (0.93, 0.705)]
CARS["lanza_cappa"] = dict(
    paint="#5a1222", wheel="vpairs", wheelbase=2.58, width=0.89, cabin=(0.80, 0.60),
    nose=[(0.21, 2.13), (0.30, 2.225), (0.52, 2.245), (0.57, 2.205), (0.72, 2.165), (0.775, 2.07)],
    sweep_f=(0.30, 2.6), nose_w=0.92,
    tail=[(0.27, -2.12), (0.38, -2.22), (0.60, -2.235), (0.65, -2.185), (0.93, -2.165), (1.01, -2.06)],
    sweep_r=(0.24, 2.6), sill=0.24,
    top=[(-1.75, 1.03), (-1.30, 1.01), (-0.5, 0.965), (0.3, 0.945), (0.95, 0.930), (1.4, 0.885), (1.8, 0.835)],
    waist=[(-2.2, 0.66), (0.0, 0.625), (2.2, 0.59)], step=0.012, shoulder=0.110, tuck=0.035,
    roof=[(-1.62, 1.02), (-1.20, 1.215), (-0.85, 1.345), (-0.40, 1.415), (0.05, 1.415), (0.32, 1.350), (0.58, 1.185), (0.96, 0.935)],
    rglass=-0.86, fglass=0.18, chrome_glass=True, bow=(0.12, 0.08),
    side=[[(-1.24, 1.045), (-0.98, 1.215), (-0.70, 1.320), (-0.54, 1.335), (-0.52, 0.99)],
          [(-0.45, 0.985), (-0.47, 1.340), (0.0, 1.335), (0.22, 1.270), (0.46, 1.110), (0.72, 0.955)]],
    doors=(0.84, -0.48),
    lines=[ink((2.05, 0.580), (0.0, 0.610), (-2.10, 0.645)), ("Trim", 0.050, 0.010, [(-0.84, 0.285), (0.84, 0.285)])],
    side_parts=P("Trim", 0.003, box(-1.62, 0.795, -1.47, 0.925, 0.02)) + P("Paint", 0.006, box(-1.613, 0.802, -1.477, 0.918, 0.018))
    + repeater(1.00, 0.695),
    bands=rubbing(0.500, 0.555, mat="Paint", depth=0.012) + rubbing(0.494, 0.502, depth=0.016) + shut(0.572, ("front",)) + shut(0.640, ("rear",))
    + [("front", 0.208, 0.235, "Trim", 0.016), ("rear", 0.270, 0.320, "Trim", 0.010)],
    cut_front=[(_cappa_mouth, 0.05, False)],
    front=(
        # the Lanza shield: a chrome frame, two barred halves and a spine
        M("Chrome", 0.020, [(0.0, 0.752), (0.20, 0.742), (0.300, 0.722), (0.315, 0.700), (0.265, 0.590), (0.235, 0.572), (0.0, 0.560)])
        + P("Rubber", 0.024, [(0.022, 0.724), (0.19, 0.718), (0.285, 0.702), (0.245, 0.602), (0.022, 0.588)], True)
        + bars("Chrome", 0.028, [(0.022, 0.724), (0.19, 0.718), (0.285, 0.702), (0.245, 0.602), (0.022, 0.588)], 10, 0.006, True, True)
        + P("Chrome", 0.032, box(-0.012, 0.572, 0.012, 0.735)) + badge(0.722, 0.032, d=0.034)
        + plate(0.440, depth=0.026)
        + mesh(_cappa_mouth, 0, 3, "Trim", 0.030)
    ),
    front_wrap=(
        lamp(_cappa_lamp, 0.012, edge="Trim")
        + P("Chrome", 0.017, box(0.375, 0.585, 0.565, 0.712, 0.020), True) + P("HeadLight", 0.021, box(0.387, 0.595, 0.553, 0.702, 0.018), True)
        + projector(0.645, 0.648, 0.046) + bars("Chrome", 0.024, box(0.39, 0.60, 0.55, 0.70), 4, 0.004, True, True)
        + P("Trim", 0.018, box(0.803, 0.584, 0.811, 0.693), True)
        + P("Paint", 0.022, box(0.44, 0.532, 0.54, 0.556, 0.010), True)
        + lamp(box(0.53, 0.300, 0.72, 0.375, 0.016), 0.010, edge="Trim") + P("Chrome", 0.018, box(0.62, 0.308, 0.627, 0.367), True)
    ),
    rear=(
        P("Chrome", 0.010, box(-0.575, 0.912, 0.575, 0.928, 0.004)) + plate(0.800, w=0.52) + badge(0.968, 0.032)
        + P("Trim", 0.010, oval(0.315, 0.800, 0.018))
    ),
    # inner and outer lamp with a chrome slash between them and a smoked middle
    rear_wrap=(
        P("Trim", 0.006, [(0.400, 0.688), (0.380, 0.908), (0.81, 0.915), (0.915, 0.880), (0.962, 0.790), (0.945, 0.692)], True)
        + P("TailLight", 0.012, _cappa_tail_in, True) + P("TailLight", 0.012, _cappa_tail_out, True)
        + P("Chrome", 0.018, [(0.610, 0.694), (0.572, 0.906), (0.590, 0.906), (0.630, 0.694)], True)
        + P("Glass", 0.016, [(0.408, 0.780), (0.402, 0.835), (0.578, 0.835), (0.589, 0.780)], True)
        + P("Glass", 0.016, [(0.619, 0.780), (0.608, 0.835), (0.925, 0.835), (0.940, 0.780)], True)
        + P("TailLight", 0.018, box(0.66, 0.510, 0.80, 0.545, 0.006), True)
    ),
    seams=[seam("rear", [(0.585, 1.00), (0.575, 0.93)]), seam("top", [(0.70, 1.05), (0.62, 1.60), (0.34, 2.05)])],
    exhaust=[(-0.50, 0.040), (-0.40, 0.040)],
)

# ------------------------------------------------------------------ Fido Maretta Weekend Turbo
_maretta_lamp = soft([(0.335, 0.586), (0.340, 0.640), (0.42, 0.680), (0.58, 0.700), (0.76, 0.704), (0.90, 0.688), (0.945, 0.645), (0.88, 0.600), (0.62, 0.582)])
_maretta_mouth = soft(sym([(0.0, 0.412), (0.50, 0.420), (0.560, 0.385), (0.46, 0.292), (0.28, 0.262), (0.0, 0.258)]), 1)
# the tail is measured on the factory drawing: a leaning tailgate, narrow at the top
_maretta_tail = soft([(0.665, 0.838), (0.745, 0.838), (0.820, 0.870), (0.865, 0.950), (0.860, 1.050), (0.815, 1.160), (0.745, 1.260),
               (0.665, 1.335), (0.605, 1.360), (0.585, 1.345), (0.605, 1.250), (0.635, 1.100), (0.655, 0.950)], 1)
_maretta_lens = shrink(_maretta_tail, 0.018)
CARS["fido_maretta"] = dict(
    paint="#9b1b20", wheel="curved", wheelbase=2.54, width=0.872, cabin=(0.855, 0.585), ledge=0.004,
    nose=[(0.19, 2.02), (0.28, 2.11), (0.50, 2.135), (0.56, 2.112), (0.70, 2.045), (0.768, 1.92)],
    sweep_f=(0.44, 2.3), nose_w=0.90, round=(0.15, 0.13, 0.045),
    tail=[(0.26, -2.17), (0.36, -2.265), (0.55, -2.285), (0.60, -2.235), (0.95, -2.19), (1.06, -2.14), (1.25, -2.01)],
    sweep_r=(0.26, 2.0), sill=0.22,
    wing=[(-2.30, 0.020), (-1.80, 0.020), (-1.40, 0.0), (2.30, 0.0)],
    top=[(-1.75, 0.955), (-1.20, 0.970), (-0.5, 0.965), (0.3, 0.945), (0.90, 0.930), (1.3, 0.880), (1.65, 0.823)],
    waist=[(-2.2, 0.74), (0.0, 0.72), (2.0, 0.62)], shoulder=0.090, edge=0.020, tuck=0.035,
    roof=[(-1.94, 0.95), (-1.915, 1.06), (-1.845, 1.25), (-1.787, 1.36), (-1.70, 1.430), (-1.55, 1.460), (-1.0, 1.485), (-0.2, 1.478), (0.18, 1.415),
          (0.42, 1.295), (0.95, 0.935)],
    rglass=-1.66, rtop=-1.810, rscreen=(0.80, -1.94), fglass=0.20, doors=(0.86, -0.30, -1.16), bow=(0.12, 0.25), taper=(0.07, 0.0),
    side=[[(-1.36, 1.02), (-1.74, 1.03), (-1.765, 1.075), (-1.64, 1.330), (-1.57, 1.365), (-1.17, 1.385)],
          [(-1.24, 1.01), (-1.04, 1.390), (-0.40, 1.395), (-0.36, 0.99)],
          [(-0.25, 0.985), (-0.27, 1.395), (0.0, 1.375), (0.20, 1.310), (0.74, 0.965)]],
    lines=[("Paint", 0.095, 0.014, [(-0.80, 0.520), (0.84, 0.505)]), ink((-0.80, 0.486), (0.84, 0.471)),
           ("Paint", 0.080, 0.016, [(-0.84, 0.265), (0.84, 0.265)])],
    side_parts=repeater(1.02, 0.765) + fuel_flap(-1.62, 0.80),
    # the Turbo's two louvred bonnet vents
    top_parts=P("Trim", 0.004, box(0.40, 1.24, 0.60, 1.52, 0.03), True)
    + P("Paint", 0.008, box(0.408, 1.248, 0.592, 1.512, 0.024), True)
    + [p for k in range(5) for p in P("Trim", 0.012, box(0.43, 1.280 + 0.047 * k, 0.57, 1.296 + 0.047 * k), True)],
    bands=shut(0.566, ("front",)) + shut(0.585, ("rear",)) + rubbing(0.505, 0.538, depth=0.012, ends=("rear",))
    + [("front", 0.188, 0.212, "Trim", 0.014), ("rear", 0.275, 0.350, "Trim", 0.014)],
    cut_front=[(_maretta_mouth, 0.055, False)],
    front=(
        # painted surround, two slots, the round badge
        P("Trim", 0.006, soft(sym([(0.0, 0.676), (0.29, 0.670), (0.322, 0.634), (0.29, 0.588), (0.0, 0.580)])))
        + P("Paint", 0.014, soft(shrink(sym([(0.0, 0.676), (0.29, 0.670), (0.322, 0.634), (0.29, 0.588), (0.0, 0.580)]), 0.005)))
        + P("Rubber", 0.018, soft([(0.060, 0.654), (0.265, 0.650), (0.290, 0.630), (0.260, 0.606), (0.060, 0.602)], 1), True)
        + bars("Trim", 0.022, [(0.070, 0.650), (0.27, 0.650), (0.290, 0.634), (0.265, 0.608), (0.070, 0.602)], 2, 0.007, both=True)
        + badge(0.627, 0.050, d=0.020)
        + mesh(_maretta_mouth, 5, 3, "Trim", 0.032, thick=0.007)
        + plate(0.430)
    ),
    front_wrap=(
        # dark housing under one glass: ribbed main beam, round dipped lens, small indicator at the corner
        lamp(_maretta_lamp, 0.012, "Glass", "Trim")
        + P("Chrome", 0.018, soft([(0.375, 0.602), (0.385, 0.640), (0.45, 0.674), (0.585, 0.688), (0.600, 0.645), (0.585, 0.598)]), True)
        + bars("HeadLight", 0.022, [(0.40, 0.606), (0.40, 0.640), (0.45, 0.666), (0.578, 0.680), (0.578, 0.604)], 6, 0.007, True, both=True)
        + rings(0.690, 0.644, ((0.050, "Chrome"), (0.042, "Trim"), (0.036, "HeadLight"), (0.018, "Chrome")), 0.018, True)
        + rings(0.835, 0.645, ((0.036, "Chrome"), (0.030, "HeadLight"), (0.014, "Accent")), 0.018, True)
        + P("Trim", 0.016, soft([(0.440, 0.500), (0.455, 0.532), (0.98, 0.532), (0.98, 0.500)], 1), True)
        + P("Paint", 0.022, box(0.46, 0.545, 0.58, 0.570, 0.010), True)
        + P("Trim", 0.006, oval(0.715, 0.385, 0.068), True) + round_lamp(0.715, 0.385, 0.052, d=0.010)
    ),
    rear=(
        # the black foot of the rear window; the handle's hood and the plate's recess under it
        P("Trim", 0.032, [(-0.635, 0.840), (0.635, 0.840), (0.620, 0.975), (-0.620, 0.975)])
        + M("Paint", 0.042, [(0.0, 0.900), (0.18, 0.896), (0.29, 0.875), (0.345, 0.835), (0.0, 0.828)])
        + M("Trim", 0.004, [(0.0, 0.834), (0.335, 0.834), (0.310, 0.680), (0.275, 0.662), (0.0, 0.662)])
        + badge(0.865, 0.026, d=0.046) + plate(0.745)
        + P("TailLight", 0.018, box(-0.26, 1.338, 0.26, 1.362, 0.006))
        + P("TailLight", 0.010, box(0.62, 0.430, 0.76, 0.468, 0.014), True)
    ),
    # tall lamps up the pillars in their dark housing
    rear_wrap=(
        P("Trim", 0.020, _maretta_tail, True)
        + P("TailLight", 0.032, soft(between(_maretta_lens, 1.085, 1.32), 1), True)
        + P("Accent", 0.032, soft(between(_maretta_lens, 0.990, 1.070), 1), True)
        + P("Chrome", 0.032, soft(between(_maretta_lens, 0.80, 0.968), 1), True)
    ),
    rails=(-1.72, -0.06, 0.50),
    seams=[seam("rear", [(0.500, 1.385), (0.560, 1.250), (0.635, 0.960), (0.645, 0.830), (0.645, 0.590)]), seam("top", [(0.75, 1.02), (0.68, 1.50), (0.42, 1.90)])],
    exhaust=[(-0.45, 0.045)],
)

# ------------------------------------------------------------------ Elfa 561
_156_lamp = soft([(0.460, 0.602), (0.490, 0.662), (0.62, 0.690), (0.78, 0.692), (0.905, 0.672), (0.935, 0.635), (0.89, 0.604), (0.70, 0.590)])
_156_brow = [(0.165, 0.668), (0.33, 0.678), (0.50, 0.690), (0.470, 0.632), (0.33, 0.632), (0.155, 0.638)]
_156_shield = [(0.0, 0.714), (0.085, 0.710), (0.148, 0.692), (0.155, 0.662), (0.115, 0.520), (0.050, 0.395), (0.0, 0.365)]
_156_mouth = [(0.095, 0.420), (0.42, 0.420), (0.40, 0.300), (0.0, 0.285), (0.0, 0.340), (0.060, 0.370)]
_156_tail = soft([(0.350, 0.860), (0.48, 0.895), (0.70, 0.910), (0.90, 0.900), (0.965, 0.860), (0.94, 0.812), (0.75, 0.796), (0.45, 0.805)], 1)
CARS["elfa_561"] = dict(
    paint="#b5121b", wheel="rings", wheelbase=2.595, width=0.88, cabin=(0.80, 0.595),
    nose=[(0.19, 2.08), (0.28, 2.17), (0.46, 2.200), (0.58, 2.175), (0.69, 2.105), (0.760, 1.98)],
    sweep_f=(0.46, 2.2), nose_w=0.90, round=(0.18, 0.12, 0.050),
    tail=[(0.26, -2.02), (0.38, -2.115), (0.63, -2.125), (0.69, -2.075), (0.93, -2.055), (1.035, -1.96)],
    sweep_r=(0.30, 2.3), sill=0.21,
    top=[(-1.75, 1.055), (-1.20, 1.030), (-0.5, 0.985), (0.3, 0.960), (0.95, 0.940), (1.4, 0.875), (1.75, 0.815)],
    waist=[(-2.05, 0.905), (-0.9, 0.880), (0.2, 0.840), (1.27, 0.775), (2.0, 0.660)], step=0.010, shoulder=0.080, tuck=0.050,
    flare=0.034,
    roof=[(-1.62, 1.045), (-1.25, 1.205), (-0.95, 1.325), (-0.45, 1.412), (0.05, 1.412), (0.34, 1.340), (0.58, 1.195), (1.00, 0.940)],
    rglass=-0.98, fglass=0.20, bow=(0.13, 0.09), doors=(0.86, -0.28, -1.02),
    side=[[(-1.06, 1.065), (-0.98, 1.205), (-0.66, 1.325), (-0.36, 1.345), (-0.33, 1.02)],
          [(-0.22, 1.01), (-0.24, 1.345), (0.03, 1.330), (0.24, 1.260), (0.48, 1.110), (0.76, 0.965)]],
    lines=[ink((1.90, 0.665), (1.27, 0.763), (0.2, 0.828), (-0.9, 0.868), (-1.95, 0.893)),
           ("Paint", 0.090, 0.016, [(-0.83, 0.265), (0.83, 0.265)])],
    side_parts=repeater(1.02, 0.835, "HeadLight") + fuel_flap(-1.55, 0.80),
    bands=rubbing(0.625, 0.680, ends=("rear",)) + shut(0.583, ("front",)) + [("front", 0.190, 0.212, "Trim", 0.014)],
    cut_front=[(_156_mouth, 0.05, True), (_156_brow, 0.03, True),
               ([(0.505, 0.405), (0.66, 0.410), (0.735, 0.395), (0.70, 0.315), (0.525, 0.305)], 0.035, True)],
    front=(
        # the deep shield running down into the bumper
        M("Chrome", 0.030, _156_shield)
        + M("Rubber", 0.034, [(0.0, 0.696), (0.076, 0.692), (0.131, 0.678), (0.137, 0.658), (0.099, 0.527), (0.040, 0.410), (0.0, 0.386)])
        + bars("Chrome", 0.039, sym([(0.0, 0.638), (0.130, 0.638), (0.099, 0.527), (0.040, 0.410), (0.0, 0.390)]), 6, 0.009)
        + badge(0.668, 0.030, core="Accent", d=0.040)
        + mesh(_156_brow, 0, 3, "Trim", 0.018, both=True, thick=0.007)
        + mesh(_156_mouth, 5, 5, "Trim", 0.026, both=True, thick=0.006)
        + round_lamp(0.590, 0.358, 0.042, d=0.022)
        + plate(0.505, -0.42)
    ),
    front_wrap=(
        lamp(_156_lamp, 0.010, edge="Trim") + projector(0.570, 0.638, 0.038) + projector(0.690, 0.642, 0.044)
        + rings(0.810, 0.642, ((0.036, "Chrome"), (0.029, "HeadLight"), (0.012, "Accent")), 0.018, True)
    ),
    rear=badge(0.945, 0.044, core="Accent") + plate(0.500, w=0.52)
    + P("Trim", 0.006, sym([(0.0, 0.590), (0.30, 0.590), (0.34, 0.435), (0.0, 0.435)])),
    # slim lamps drawn to a point on the boot lid
    rear_wrap=(
        P("Trim", 0.005, _156_tail, True)
        + P("TailLight", 0.011, [(0.390, 0.856), (0.48, 0.878), (0.602, 0.886), (0.602, 0.819), (0.45, 0.823)], True)
        + P("TailLight", 0.011, [(0.625, 0.887), (0.70, 0.891), (0.885, 0.881), (0.933, 0.856), (0.918, 0.830), (0.75, 0.815), (0.625, 0.817)], True)
        # smoked reversing lamp, amber indicator, ribs right across
        + P("Glass", 0.015, [(0.480, 0.872), (0.590, 0.880), (0.590, 0.825), (0.495, 0.828)], True)
        + P("Accent", 0.015, [(0.700, 0.886), (0.860, 0.878), (0.855, 0.829), (0.710, 0.820)], True)
        + bars("Trim", 0.018, [(0.390, 0.856), (0.48, 0.878), (0.70, 0.891), (0.885, 0.881), (0.933, 0.856), (0.918, 0.830), (0.75, 0.815), (0.45, 0.823)], 3, 0.004, both=True)
        + P("TailLight", 0.010, [(0.50, 0.415), (0.74, 0.418), (0.70, 0.392), (0.52, 0.390)], True)
    ),
    wing_rear=dict(path=[(0.0, -1.80, 1.150), (0.45, -1.780, 1.140), (0.63, -1.75, 1.115), (0.72, -1.71, 1.060)],
                   chord=0.16, thick=0.030, mat="Paint", legs=[(0.56, -1.78, 1.115)], lamp=0.36),
    seams=[seam("rear", [(0.60, 1.02), (0.55, 0.70), (0.0, 0.695)]), seam("top", [(0.74, 1.05), (0.64, 1.50), (0.18, 1.95)])],
    exhaust=[(-0.50, 0.050)],
)

# ------------------------------------------------------------------ Rino Ginevra
_dino_slot = sym([(0.0, 0.590), (0.42, 0.585), (0.585, 0.575), (0.585, 0.512), (0.0, 0.507)])
CARS["rino_ginevra"] = dict(
    paint="#e8431c", wheel="twins", wheelbase=2.55, width=0.865, cabin=(0.75, 0.55),
    nose=[(0.27, 1.90), (0.36, 2.06), (0.455, 2.135), (0.54, 2.13), (0.60, 2.09), (0.655, 1.95)],
    sweep_f=(0.36, 2.3), nose_w=0.92,
    tail=[(0.30, -1.80), (0.44, -1.93), (0.56, -1.96), (0.62, -1.955), (0.66, -1.915), (0.90, -1.955), (0.955, -1.90)],
    sweep_r=(0.12, 3.0), tail_w=0.94, sill=0.23,
    top=[(-1.60, 0.935), (-1.20, 0.915), (-0.5, 0.845), (0.3, 0.815), (0.8, 0.800), (1.27, 0.745), (1.65, 0.700)],
    # the tall front wings and the waist drawn in at the doors
    wing=[(-2.0, 0.0), (-1.28, 0.010), (-0.5, 0.0), (0.55, 0.0), (1.20, 0.080), (1.55, 0.055), (1.85, 0.010), (2.05, 0.0)],
    plan=[(-2.0, 1.0), (-1.28, 1.0), (0.1, 0.965), (1.27, 1.0), (2.2, 1.0)],
    waist=[(-1.9, 0.66), (-0.6, 0.60), (0.6, 0.60), (2.1, 0.55)], shoulder=0.120, tuck=0.085, flare=0.028,
    roof=[(-1.86, 0.930), (-1.45, 1.045), (-1.0, 1.145), (-0.50, 1.200), (-0.05, 1.200), (0.18, 1.140), (0.40, 1.010), (0.72, 0.815)],
    rglass=-0.86, fglass=0.08, chrome_glass=True, bow=(0.14, 0.02), doors=(0.66, -0.50),
    side=[[(-1.62, 0.955), (-1.18, 1.065), (-0.80, 1.120), (-0.70, 0.905)],
          [(-0.44, 0.880), (-0.53, 1.135), (-0.10, 1.135), (0.10, 1.075), (0.30, 0.950), (0.50, 0.845)]],
    lines=[],
    # the louvred panel on the pillar
    side_parts=P("Trim", 0.010, [(-0.675, 0.910), (-0.775, 1.125), (-0.560, 1.140), (-0.475, 0.890)])
    + [p for k in range(6) for p in P("Chrome", 0.016, [(-0.668 + 0.033 * k, 0.918), (-0.758 + 0.034 * k, 1.118),
                                                       (-0.742 + 0.034 * k, 1.118), (-0.652 + 0.033 * k, 0.918)])]
    + fuel_flap(-1.52, 0.80, 0.066),
    top_parts=rings(0.0, 1.93, ((0.030, "Chrome"), (0.020, "Accent")), 0.006, False),
    popup=(0.335, 0.605, 1.64, 1.985, 1.905, 0.762),
    bands=[(e, 0.420, 0.492, "Chrome", 0.045) for e in ("front", "rear")]
    + [(e, 0.436, 0.472, "Trim", 0.056) for e in ("front", "rear")],
    cut_front=[(_dino_slot, 0.075, False), (sym([(0.0, 0.392), (0.30, 0.392), (0.27, 0.338), (0.0, 0.335)]), 0.04, False)],
    front=(
        # one thin black slot
        mesh(sym([(0.0, 0.582), (0.36, 0.578), (0.36, 0.516), (0.0, 0.515)]), 0, 3, "Trim", 0.050, thick=0.007)
        + plate(0.345, h=0.085, w=0.40)
    ),
    # clear and amber lamps right round the corner
    front_wrap=P("Trim", 0.004, [(0.600, 0.582), (1.06, 0.572), (1.075, 0.500), (0.600, 0.500)], True)
    + P("HeadLight", 0.010, [(0.608, 0.575), (0.79, 0.571), (0.79, 0.507), (0.608, 0.507)], True)
    + P("Accent", 0.010, [(0.798, 0.571), (1.048, 0.565), (1.063, 0.507), (0.798, 0.507)], True),
    rear=(
        tail_round(0.660, 0.775, 0.076, "Accent", d=0.016) + tail_round(0.500, 0.775, 0.076, d=0.016)
        # the plate sits in the black panel between the lamps
        + P("Chrome", 0.008, box(-0.385, 0.700, 0.385, 0.850, 0.006)) + P("Trim", 0.012, box(-0.374, 0.711, 0.374, 0.839))
        + P("Chrome", 0.016, box(-0.13, 0.632, 0.13, 0.650, 0.006))
        + plate(0.775, w=0.56)
    ),
    seams=[seam("rear", [(0.80, 0.885), (0.0, 0.888)])],
    exhaust=[(-0.45, 0.042), (0.45, 0.042)],
)

# ------------------------------------------------------------------ Mascherati Merat S
_merat_mouth = sym([(0.0, 0.482), (0.66, 0.478), (0.735, 0.462), (0.725, 0.405), (0.66, 0.385), (0.0, 0.380)])
_merat_tail_mouth = sym([(0.0, 0.510), (0.70, 0.510), (0.72, 0.440), (0.62, 0.360), (0.0, 0.355)])
CARS["mascherati_merat"] = dict(
    paint="#c4121a", wheel="campag", wheelbase=2.6, width=0.895, cabin=(0.76, 0.56),
    nose=[(0.23, 1.93), (0.32, 2.07), (0.42, 2.150), (0.485, 2.135), (0.525, 2.05), (0.555, 1.93)],
    sweep_f=(0.18, 2.4), nose_w=0.90,
    tail=[(0.27, -1.90), (0.36, -2.02), (0.52, -2.060), (0.58, -2.045), (0.62, -2.005), (0.865, -2.02), (0.900, -1.95)],
    sweep_r=(0.14, 3.0), sill=0.22,
    top=[(-1.70, 0.880), (-1.20, 0.860), (-0.6, 0.835), (0.2, 0.795), (0.9, 0.755), (1.30, 0.690), (1.65, 0.625)],
    wing=[(-2.0, 0.010), (-1.28, 0.040), (-0.5, 0.0), (0.6, 0.0), (1.27, 0.070), (1.75, 0.020), (2.1, 0.0)],
    plan=[(-2.0, 1.0), (-1.28, 1.0), (0.0, 0.960), (1.27, 1.0), (2.2, 1.0)],
    waist=[(-2.0, 0.635), (-0.3, 0.625), (1.0, 0.590), (2.0, 0.500)], step=0.014, shoulder=0.110, tuck=0.075, flare=0.030,
    roof=[(-0.66, 0.845), (-0.62, 0.95), (-0.55, 1.075), (-0.42, 1.120), (0.0, 1.140), (0.30, 1.105), (0.52, 1.000), (0.98, 0.755)],
    rglass=-0.50, fglass=0.30, chrome_glass=True, clad=0.36, bow=(0.14, 0.0), taper=(0.07, 0.0), doors=(0.88, -0.38),
    side=[[(-0.44, 0.860), (-0.47, 1.000), (-0.38, 1.065), (0.0, 1.080), (0.18, 1.060), (0.20, 0.835)],
          [(0.235, 0.835), (0.215, 1.052), (0.32, 1.030), (0.50, 0.925), (0.70, 0.805)]],
    lines=[ink((1.0, 0.577), (-0.3, 0.612), (-1.95, 0.622))],
    side_parts=repeater(1.84, 0.455) + P("TailLight", 0.010, box(-1.86, 0.560, -1.76, 0.595, 0.008)),
    top_parts=(
        # the wide bonnet louvre, the scuttle vent and the engine cover slats
        P("Rubber", 0.004, box(-0.335, 1.42, 0.335, 1.56, 0.03)) + bars("Trim", 0.009, box(-0.33, 1.43, 0.33, 1.55), 6, 0.010)
        + P("Rubber", 0.006, box(-0.36, 1.17, 0.36, 1.22, 0.02))
        + [p for k in range(6) for p in P("Trim", 0.008, box(0.20, -1.24 - 0.10 * k, 0.48, -1.19 - 0.10 * k, 0.012), True)]
        + rings(0.0, 1.87, ((0.024, "Chrome"), (0.017, "Glass")), 0.005, False)
    ),
    bands=[("rear", 0.535, 0.600, "Chrome", 0.036), ("front", 0.225, 0.250, "Trim", 0.014)],
    cut_front=[(_merat_mouth, 0.055, False)], cut_rear=[(_merat_tail_mouth, 0.05, False)],
    front=(
        # split chrome blades either side of the trident
        P("Chrome", 0.075, [(0.085, 0.452), (0.40, 0.450), (0.715, 0.446), (0.715, 0.414), (0.40, 0.414), (0.105, 0.414)], True)
        + M("Chrome", 0.028, [(0.0, 0.492), (0.009, 0.470), (0.009, 0.440), (0.028, 0.444), (0.050, 0.484), (0.042, 0.428),
                              (0.011, 0.412), (0.011, 0.384), (0.0, 0.380)])
        + lamp(box(0.52, 0.388, 0.70, 0.409, 0.004), 0.004, "Accent", "Trim", d=0.040)
        + plate(0.318, h=0.090, w=0.46)
    ),
    rear=(
        P("Chrome", 0.006, box(0.425, 0.662, 0.795, 0.832, 0.016), True) + P("Trim", 0.010, box(0.432, 0.669, 0.788, 0.825, 0.012), True)
        + P("TailLight", 0.015, box(0.440, 0.755, 0.780, 0.818, 0.006), True)
        + P("Accent", 0.015, box(0.555, 0.676, 0.780, 0.748, 0.006), True)
        + P("Chrome", 0.015, box(0.440, 0.676, 0.548, 0.748, 0.006), True)
        + P("TailLight", 0.019, box(0.450, 0.765, 0.540, 0.808, 0.004), True)
        + bars("Trim", 0.018, box(0.555, 0.68, 0.780, 0.745), 3, 0.003, both=True)
        + plate(0.752, w=0.50)
        + P("Chrome", 0.006, box(0.56, 0.612, 0.72, 0.646, 0.006), True) + P("TailLight", 0.010, box(0.568, 0.618, 0.712, 0.640, 0.004), True)
        + mesh(_merat_tail_mouth, 0, 5, "Trim", 0.030, thick=0.008)
    ),
    seams=[seam("top", [(0.40, 1.42), (0.42, 1.84), (0.66, 1.78), (0.70, 1.42), (0.40, 1.42)])],
    # open flying buttresses from the roof down to the tail
    buttresses=[(-0.34, 0.515, 1.100, 1.03), (-0.50, 0.530, 1.090, 1.00), (-0.90, 0.572, 1.035, 0.960),
                (-1.35, 0.620, 0.965, 0.895), (-1.80, 0.668, 0.897, 0.830)],
    exhaust=[(-0.60, 0.040), (-0.49, 0.040), (0.49, 0.040), (0.60, 0.040)],
)

# ------------------------------------------------------------------ Elfa GVT6
_gvt6_face = sym([(0.0, 0.722), (0.70, 0.718), (0.755, 0.690), (0.755, 0.585), (0.70, 0.560), (0.0, 0.558)])
_gvt6_shield = [(0.0, 0.708), (0.075, 0.706), (0.110, 0.694), (0.112, 0.675), (0.035, 0.580), (0.0, 0.562)]
CARS["elfa_gvt6"] = dict(
    paint="#b31217", wheel="slots", wheelbase=2.4, width=0.835, cabin=(0.755, 0.575),
    nose=[(0.20, 2.08), (0.26, 2.16), (0.40, 2.155), (0.54, 2.165), (0.735, 2.135), (0.775, 2.06)],
    sweep_f=(0.16, 3.0), nose_w=0.93,
    tail=[(0.29, -2.08), (0.40, -2.18), (0.58, -2.20), (0.63, -2.18), (0.92, -2.235), (0.985, -2.17)],
    sweep_r=(0.10, 3.0), tail_w=0.92, sill=0.23,
    top=[(-1.85, 0.970), (-1.20, 0.950), (-0.4, 0.930), (0.4, 0.915), (0.9, 0.895), (1.4, 0.850), (1.8, 0.805)],
    waist=[(-2.2, 0.72), (-1.28, 0.75), (0.0, 0.70), (1.27, 0.75), (2.2, 0.66)], shoulder=0.085, tuck=0.050, flare=0.012, arch_lip=0.016,
    roof=[(-2.12, 0.975), (-1.60, 1.150), (-1.15, 1.265), (-0.70, 1.325), (-0.20, 1.335), (0.05, 1.295), (0.26, 1.175), (0.70, 0.915)],
    rglass=-1.02, rscreen=(0.86, -1.80), fglass=-0.02, bow=(0.11, 0.05), clad=0.40, mirror="Trim", doors=(0.64, -0.54),
    side=[[(-1.36, 0.985), (-1.70, 1.035), (-1.45, 1.145), (-1.10, 1.225), (-0.97, 1.240), (-0.97, 0.975)],
          [(-0.94, 0.975), (-0.94, 1.243), (-0.60, 1.268), (-0.60, 0.965)],
          [(-0.49, 0.960), (-0.51, 1.272), (-0.12, 1.268), (0.05, 1.215), (0.50, 0.945)]],
    lines=[("Trim", 0.050, 0.014, [(-2.10, 0.500), (2.10, 0.500)]), ink((-0.84, 0.700), (0.84, 0.690))],
    # the black air vent on the rear pillar and the filler beside it
    side_parts=P("Trim", 0.010, [(-1.79, 1.035), (-2.10, 0.985), (-2.02, 0.960), (-1.68, 0.960)])
    + repeater(1.00, 0.72),
    top_parts=P("Trim", 0.004, [(-0.150, 1.02), (0.150, 1.02), (0.235, 1.70), (-0.235, 1.70)])
    + P("Paint", 0.020, [(-0.140, 1.03), (0.140, 1.03), (0.222, 1.67), (-0.222, 1.67)])
    + P("Trim", 0.024, box(-0.15, 1.10, 0.15, 1.42, 0.01)) + bars("Rubber", 0.028, box(-0.14, 1.11, 0.14, 1.41), 6, 0.012)
    + P("Rubber", 0.006, box(-0.52, 0.86, 0.52, 0.91, 0.02)),
    bands=[(e, 0.405, 0.535, "Trim", 0.075) for e in ("front", "rear")] + [("front", 0.205, 0.240, "Trim", 0.050)],
    cut_front=[(_gvt6_face, 0.035, False), (sym([(0.0, 0.390), (0.46, 0.390), (0.44, 0.285), (0.0, 0.282)]), 0.04, False)],
    front=(
        # the black nose: four round lamps, horizontal bars, the bright shield
        mesh(sym([(0.0, 0.712), (0.405, 0.710), (0.405, 0.568), (0.0, 0.566)]), 0, 7, "Trim", 0.026, thick=0.009)
        + round_lamp(0.670, 0.640, 0.073, d=0.030) + round_lamp(0.497, 0.640, 0.073, d=0.030)
        + M("Chrome", 0.034, _gvt6_shield)
        + M("Rubber", 0.038, [(0.0, 0.695), (0.070, 0.693), (0.095, 0.685), (0.096, 0.678), (0.028, 0.592), (0.0, 0.577)])
        + badge(0.655, 0.028, core="Accent", d=0.042)
        + mesh(sym([(0.0, 0.382), (0.45, 0.382), (0.43, 0.292), (0.0, 0.290)]), 14, 3, "Trim", 0.024, thick=0.007)
        + plate(0.462, depth=0.082, h=0.105)
    ),
    front_wrap=P("Trim", 0.080, box(0.46, 0.430, 0.68, 0.508, 0.010), True) + P("Accent", 0.086, box(0.470, 0.438, 0.670, 0.500, 0.008), True)
    + P("Accent", 0.082, box(0.86, 0.445, 0.96, 0.490, 0.006), True),
    rear=(
        P("Trim", 0.008, sym([(0.0, 0.892), (0.715, 0.886), (0.725, 0.690), (0.0, 0.685)]))
        + P("TailLight", 0.014, box(0.385, 0.800, 0.703, 0.876, 0.010), True)
        + P("Accent", 0.014, box(0.505, 0.702, 0.703, 0.792, 0.010), True)
        + P("Chrome", 0.014, box(0.385, 0.702, 0.497, 0.792, 0.010), True)
        + bars("Trim", 0.018, box(0.385, 0.80, 0.703, 0.876), 4, 0.004, both=True) + bars("Trim", 0.018, box(0.505, 0.705, 0.703, 0.79), 3, 0.004, both=True)
        + plate(0.795, w=0.54)
        + P("Trim", 0.012, sym([(0.0, 0.660), (0.20, 0.660), (0.20, 0.640), (0.0, 0.640)]))
    ),
    seams=[seam("rear", [(0.76, 0.93), (0.0, 0.93)]), seam("top", [(0.66, 0.95), (0.60, 1.50), (0.56, 2.05)])],
    exhaust=[(0.42, 0.036), (0.52, 0.036)],
)

# ------------------------------------------------------------------ Mascherati Racer
_trident = [(0.0, 0.712), (0.010, 0.690), (0.010, 0.664), (0.034, 0.668), (0.056, 0.704), (0.048, 0.650), (0.014, 0.635),
            (0.014, 0.606), (0.0, 0.602)]
_racing_grille = [(0.0, 0.742), (0.262, 0.738), (0.285, 0.720), (0.255, 0.612), (0.232, 0.596), (0.0, 0.592)]
_racing_mouth = sym([(0.0, 0.430), (0.40, 0.430), (0.40, 0.335), (0.0, 0.330)])
_racing_pipes = box(0.440, 0.315, 0.700, 0.415, 0.014)
CARS["mascherati_racer"] = dict(
    paint="#c01419", wheel="seven", wheelbase=2.514, width=0.865, cabin=(0.79, 0.62),
    nose=[(0.20, 2.02), (0.27, 2.09), (0.47, 2.095), (0.56, 2.075), (0.745, 2.045), (0.785, 1.97)],
    sweep_f=(0.14, 3.0), nose_w=0.94,
    tail=[(0.27, -1.98), (0.36, -2.06), (0.57, -2.065), (0.63, -2.03), (0.92, -2.035), (0.97, -1.96)],
    sweep_r=(0.12, 3.0), tail_w=0.94, sill=0.22,
    top=[(-1.55, 0.985), (-1.15, 0.970), (-0.4, 0.935), (0.5, 0.910), (0.85, 0.895), (1.4, 0.850), (1.8, 0.810)],
    waist=[(-2.0, 0.795), (0.0, 0.765), (2.0, 0.690)], step=0.008, shoulder=0.060, tuck=0.030, flare=0.016, arch_lip=0.012,
    roof=[(-1.32, 0.975), (-1.10, 1.130), (-0.90, 1.260), (-0.45, 1.305), (0.0, 1.305), (0.20, 1.265), (0.42, 1.130), (0.78, 0.905)],
    rglass=-0.92, fglass=0.10, bow=(0.10, 0.06), doors=(0.70, -0.44),
    side=[[(-0.98, 1.00), (-0.79, 1.215), (-0.50, 1.240), (-0.48, 0.97)],
          [(-0.39, 0.965), (-0.41, 1.245), (-0.02, 1.240), (0.14, 1.195), (0.36, 1.060), (0.58, 0.935)]],
    lines=[ink((1.84, 0.685), (0.0, 0.755), (-1.95, 0.785)), ("Trim", 0.024, 0.010, [(-0.82, 0.440), (0.82, 0.440)]),
           ("Paint", 0.110, 0.020, [(-0.84, 0.275), (0.84, 0.275)])],
    side_parts=rings(-1.09, 1.055, ((0.052, "Trim"), (0.046, "Paint"), (0.018, "Chrome")), 0.004, False),
    # the two triangular bonnet vents
    top_parts=P("Trim", 0.004, [(0.27, 1.34), (0.43, 1.36), (0.31, 1.50)], True)
    + P("Trim", 0.006, box(-0.55, 0.955, 0.55, 0.985, 0.01)),
    bands=rubbing(0.500, 0.565, depth=0.030) + rubbing(0.528, 0.536, "Chrome", 0.034) + [("front", 0.200, 0.226, "Trim", 0.022)],
    cut_front=[(sym(_racing_grille), 0.040, False), (_racing_mouth, 0.045, False)],
    cut_rear=[(sym([(0.0, 0.405), (0.37, 0.405), (0.37, 0.325), (0.0, 0.325)]), 0.04, False), (_racing_pipes, 0.05, True)],
    front=(
        # the chrome framed grille with the trident
        bars("Trim", 0.026, sym(_racing_grille), 9, 0.007)
        + M("Chrome", 0.052, _trident)
        + mesh(_racing_mouth, 0, 5, "Trim", 0.030, thick=0.007)
        + plate(0.462, depth=0.040, h=0.100)
        + lamp(box(0.430, 0.330, 0.640, 0.425, 0.012), 0.010, edge="Trim") + P("Chrome", 0.018, box(0.530, 0.338, 0.537, 0.417), True)
    ),
    front_wrap=(
        # one round and one square lamp in each black housing
        P("Trim", 0.004, [(0.315, 0.598), (0.775, 0.598), (0.775, 0.708), (0.735, 0.726), (0.315, 0.732)], True)
        + P("Rubber", 0.008, [(0.324, 0.607), (0.766, 0.607), (0.766, 0.702), (0.732, 0.717), (0.324, 0.723)], True)
        + P("Chrome", 0.012, box(0.345, 0.612, 0.555, 0.718, 0.022), True) + P("HeadLight", 0.017, box(0.355, 0.620, 0.545, 0.710, 0.018), True)
        + rings(0.450, 0.668, ((0.036, "Chrome"), (0.026, "HeadLight")), 0.020, True)
        + round_lamp(0.665, 0.663, 0.050, d=0.012)
        + P("Accent", 0.036, box(0.60, 0.516, 0.80, 0.549, 0.004), True) + P("Accent", 0.036, box(0.93, 0.512, 1.02, 0.555, 0.006), True)
    ),
    rear=(
        P("Trim", 0.006, box(0.395, 0.705, 0.800, 0.880, 0.010), True)
        + P("TailLight", 0.012, box(0.490, 0.714, 0.792, 0.795, 0.006), True) + P("Accent", 0.012, box(0.490, 0.800, 0.792, 0.871, 0.006), True)
        + P("TailLight", 0.016, box(0.490, 0.800, 0.640, 0.871, 0.004), True)
        + P("Chrome", 0.012, box(0.404, 0.714, 0.482, 0.871, 0.006), True)
        + bars("Trim", 0.020, box(0.490, 0.714, 0.792, 0.871), 5, 0.004, both=True) + bars("Trim", 0.016, box(0.404, 0.714, 0.482, 0.871), 5, 0.003, both=True)
        + P("Trim", 0.004, box(-0.365, 0.700, 0.365, 0.865, 0.01)) + P("Paint", 0.007, box(-0.357, 0.708, 0.357, 0.857, 0.008))
        + plate(0.780) + badge(0.915, 0.024, core="Accent")
        + mesh(box(-0.37, 0.325, 0.37, 0.405), 0, 4, "Trim", 0.028, thick=0.008)
    ),
    wing_rear=dict(path=[(0.0, -1.80, 1.065), (0.60, -1.79, 1.065), (0.74, -1.77, 1.050), (0.80, -1.74, 1.000)],
                   chord=0.20, thick=0.032, mat="Paint", legs=[(0.66, -1.88, 1.05), (0.25, -1.88, 1.05)], lamp=0.0),
    seams=[seam("rear", [(0.76, 0.945), (0.0, 0.945)]), seam("top", [(0.70, 0.95), (0.66, 1.50), (0.58, 1.95)])],
    exhaust=[(-0.62, 0.038), (-0.52, 0.038), (0.52, 0.038), (0.62, 0.038)],
)

# ------------------------------------------------------------------ Elfa ZS
_zs_shield = [(0.0, 0.752), (0.095, 0.748), (0.138, 0.735), (0.140, 0.700), (0.060, 0.535), (0.0, 0.505)]
_zs_well = [(0.0, 0.722), (0.068, 0.718), (0.092, 0.706), (0.090, 0.688), (0.036, 0.580), (0.0, 0.558)]
_zs_strip = [(0.130, 0.715), (0.300, 0.712), (0.300, 0.620), (0.105, 0.620)]
CARS["elfa_zs"] = dict(
    paint="#b8101a", wheel="zs", wheelbase=2.51, width=0.89, cabin=(0.76, 0.54),
    nose=[(0.19, 2.02), (0.25, 2.09), (0.35, 2.110), (0.58, 2.120), (0.615, 2.075), (0.72, 2.050), (0.765, 1.97)],
    sweep_f=(0.24, 2.6), nose_w=0.92,
    tail=[(0.29, -1.86), (0.42, -1.95), (0.60, -1.965), (0.65, -1.925), (0.74, -1.900), (0.83, -1.915), (1.02, -1.885), (1.075, -1.80)],
    sweep_r=(0.14, 3.0), tail_w=0.92, sill=0.20,
    top=[(-1.55, 1.065), (-1.10, 1.030), (-0.6, 0.980), (0.0, 0.935), (0.6, 0.900), (1.0, 0.875), (1.4, 0.830), (1.75, 0.795)],
    waist=[(-1.95, 0.785), (-1.0, 0.790), (0.2, 0.770), (1.2, 0.745), (1.9, 0.590)], step=0.020, shoulder=0.090, tuck=0.045, flare=0.026,
    roof=[(-1.52, 1.060), (-1.15, 1.170), (-0.80, 1.255), (-0.45, 1.305), (0.0, 1.300), (0.22, 1.250), (0.45, 1.120), (0.88, 0.890)],
    rglass=-0.66, fglass=0.10, bow=(0.14, 0.05), doors=(0.62, -0.62),
    side=[[(-0.50, 0.995), (-0.50, 1.235), (-0.12, 1.240), (0.08, 1.195), (0.10, 0.955)],
          [(0.135, 0.950), (0.120, 1.185), (0.28, 1.110), (0.58, 0.920)],
          [(-1.18, 1.060), (-0.90, 1.165), (-0.60, 1.225), (-0.60, 1.005)]],
    lines=[ink((1.72, 0.625), (1.2, 0.731), (0.2, 0.756), (-1.0, 0.776), (-1.90, 0.771)),
           ink((-0.82, 0.335), (0.82, 0.335)), ("Paint", 0.120, 0.016, [(-0.84, 0.265), (0.84, 0.265)])],
    top_parts=rings(0.0, 1.88, ((0.040, "Chrome"), (0.029, "Glass"), (0.012, "Chrome")), 0.006, False),
    side_parts=repeater(1.00, 0.665),
    bands=shut(0.352, ("front",)) + shut(0.625, ("rear",)),
    cut_front=[(_zs_strip, 0.035, True), (box(-0.30, 0.258, 0.30, 0.325, 0.012), 0.05, False), (box(0.375, 0.268, 0.450, 0.325, 0.010), 0.05, True)],
    front=(
        # three square lamps a side in the painted nose, black mesh, the V shield
        mesh(_zs_strip, 9, 5, "Trim", 0.024, both=True, thick=0.005)
        + P("Paint", 0.034, sym(_zs_shield)) + P("Rubber", 0.038, sym(_zs_well))
        + bars("Trim", 0.042, sym(_zs_well), 7, 0.006) + bars("Trim", 0.044, sym(_zs_well), 7, 0.005, True)
        + plate(0.468)
        + mesh(box(-0.30, 0.258, 0.30, 0.325), 0, 2, "Trim", 0.026)
    ),
    front_wrap=(
        [q for k in range(3) for x in (0.328 + 0.135 * k,) for q in
         P("Trim", 0.004, box(x, 0.614, x + 0.120, 0.720, 0.016), True) + P("Chrome", 0.009, box(x + 0.007, 0.621, x + 0.113, 0.713, 0.014), True)
         + P("HeadLight", 0.013, box(x + 0.014, 0.628, x + 0.106, 0.706, 0.012), True)
         + rings(x + 0.060, 0.667, ((0.030, "Chrome"), (0.022, "HeadLight")), 0.016, True)]
        + P("Trim", 0.004, [(0.735, 0.720), (0.86, 0.706), (1.00, 0.670), (1.00, 0.630), (0.86, 0.612), (0.735, 0.612)], True)
        # a smoked corner glass with the indicator behind it
        + P("Glass", 0.010, [(0.743, 0.711), (0.86, 0.698), (0.99, 0.662), (0.99, 0.636), (0.86, 0.620), (0.743, 0.620)], True)
        + P("Accent", 0.017, [(0.757, 0.697), (0.815, 0.692), (0.815, 0.634), (0.757, 0.634)], True)
    ),
    rear=(
        badge(0.965, 0.040, core="Accent") + plate(0.500)
        + P("Trim", 0.006, box(0.34, 0.435, 0.52, 0.565, 0.012), True) + P("TailLight", 0.012, box(0.352, 0.447, 0.508, 0.553, 0.008), True)
        + bars("Trim", 0.016, box(0.352, 0.447, 0.508, 0.553), 3, 0.004, both=True)
    ),
    # the smoked band right across and round the corners, its lamps set in black
    rear_wrap=(
        P("Trim", 0.004, box(0.0, 0.732, 0.965, 0.838), True) + P("Glass", 0.009, box(0.0, 0.742, 0.955, 0.828), True)
        + P("Trim", 0.012, box(0.465, 0.744, 0.945, 0.826), True)
        + P("TailLight", 0.022, box(0.478, 0.755, 0.690, 0.815, 0.004), True) + P("Glass", 0.022, box(0.704, 0.755, 0.930, 0.815, 0.004), True)
        + bars("Trim", 0.025, box(0.478, 0.755, 0.690, 0.815), 3, 0.004, both=True)
        + P("Chrome", 0.013, box(0.20, 0.758, 0.31, 0.812, 0.004), True)
    ),
    wing_rear=dict(path=[(0.0, -1.36, 1.195), (0.56, -1.34, 1.190), (0.62, -1.33, 1.170)], chord=0.24, thick=0.030, mat="Trim",
                   legs=[(0.56, -1.44, 1.18)]),
    seams=[seam("rear", [(0.44, 1.06), (0.44, 0.64)]), seam("top", [(0.60, 0.92), (0.10, 1.90)])],
    exhaust=[(-0.52, 0.050)],
)
