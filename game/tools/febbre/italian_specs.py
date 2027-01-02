"""Shapes of the Italian cars, read by build_italians.py. All metres: x from the centre line,
y forward of mid-wheelbase (axles at +1.27 / -1.28), z above ground.

  wheelbase     the real car's; the finished body is fitted to it (Shape.fit)
  nose / tail   side profile of that end, (z, y) from the bumper's bottom up to the bonnet lip /
                the boot edge (or the top of a tailgate). This is the face the lamps sit on.
  sweep         (depth, power): how far the corners of that end fall back in the top view
  round         (nose, wing, dome): the front is one rounded shape. Radius of the edge between bonnet and
                face, radius of the edge between bonnet and flank, fall of the bonnet towards its sides
  crest         how far the front wings of a rounded front rise over its bonnet, (y, rise)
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
  arch          radius of the front and the rear wheel arch (0.405, 0.405)
  arch_line     a rear arch that is not round, (y from the axle, z) from rear to front
  track, tyre   front and rear: wheels further out (x of their centre), tyres wider (share)
  cut_side      ducts pressed into both flanks: (outline, (depth at the front, at the rear), material)
  shuts         the door's gaps as lines on the flank, where they are not two straight ones
  handles       False for a car whose door handles are among its side_parts, or hidden
  sails         the rear pillars run on to the tail: (y, z) of the glass and the engine lid between them
  seats         2: no bench in the back
  bulkhead      y of a wall between the cabin and an engine under glass
  open          no roof: y where the cockpit ends behind the seats
  humps         the fairings behind those seats (humps in build_italians.py)
  wing_cowl     a wing at the foot of the windscreen, as wing_rear
  fins          upright plates on both sides, from the bottom up: (z, x, y front, y rear, thickness)
  exhaust       round pipes, (x, radius) or (x, radius, z)
  mirror_at     mirrors on a long stalk: its foot and the mirror, (x, y, z) each
  visor         the pillars of the windscreen are black, so all the glass reads as one band
  bubbles       height of the two domes of the roof over the seats, and depth of the dip between them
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

# ------------------------------------------------------------------ Cavallari F04
_f04_mouth = sym([(0.0, 0.322), (0.475, 0.322), (0.492, 0.300), (0.455, 0.232), (0.385, 0.212), (0.0, 0.208)])
_f04_duct = [(0.585, 0.318), (0.755, 0.318), (0.745, 0.255), (0.700, 0.225), (0.585, 0.215)]
_f04_lamp = [(0.455, 2.030), (0.600, 1.985), (0.735, 1.890), (0.775, 1.785), (0.480, 1.840)]
_f04_mesh = sym([(0.0, 0.785), (0.800, 0.770), (0.835, 0.745), (0.850, 0.555), (0.825, 0.530), (0.0, 0.525)])
CARS["cavallari_f04"] = dict(
    paint="#c8101a", wheel="bolted", wheelbase=2.45, width=0.965, cabin=(0.76, 0.52), track=(0.825, 0.845), tyre=(1.15, 1.55), arch=(0.375, 0.395), handles=False, seats=2, bulkhead=-0.66,
    nose=[(0.120, 2.060), (0.128, 2.150), (0.155, 2.155), (0.180, 2.095), (0.215, 2.085), (0.340, 2.095), (0.370, 2.085), (0.410, 2.040), (0.455, 1.970), (0.505, 1.890)],
    sweep_f=(0.22, 2.5), nose_w=0.84, round=(0.05, 0.15, 0.045), skirt=0.166,
    tail=[(0.19, -2.03), (0.28, -2.070), (0.50, -2.085), (0.80, -2.060), (0.845, -2.00)],
    sweep_r=(0.06, 3.0), tail_w=0.90, sill=0.14,
    top=[(-1.75, 0.850), (-1.20, 0.840), (-0.6, 0.805), (0.0, 0.770), (0.5, 0.755), (0.9, 0.785), (1.08, 0.785), (1.27, 0.740), (1.5, 0.675), (1.72, 0.592)],
    plan=[(-2.0, 1.0), (-1.28, 1.0), (0.0, 0.965), (1.27, 0.955), (2.2, 0.95)],
    waist=[(-2.0, 0.470), (-0.9, 0.455), (0.9, 0.430), (1.65, 0.385), (2.1, 0.345)], step=0.006, shoulder=0.130, tuck=0.030, flare=0.012,
    roof=[(-1.60, 0.865), (-1.20, 0.950), (-0.90, 1.035), (-0.62, 1.100), (-0.30, 1.124), (0.0, 1.122), (0.22, 1.085), (0.50, 0.960), (0.88, 0.790)],
    rglass=-0.62, fglass=0.20, bow=(0.20, 0.06), doors=(0.80, -0.40), rscreen=(0.90, -1.55),
    side=[[(-0.88, 0.835), (-0.80, 0.900), (-0.47, 1.045), (-0.41, 0.815)],
          [(-0.37, 0.810), (-0.42, 1.060), (0.0, 1.065), (0.155, 1.035), (0.330, 0.785)],
          [(0.370, 0.785), (0.200, 1.020), (0.46, 0.895), (0.66, 0.785)]],
    cut_side=[([(0.33, 0.682), (-0.38, 0.735), (-0.56, 0.755), (-0.565, 0.620), (-0.535, 0.575), (-0.38, 0.595)], (0.0, 0.110), "Paint"),
              ([(-0.32, 0.325), (-0.55, 0.360), (-0.73, 0.415), (-0.715, 0.255), (-0.55, 0.290)], (0.0, 0.090), "Paint")],
    lines=[("Trim", 0.030, 0.006, [(1.66, 0.385), (0.9, 0.428), (-0.9, 0.455), (-1.70, 0.468)]),
           ("Paint", 0.110, 0.018, [(-0.84, 0.195), (0.84, 0.195)])],
    side_parts=[p for k in range(5) for p in P("Trim", 0.003, box(-2.005 + 0.048 * k, 0.560, -1.981 + 0.048 * k, 0.755, 0.010))]
    + P("Trim", 0.004, box(0.790, 0.240, 0.825, 0.700, 0.010))
    + P("Accent", 0.008, [(1.66, 0.400), (1.84, 0.378), (1.84, 0.352), (1.66, 0.374)]),
    bonnet_lamps=True,
    top_parts=(
        # one clear cover a side: a square lamp, a round one and the indicator under it
        P("Rubber", 0.003, _f04_lamp, True) + P("Rim", 0.006, shrink(_f04_lamp, 0.010), True)
        + P("Chrome", 0.010, box(0.500, 1.870, 0.605, 1.968, 0.012), True) + P("HeadLight", 0.014, box(0.510, 1.878, 0.595, 1.960, 0.010), True)
        + P("Accent", 0.010, [(0.632, 1.935), (0.705, 1.885), (0.735, 1.818), (0.632, 1.838)], True)
        # the two ducts in the bonnet
        + P("Rubber", 0.004, [(0.270, 1.660), (0.225, 1.515), (0.315, 1.515)], True)
        + P("Accent", 0.005, box(-0.018, 2.000, 0.018, 2.040))
        # the clear engine cover with its rows of slats
        + [p for k in range(8) for p in P("Chrome", 0.010, box(0.13, -0.80 - 0.085 * k, 0.43, -0.775 - 0.085 * k, 0.008), True)]
        # the big ducts in the rear deck
        + P("Rubber", 0.004, [(0.800, -0.90), (0.760, -1.36), (0.870, -1.36)], True)
    ),
    bands=[("front", 0.338, 0.366, "Trim", 0.012), ("rear", 0.440, 0.492, "Rubber", 0.026)],
    cut_front=[(_f04_mouth, 0.060, False), (_f04_duct, 0.050, True)],
    cut_rear=[(_f04_mesh, 0.045, False), (oval(0.0, 0.285, 0.165, 0.050), 0.05, False),
              ([(0.215, 0.262), (0.595, 0.262), (0.640, 0.192), (0.235, 0.192)], 0.10, True)],
    front=(mesh(_f04_mouth, 22, 6, "Trim", 0.030, thick=0.004) + mesh(_f04_duct, 7, 5, "Trim", 0.026, both=True, thick=0.004)),
    rear=(
        mesh(_f04_mesh, 30, 8, "Trim", 0.014, thick=0.004)
        + rings(0.735, 0.655, ((0.098, "Trim"), (0.078, "Accent"), (0.032, "HeadLight")), 0.030, True)
        + rings(0.540, 0.655, ((0.098, "Trim"), (0.078, "TailLight"), (0.030, "TailLight")), 0.030, True)
        + plate(0.655, depth=0.034)
    ),
    fins=[(0.780, 0.885, -1.60, -2.050, 0.070), (0.860, 0.872, -1.690, -2.062, 0.062), (0.950, 0.848, -1.745, -2.058, 0.056),
          (1.050, 0.812, -1.775, -2.050, 0.050), (1.118, 0.780, -1.790, -2.045, 0.044)],
    wing_rear=dict(path=[(0.0, -1.79, 1.105), (0.785, -1.79, 1.105)], chord=0.25, thick=0.036, mat="Paint"),
    seams=[seam("top", [(0.425, 1.22), (0.425, 2.02)]), seam("top", [(0.480, 1.810), (0.780, 1.755), (0.800, 1.545), (0.500, 1.585), (0.480, 1.810)])],
    exhaust=[(-0.100, 0.036, 0.285), (0.0, 0.024, 0.285), (0.100, 0.036, 0.285)],
)

# ------------------------------------------------------------------ Mascherati Nordi
# measured on the factory drawing: 4100 long, overhangs 870 and 830, 1850 wide, 1300 high
_nordi_grille = [(0.0, 0.648), (0.030, 0.668), (0.366, 0.668), (0.376, 0.655), (0.352, 0.545), (0.325, 0.524), (0.0, 0.522)]
_nordi_mouth = sym([(0.0, 0.440), (0.705, 0.440), (0.724, 0.425), (0.690, 0.325), (0.660, 0.305), (0.0, 0.302)])
_nordi_tail = sym([(0.0, 0.430), (0.715, 0.430), (0.732, 0.415), (0.700, 0.325), (0.670, 0.308), (0.0, 0.305)])
CARS["mascherati_nordi"] = dict(
    paint="#d4190f", wheel="seven", wheelbase=2.40, width=0.915, cabin=(0.77, 0.545), arch=(0.365, 0.375),
    # the rear arch is cut at a slant, its top behind the axle
    arch_line=[(-0.375, 0.30), (-0.360, 0.42), (-0.295, 0.545), (-0.205, 0.640), (-0.135, 0.668), (0.0, 0.640), (0.13, 0.602),
               (0.25, 0.558), (0.325, 0.510), (0.362, 0.42), (0.375, 0.30)],
    nose=[(0.20, 1.985), (0.255, 1.995), (0.31, 2.065), (0.45, 2.118), (0.482, 2.112), (0.504, 2.070), (0.518, 2.015), (0.56, 2.050), (0.70, 2.080), (0.735, 2.030), (0.752, 1.96)],
    sweep_f=(0.16, 2.6), nose_w=0.94,
    tail=[(0.25, -2.02), (0.33, -2.070), (0.45, -2.125), (0.49, -2.105), (0.508, -2.045), (0.60, -2.060), (0.80, -2.048), (0.93, -2.030), (0.965, -1.990)],
    sweep_r=(0.11, 2.8), tail_w=0.93, sill=0.21,
    top=[(-1.75, 0.990), (-1.48, 1.000), (-1.1, 0.950), (-0.6, 0.915), (0.0, 0.895), (0.55, 0.878), (0.95, 0.885), (1.27, 0.862), (1.55, 0.822), (1.80, 0.785)],
    plan=[(-2.1, 1.0), (-1.28, 1.0), (-0.5, 0.955), (0.5, 0.950), (1.27, 0.975), (2.2, 0.97)],
    waist=[(-2.0, 0.805), (-1.2, 0.812), (-0.5, 0.795), (0.5, 0.760), (1.27, 0.735), (1.95, 0.670)], step=0.006, shoulder=0.085, tuck=0.035, flare=0.022,
    roof=[(-1.46, 1.005), (-1.20, 1.140), (-0.98, 1.262), (-0.60, 1.300), (-0.20, 1.298), (0.16, 1.268), (0.45, 1.110), (0.78, 0.915)],
    rglass=-0.98, fglass=0.14, bow=(0.12, 0.05), doors=(0.655, -0.59),
    side=[[(-0.55, 0.920), (-0.55, 1.238), (-0.20, 1.238), (0.10, 1.212), (0.42, 0.990), (0.56, 0.900)],
          [(-0.775, 0.940), (-0.780, 1.225), (-0.900, 1.195), (-1.170, 0.975)]],
    lines=[ink((1.92, 0.660), (1.27, 0.724), (0.5, 0.750), (-0.5, 0.785), (-1.2, 0.801), (-1.93, 0.796)),
           ink((0.95, 0.568), (-0.90, 0.568)), ink((0.95, 0.528), (-0.88, 0.528)), ink((-1.66, 0.560), (-1.92, 0.560)),
           # the flared skirt
           ("Paint", 0.120, 0.030, [(0.86, 0.238), (0.50, 0.262), (-0.45, 0.262), (-0.86, 0.225)])],
    # the black hoop over the roof
    side_parts=P("Trim", 0.014, [(-0.585, 0.905), (-0.588, 1.288), (-0.775, 1.278), (-0.755, 0.920)])
    + repeater(0.855, 0.548) + rings(-1.225, 1.045, ((0.042, "Trim"), (0.036, "Paint"), (0.015, "Chrome")), 0.006, False),
    top_parts=P("Trim", 0.014, box(-0.535, -0.775, 0.535, -0.588))
    # louvred vents, and the black sill of the windscreen behind the spoiler
    + P("Trim", 0.004, [(0.420, 1.235), (0.600, 1.255), (0.600, 1.440), (0.470, 1.440)], True)
    + [p for k in range(4) for p in P("Rim", 0.008, box(0.445 + 0.008 * k, 1.262 + 0.045 * k, 0.590, 1.282 + 0.045 * k), True)]
    + P("Trim", 0.005, box(-0.60, 0.860, 0.60, 0.905, 0.01)) + P("Chrome", 0.006, oval(0.0, 1.965, 0.024)),
    wing_cowl=dict(path=[(0.0, 1.030, 0.925), (0.60, 1.015, 0.918), (0.745, 0.965, 0.900)], chord=0.15, thick=0.022, mat="Paint",
                   legs=[(0.62, 0.945, 0.912), (0.02, 0.965, 0.918)]),
    cut_front=[(sym(_nordi_grille), 0.040, False), (_nordi_mouth, 0.045, False)], cut_rear=[(_nordi_tail, 0.050, False)],
    front=(
        # the chrome framed grille with its notch, a round and a square lamp a side
        M("Chrome", 0.044, _nordi_grille) + M("Rubber", 0.047, [(0.0, 0.630), (0.034, 0.657), (0.360, 0.657), (0.365, 0.650), (0.342, 0.552), (0.320, 0.535), (0.0, 0.533)])
        + bars("Trim", 0.052, sym([(0.0, 0.636), (0.355, 0.650), (0.335, 0.540), (0.0, 0.536)]), 7, 0.007)
        + M("Chrome", 0.060, [(0.0, 0.642), (0.008, 0.622), (0.008, 0.590), (0.026, 0.594), (0.046, 0.630), (0.038, 0.574), (0.030, 0.545), (0.0, 0.543)])
        + lamp(box(0.424, 0.550, 0.582, 0.648, 0.022), 0.010) + P("Chrome", 0.016, box(0.476, 0.562, 0.530, 0.636, 0.008), True)
        + P("HeadLight", 0.019, box(0.484, 0.570, 0.522, 0.628, 0.006), True)
        + round_lamp(0.645, 0.598, 0.046)
        + P("Trim", 0.005, box(0.510, 0.445, 0.688, 0.492, 0.005), True) + P("Accent", 0.010, box(0.602, 0.451, 0.682, 0.486, 0.004), True)
        + P("HeadLight", 0.010, box(0.516, 0.451, 0.596, 0.486, 0.004), True)
        + mesh(_nordi_mouth, 0, 5, "Trim", 0.026, thick=0.007)
        + [p for x in (0.302, 0.536) for p in lamp(box(x, 0.326, x + 0.108, 0.412, 0.012), 0.009, edge="Trim", d=0.040)]
        + plate(0.428, depth=0.030, h=0.090, w=0.44)
    ),
    rear=(
        # twin pipes in a black slot, a grille beside them
        bars("Chrome", 0.030, [(0.27, 0.418), (0.47, 0.418), (0.47, 0.318), (0.27, 0.318)], 6, 0.006, both=True)
        + [p for x in (0.545, 0.645) for p in P("Chrome", 0.045, oval(x, 0.370, 0.044, 0.030), True) + P("Rubber", 0.048, oval(x, 0.370, 0.036, 0.023), True)]
        + plate(0.368, depth=0.052)
        + M("Chrome", 0.010, [(0.0, 0.905), (0.009, 0.880), (0.009, 0.850), (0.024, 0.854), (0.040, 0.890), (0.034, 0.836), (0.0, 0.828)])
    ),
    # the smoked band right across, its two red blocks and the grey grille in the middle
    rear_wrap=(
        P("Trim", 0.005, box(0.0, 0.592, 0.930, 0.750), True) + P("Rubber", 0.010, box(0.330, 0.600, 0.920, 0.742), True)
        + P("Rim", 0.011, box(0.0, 0.602, 0.312, 0.740), True) + bars("Trim", 0.014, box(0.0, 0.602, 0.312, 0.740), 7, 0.005, both=True)
        + P("TailLight", 0.016, box(0.470, 0.618, 0.580, 0.728), True)
        + [p for x in (0.400, 0.655, 0.765) for p in P("Glass", 0.014, oval(x, 0.672, 0.046), True)]
        + bars("Trim", 0.019, box(0.330, 0.600, 0.920, 0.742), 2, 0.005, both=True)
    ),
    bands=shut(0.508, ("rear",)),
    seams=[seam("rear", [(0.0, 0.915), (0.66, 0.905), (0.69, 0.800), (0.0, 0.800)]), seam("top", [(0.700, 0.90), (0.655, 1.55), (0.600, 1.98)]),
           seam("top", [(0.640, -1.98), (0.660, -1.52)])],
    exhaust=[],
)

# ------------------------------------------------------------------ Mascherati Catorode
# measured on the factory drawing: 4550 long, overhangs 963 and 937, 1810 wide, 1380 high
_cat_grille = [(0.0, 0.700), (0.022, 0.722), (0.368, 0.722), (0.384, 0.706), (0.362, 0.575), (0.335, 0.552), (0.0, 0.546)]
_cat_lamp = [(0.412, 0.560), (0.425, 0.600), (0.438, 0.692), (0.735, 0.692), (0.765, 0.670), (0.795, 0.560)]
_cat_slot = box(-0.505, 0.368, 0.505, 0.446, 0.008)
_cat_tail = [(0.365, 0.790), (0.395, 0.845), (0.430, 0.935), (0.455, 0.950), (0.900, 0.955), (0.930, 0.790)]
CARS["mascherati_catorode"] = dict(
    paint="#141c44", wheel="eight", wheelbase=2.65, width=0.895, cabin=(0.80, 0.575), arch=(0.385, 0.370),
    arch_line=[(-0.370, 0.30), (-0.355, 0.42), (-0.290, 0.575), (-0.215, 0.645), (-0.150, 0.668), (0.0, 0.648), (0.14, 0.608),
               (0.26, 0.552), (0.330, 0.470), (0.360, 0.38), (0.370, 0.30)],
    nose=[(0.205, 2.080), (0.33, 2.160), (0.46, 2.222), (0.500, 2.225), (0.530, 2.200), (0.545, 2.155), (0.70, 2.185), (0.730, 2.160), (0.765, 2.050)],
    sweep_f=(0.24, 2.4), nose_w=0.93, round=(0.035, 0.11, 0.030),
    tail=[(0.28, -2.05), (0.34, -2.115), (0.46, -2.195), (0.54, -2.205), (0.580, -2.165), (0.600, -2.135), (0.72, -2.150), (0.98, -2.130), (1.045, -2.050)],
    sweep_r=(0.16, 2.6), tail_w=0.93, sill=0.21,
    top=[(-1.80, 1.080), (-1.55, 1.080), (-1.0, 1.020), (-0.4, 0.985), (0.2, 0.955), (0.7, 0.925), (1.02, 0.940), (1.27, 0.905), (1.6, 0.855), (1.90, 0.800)],
    waist=[(-2.1, 0.945), (-1.1, 0.945), (0.0, 0.890), (0.6, 0.850), (1.27, 0.785), (2.0, 0.690)], step=0.008, shoulder=0.060, tuck=0.045, flare=0.018,
    roof=[(-1.66, 1.090), (-1.35, 1.225), (-1.05, 1.345), (-0.75, 1.385), (-0.30, 1.390), (0.0, 1.380), (0.24, 1.335), (0.55, 1.160), (0.93, 0.935)],
    rglass=-1.04, fglass=0.20, bow=(0.13, 0.07), doors=(0.78, -0.25, -1.17), chrome_glass=True,
    side=[[(-0.200, 0.985), (-0.300, 1.325), (0.03, 1.312), (0.21, 1.270), (0.44, 1.115), (0.67, 0.955)],
          [(-0.335, 0.995), (-0.385, 1.325), (-0.74, 1.325), (-0.86, 1.275), (-1.125, 1.065), (-1.100, 1.045)]],
    lines=[ink((1.95, 0.685), (1.27, 0.774), (0.6, 0.839), (0.0, 0.879), (-1.1, 0.934), (-2.02, 0.934)),
           ("Trim", 0.050, 0.008, [(0.92, 0.578), (-0.90, 0.590)]), ("Chrome", 0.014, 0.013, [(0.92, 0.586), (-0.90, 0.598)]),
           ("Trim", 0.040, 0.006, [(-1.66, 0.615), (-2.02, 0.620)]),
           ("Chrome", 0.014, 0.008, [(0.70, 0.940), (-0.20, 0.968), (-1.10, 1.030)]),
           ("Paint", 0.120, 0.014, [(0.84, 0.270), (-0.84, 0.270)])],
    side_parts=repeater(0.95, 0.620) + rings(-1.36, 1.085, ((0.046, "Trim"), (0.040, "Paint"), (0.014, "Chrome")), 0.006, False),
    top_parts=P("Trim", 0.005, box(-0.58, 0.985, 0.58, 1.020, 0.01)),
    # fine chrome lines round both bumpers
    bands=[(e, z, z + 0.010, "Chrome", 0.006) for e, z in (("front", 0.515), ("front", 0.470), ("rear", 0.552), ("rear", 0.505))]
    + shut(0.540, ("front",)) + shut(0.590, ("rear",)),
    cut_front=[(sym(_cat_grille), 0.040, False), (_cat_slot, 0.045, False), ([(0.235, 0.272), (0.225, 0.312), (0.630, 0.312), (0.615, 0.272)], 0.035, True)],
    cut_rear=[(box(-0.415, 0.352, 0.415, 0.452, 0.010), 0.040, False), (box(0.452, 0.352, 0.685, 0.458, 0.030), 0.050, True)],
    front=(
        M("Chrome", 0.046, _cat_grille) + M("Rubber", 0.049, [(0.0, 0.680), (0.026, 0.709), (0.364, 0.709), (0.371, 0.700), (0.352, 0.582), (0.330, 0.564), (0.0, 0.558)])
        + bars("Trim", 0.054, sym([(0.0, 0.684), (0.364, 0.704), (0.340, 0.566), (0.0, 0.562)]), 8, 0.007)
        + [(oval(0.0, 0.625, 0.034, 0.048), "Chrome", 0.060, False), (oval(0.0, 0.625, 0.027, 0.040), "Glass", 0.064, False),
           (oval(0.0, 0.625, 0.008, 0.028), "Chrome", 0.068, False)]
        + mesh(_cat_slot, 0, 5, "Trim", 0.028, thick=0.006) + plate(0.308, depth=0.026, h=0.100)
    ),
    front_wrap=(
        lamp(_cat_lamp, 0.011, edge="Trim") + P("Chrome", 0.016, box(0.560, 0.575, 0.566, 0.680), True)
        + rings(0.645, 0.628, ((0.042, "Chrome"), (0.032, "HeadLight")), 0.016, True)
        + lamp(box(0.525, 0.372, 0.705, 0.442, 0.010), 0.008, edge="Trim")
        + P("Accent", 0.012, box(0.725, 0.380, 0.860, 0.436, 0.008), True)
    ),
    rear=(
        P("Chrome", 0.012, box(-0.355, 0.786, 0.355, 0.806))
        + mesh(box(-0.415, 0.352, 0.415, 0.452), 0, 5, "Trim", 0.030, thick=0.007)
        + [p for x in (0.518, 0.618) for p in P("Chrome", 0.045, oval(x, 0.405, 0.046, 0.036), True) + P("Rubber", 0.048, oval(x, 0.405, 0.037, 0.028), True)]
        + P("Trim", 0.005, box(-0.305, 0.595, 0.305, 0.735, 0.020)) + plate(0.665)
        + M("Chrome", 0.010, [(0.0, 0.985), (0.009, 0.955), (0.009, 0.915), (0.028, 0.920), (0.046, 0.965), (0.040, 0.900), (0.0, 0.890)])
    ),
    # four upright panels: red, clear, red, amber round the corner
    rear_wrap=(
        P("Trim", 0.005, _cat_tail, True)
        + P("TailLight", 0.012, [(0.382, 0.798), (0.408, 0.848), (0.440, 0.930), (0.460, 0.943), (0.512, 0.943), (0.512, 0.798)], True)
        + P("HeadLight", 0.012, [(0.518, 0.798), (0.518, 0.943), (0.620, 0.945), (0.620, 0.798)], True)
        + P("TailLight", 0.012, [(0.626, 0.798), (0.626, 0.945), (0.728, 0.946), (0.728, 0.798)], True)
        + P("TailLight", 0.012, [(0.734, 0.798), (0.734, 0.946), (0.892, 0.947), (0.918, 0.798)], True)
        + P("Accent", 0.016, box(0.762, 0.820, 0.850, 0.925, 0.030), True)
        + bars("TailLight", 0.015, [(0.518, 0.798), (0.518, 0.943), (0.620, 0.945), (0.620, 0.798)], 8, 0.008, both=True)
        + P("TailLight", 0.016, oval(0.462, 0.868, 0.030), True) + P("Chrome", 0.005, box(0.345, 0.612, 0.860, 0.690, 0.012), True)
        + P("Paint", 0.009, box(0.351, 0.618, 0.854, 0.684, 0.010), True)
    ),
    seams=[seam("rear", [(0.62, 1.03), (0.62, 0.96)]), seam("top", [(0.720, 0.95), (0.690, 1.55), (0.620, 2.08)]), seam("top", [(0.44, 1.60), (0.34, 2.06)])],
    exhaust=[],
)

# ------------------------------------------------------------------ Lanza 256
# measured on the factory drawing: 4590 long, 1750 wide, 1410 high
_256_grille = [(0.0, 0.748), (0.398, 0.744), (0.405, 0.731), (0.368, 0.578), (0.355, 0.570), (0.0, 0.567)]
_256_half = [(0.030, 0.566), (0.018, 0.700), (0.046, 0.734), (0.386, 0.732), (0.354, 0.570)]  # one side of the split grille
_256_lower = sym([(0.0, 0.362), (0.295, 0.362), (0.272, 0.270), (0.0, 0.268)])
CARS["lanza_256"] = dict(
    paint="#6d1020", wheel="star", wheelbase=2.66, width=0.870, cabin=(0.805, 0.580), arch=(0.395, 0.385),
    nose=[(0.215, 2.045), (0.275, 2.078), (0.380, 2.095), (0.392, 2.165), (0.52, 2.178), (0.548, 2.165), (0.562, 2.105), (0.745, 2.064), (0.772, 2.000)],
    sweep_f=(0.20, 2.6), nose_w=0.94, round=(0.018, 0.11, 0.028), skirt=0.335,
    tail=[(0.27, -2.17), (0.395, -2.270), (0.405, -2.325), (0.53, -2.330), (0.555, -2.310), (0.566, -2.235), (0.87, -2.225), (0.960, -2.190), (0.985, -2.120)],
    sweep_r=(0.14, 2.8), tail_w=0.94, sill=0.20, clad=0.325, chin=True,
    top=[(-1.95, 0.995), (-1.52, 1.015), (-1.0, 0.975), (-0.4, 0.950), (0.2, 0.935), (0.7, 0.920), (0.98, 0.945), (1.27, 0.918), (1.55, 0.885), (1.85, 0.820)],
    waist=[(-2.2, 0.668), (2.05, 0.660)], step=0.005, shoulder=0.055, tuck=0.030, flare=0.016, arch_lip=0.014,
    roof=[(-1.68, 1.010), (-1.40, 1.205), (-1.16, 1.365), (-0.90, 1.398), (-0.40, 1.408), (0.05, 1.400), (0.30, 1.365), (0.58, 1.175), (0.92, 0.930)],
    rglass=-1.16, fglass=0.26, bow=(0.10, 0.06), doors=(0.79, -0.25, -1.13),
    side=[[(-0.170, 0.975), (-0.255, 1.330), (0.14, 1.325), (0.24, 1.305), (0.48, 1.125), (0.68, 0.955)],
          [(-0.290, 0.980), (-0.350, 1.330), (-0.800, 1.325), (-0.800, 0.990)],
          [(-0.835, 0.990), (-0.835, 1.325), (-0.905, 1.305), (-1.120, 1.035), (-1.105, 1.005)]],
    # the coachline, the fold and the black rubbing strip
    lines=[("Accent", 0.011, 0.004, [(1.95, 0.725), (1.55, 0.800), (1.0, 0.852), (0.4, 0.872), (-0.8, 0.895), (-2.10, 0.905)]),
           ink((2.0, 0.648), (-2.15, 0.655)), ("Trim", 0.060, 0.014, [(0.88, 0.515), (-0.88, 0.515)])],
    side_parts=repeater(0.96, 0.705) + P("Trim", 0.003, box(-1.66, 0.700, -1.53, 0.810, 0.012)) + P("Paint", 0.006, box(-1.652, 0.708, -1.538, 0.802, 0.010)),
    top_parts=P("Trim", 0.005, box(-0.62, 0.985, 0.62, 1.015, 0.01)),
    bands=[("front", 0.216, 0.268, "Trim", 0.008), ("front", 0.402, 0.518, "Trim", 0.020), ("rear", 0.412, 0.520, "Trim", 0.020)] + shut(0.556),
    cut_front=[(_256_lower, 0.040, False)],
    front=(
        # the chrome framed grille, split in two under the shield
        M("Chrome", 0.016, _256_grille) + P("Rubber", 0.020, _256_half, True)
        + bars("Chrome", 0.025, _256_half, 6, 0.006, both=True)
        + bars("Trim", 0.025, _256_half, 7, 0.006, True, True)
        + M("Chrome", 0.030, [(0.0, 0.745), (0.032, 0.738), (0.030, 0.700), (0.0, 0.675)]) + M("Glass", 0.034, [(0.0, 0.738), (0.024, 0.732), (0.023, 0.703), (0.0, 0.685)])
        + P("Accent", 0.031, box(-0.330, 0.590, -0.270, 0.620, 0.004))
        + mesh(_256_lower, 9, 5, "Trim", 0.030, thick=0.006) + plate(0.450, depth=0.034)
        + lamp(box(0.330, 0.292, 0.510, 0.368, 0.008), 0.009, edge="Trim")
    ),
    # one wide lamp a side, the corner lamp round the wing
    front_wrap=(
        P("Trim", 0.004, [(0.392, 0.580), (0.420, 0.742), (0.970, 0.733), (0.985, 0.580)], True)
        + P("Chrome", 0.009, [(0.404, 0.587), (0.430, 0.735), (0.712, 0.733), (0.712, 0.587)], True)
        + P("HeadLight", 0.013, [(0.418, 0.596), (0.441, 0.726), (0.702, 0.724), (0.702, 0.596)], True)
        + P("Chrome", 0.016, box(0.510, 0.602, 0.655, 0.718, 0.045), True) + P("HeadLight", 0.019, box(0.518, 0.610, 0.647, 0.710, 0.040), True)
        + P("HeadLight", 0.011, [(0.722, 0.587), (0.722, 0.732), (0.960, 0.725), (0.972, 0.587)], True)
        + bars("Chrome", 0.014, [(0.722, 0.587), (0.722, 0.732), (0.960, 0.725), (0.972, 0.587)], 9, 0.006, True, True)
    ),
    rear=(
        P("Trim", 0.005, box(-0.305, 0.668, 0.305, 0.852, 0.012)) + plate(0.765)
        + badge(0.915, 0.030) + P("Trim", 0.012, oval(0.0, 0.612, 0.014))
    ),
    rear_wrap=(
        P("Trim", 0.005, [(0.520, 0.588), (0.545, 0.872), (0.965, 0.872), (0.975, 0.588)], True)
        + P("Accent", 0.012, [(0.546, 0.805), (0.552, 0.864), (0.956, 0.864), (0.958, 0.805)], True)
        + P("TailLight", 0.012, [(0.537, 0.700), (0.545, 0.799), (0.959, 0.799), (0.962, 0.700)], True)
        + P("HeadLight", 0.012, [(0.533, 0.662), (0.536, 0.694), (0.962, 0.694), (0.964, 0.662)], True)
        + P("TailLight", 0.012, [(0.528, 0.595), (0.533, 0.656), (0.964, 0.656), (0.967, 0.595)], True)
        + bars("Trim", 0.015, [(0.537, 0.700), (0.545, 0.799), (0.959, 0.799), (0.962, 0.700)], 4, 0.005, both=True)
    ),
    # the slim spoiler that stands up from the boot lid
    wing_rear=dict(path=[(0.0, -1.920, 1.085), (0.50, -1.915, 1.085), (0.600, -1.905, 1.075)], chord=0.17, thick=0.022, mat="Paint",
                   legs=[(0.40, -1.99, 1.078)]),
    seams=[seam("rear", [(0.500, 0.965), (0.475, 0.600), (0.0, 0.600)]), seam("top", [(0.745, 0.95), (0.690, 1.60), (0.640, 2.02)])],
    exhaust=[(-0.540, 0.036), (-0.450, 0.036)],
)

# ------------------------------------------------------------------ Cavallari F535
# measured on the factory drawing: 4250 long, 980 front overhang, 1170 high
_f535_mouth = sym([(0.0, 0.458), (0.440, 0.458), (0.478, 0.452), (0.494, 0.436), (0.486, 0.405), (0.455, 0.370), (0.405, 0.342), (0.330, 0.325), (0.200, 0.313), (0.0, 0.308)])
_f535_tail = ((0.082, "Trim"), (0.073, "TailLight"), (0.044, "Trim"), (0.038, "Chrome"), (0.033, "TailLight"))  # rings
_f535_lamp = box(0.555, 0.380, 0.850, 0.460, 0.028)
_f535_slot = sym([(0.0, 0.402), (0.640, 0.402), (0.680, 0.415), (0.655, 0.372), (0.0, 0.368)])
CARS["cavallari_f535"] = dict(
    paint="#c8101a", wheel="fivearm", wheelbase=2.45, width=0.970, cabin=(0.785, 0.575), track=(0.825, 0.840), tyre=(1.10, 1.35), arch=(0.380, 0.395), handles=False, seats=2,
    nose=[(0.135, 2.140), (0.165, 2.205), (0.215, 2.225), (0.270, 2.195), (0.360, 2.205), (0.460, 2.245), (0.492, 2.240), (0.515, 2.175), (0.545, 2.090)],
    sweep_f=(0.20, 2.5), nose_w=0.86, round=(0.06, 0.16, 0.045),
    tail=[(0.19, -1.900), (0.28, -2.000), (0.43, -2.055), (0.585, -2.067), (0.610, -2.010), (0.78, -1.960), (0.850, -1.930)],
    sweep_r=(0.11, 3.0), tail_w=0.90, sill=0.14,
    top=[(-1.72, 0.850), (-1.28, 0.860), (-0.7, 0.835), (-0.2, 0.795), (0.5, 0.788), (0.9, 0.808), (1.08, 0.808), (1.27, 0.780), (1.6, 0.708), (1.90, 0.615)],
    plan=[(-2.0, 1.0), (-1.28, 1.0), (0.0, 0.975), (1.27, 0.975), (2.2, 0.97)],
    waist=[(-2.0, 0.605), (-1.28, 0.600), (-0.4, 0.570), (0.8, 0.525), (1.65, 0.500), (2.2, 0.490)], step=0.006, shoulder=0.130, tuck=0.030, flare=0.012,
    roof=[(-1.72, 0.870), (-1.28, 0.975), (-0.90, 1.060), (-0.58, 1.128), (-0.26, 1.160), (0.10, 1.160), (0.32, 1.120), (0.62, 0.975), (0.98, 0.815)],
    rglass=-0.56, fglass=0.30, bow=(0.20, 0.0), doors=(0.82, -0.38), rscreen=(0.84, -0.98), rtop=-0.60,
    sails=[(-1.80, 0.850), (-1.00, 0.905), (-0.60, 1.105), (-0.56, 1.30)],
    side=[[(-0.335, 0.820), (-0.255, 1.082), (0.0, 1.095), (0.215, 1.080), (0.48, 0.955), (0.735, 0.815)],
          [(-0.400, 0.850), (-0.325, 1.078), (-0.545, 1.040), (-0.740, 0.965), (-0.870, 0.875)]],
    shuts=[[(0.800, 0.735), (0.825, 0.640), (0.825, 0.280)], [(-0.400, 0.760), (-0.425, 0.640), (-0.415, 0.520), (-0.345, 0.275)]],
    cut_side=[([(0.790, 0.505), (-0.250, 0.545), (-0.305, 0.530), (-0.300, 0.465), (-0.235, 0.375), (-0.090, 0.320), (0.790, 0.290)], (0.0, 0.130), "Paint"),
              ([(0.630, 0.235), (-0.290, 0.240), (-0.262, 0.178), (0.630, 0.160)], (0.0, 0.045), "Paint")],
    lines=[("Trim", 0.017, 0.004, [(1.66, 0.500), (0.8, 0.528), (-0.4, 0.572), (-1.28, 0.598), (-1.72, 0.603)]),
           ("Trim", 0.013, 0.003, [(0.86, 0.265), (-0.86, 0.265)])],
    side_parts=rings(-0.290, 0.650, ((0.026, "Trim"), (0.018, "Chrome")), 0.004, False)
    + P("Trim", 0.003, oval(-0.815, 0.765, 0.078, 0.042)) + P("Paint", 0.006, oval(-0.815, 0.765, 0.070, 0.035))
    + P("Accent", 0.008, oval(0.930, 0.580, 0.020)),
    top_parts=(
        # the vent across the rear of the bonnet lid
        P("Rubber", 0.004, [(-0.400, 1.180), (0.400, 1.180), (0.415, 1.235), (-0.415, 1.235)]) + P("Paint", 0.008, box(-0.020, 1.180, 0.020, 1.240))
        + P("Accent", 0.005, box(-0.018, 2.010, 0.018, 2.050))
        # the slatted engine lid with its hump
        + [p for k in range(10) for p in P("Rubber", 0.004, box(0.235, -1.045 - 0.068 * k, 0.475 + 0.006 * k, -1.013 - 0.068 * k, 0.010), True)]
        + P("Rubber", 0.004, box(-0.480, -1.738, 0.480, -1.710, 0.008))
        + P("Paint", 0.022, [(0.150, -1.030), (0.200, -1.080), (0.190, -1.560), (0.150, -1.610), (-0.150, -1.610), (-0.190, -1.560), (-0.200, -1.080), (-0.150, -1.030)])
        + P("Rubber", 0.024, box(-0.130, -1.120, 0.130, -1.060, 0.020))
    ),
    bands=shut(0.498, ("front",)) + shut(0.598, ("rear",)),
    cut_front=[(_f535_mouth, 0.060, False)],
    cut_rear=[(_f535_slot, 0.040, False), (box(0.420, 0.225, 0.610, 0.325, 0.030), 0.05, True)],
    front=(mesh(_f535_mouth, 0, 5, "Trim", 0.032, thick=0.007) + P("Chrome", 0.052, oval(0.0, 0.385, 0.017, 0.036))
           + rings(0.535, 0.290, ((0.053, "Trim"), (0.048, "Chrome"), (0.041, "HeadLight"), (0.014, "Chrome")), 0.006, True)
           + plate(0.215, depth=0.024, h=0.090, w=0.44)),
    front_wrap=(
        P("Trim", 0.003, _f535_lamp, True) + P("Chrome", 0.006, shrink(_f535_lamp, 0.006), True)
        + P("HeadLight", 0.010, box(0.566, 0.391, 0.712, 0.449, 0.018), True) + P("Accent", 0.010, box(0.716, 0.391, 0.839, 0.449, 0.018), True)
    ),
    rear=(
        rings(0.745, 0.690, _f535_tail, 0.006, True)
        + rings(0.580, 0.690, _f535_tail, 0.006, True)
        + P("Rubber", 0.004, sym([(0.0, 0.835), (0.640, 0.825), (0.740, 0.800), (0.640, 0.788), (0.0, 0.792)]))
        + P("Chrome", 0.008, oval(0.0, 0.690, 0.016, 0.036)) + plate(0.500)
    ),
    wing_rear=dict(path=[(0.0, -1.835, 0.880), (0.45, -1.830, 0.877), (0.66, -1.815, 0.866), (0.76, -1.790, 0.845)], chord=0.135, thick=0.030, mat="Paint"),
    seams=[seam("top", [(0.435, 1.24), (0.455, 2.105), (0.0, 2.125)]), seam("top", [(0.475, 2.085), (0.475, 1.820), (0.760, 1.810)]),
           seam("top", [(0.760, 2.060), (0.785, 1.70), (0.785, 1.02)])],
    exhaust=[(-0.555, 0.038, 0.275), (-0.475, 0.038, 0.275), (0.475, 0.038, 0.275), (0.555, 0.038, 0.275)],
)

# ------------------------------------------------------------------ Tomatti Tiger
_tiger_mouth = box(-0.455, 0.245, 0.455, 0.350, 0.010)
_tiger_hole = box(0.660, 0.245, 0.762, 0.350, 0.014)
_tiger_arch = [(0.365, 0.290), (0.755, 0.290), (0.800, 0.150), (0.385, 0.150)]
_tiger_pipes = [(0.435, 0.445), (0.545, 0.445), (0.580, 0.432), (0.595, 0.400), (0.580, 0.368), (0.545, 0.355), (0.435, 0.355), (0.400, 0.368), (0.385, 0.400), (0.400, 0.432)]
CARS["tomatti_tiger"] = dict(
    paint="#c8141c", wheel="ten", wheelbase=2.515, width=0.985, cabin=(0.775, 0.525), track=(0.830, 0.845), tyre=(1.20, 1.60), arch=(0.380, 0.400), handles=False, seats=2, mirror="Trim",
    nose=[(0.110, 2.080), (0.118, 2.165), (0.150, 2.170), (0.175, 2.130), (0.240, 2.130), (0.395, 2.155), (0.412, 2.135), (0.500, 2.122), (0.535, 2.050)],
    sweep_f=(0.24, 2.6), nose_w=0.86, round=(0.05, 0.17, 0.040),
    tail=[(0.145, -2.060), (0.30, -2.145), (0.49, -2.190), (0.502, -2.090), (0.700, -2.075), (0.770, -2.040)],
    sweep_r=(0.07, 3.0), tail_w=0.92, sill=0.15,
    top=[(-1.80, 0.785), (-1.28, 0.840), (-0.80, 0.840), (-0.3, 0.800), (0.4, 0.785), (0.85, 0.800), (1.05, 0.785), (1.27, 0.750), (1.60, 0.680), (1.90, 0.585)],
    wing=[(-2.1, 0.025), (-1.5, 0.030), (-0.9, 0.0), (0.8, 0.0), (1.27, 0.030), (1.9, 0.010)],
    plan=[(-2.0, 0.985), (-1.28, 1.0), (-0.3, 0.945), (0.4, 0.930), (1.27, 0.975), (2.2, 0.965)],
    waist=[(-2.0, 0.500), (-0.9, 0.455), (0.8, 0.420), (2.1, 0.405)], step=0.004, shoulder=0.145, tuck=0.0, flare=0.022,
    roof=[(-1.88, 0.810), (-1.40, 0.915), (-1.0, 1.000), (-0.62, 1.070), (-0.30, 1.098), (0.0, 1.095), (0.12, 1.070), (0.45, 0.930), (0.80, 0.805)],
    rglass=-0.60, fglass=0.10, bow=(0.08, 0.0), doors=(0.86, -0.12), rscreen=(0.80, -0.82), rtop=-0.64, taper=(0.03, 0.03),
    sails=[(-1.95, 0.775), (-1.28, 0.855), (-0.84, 0.870), (-0.64, 1.045), (-0.60, 1.30)],
    side=[[(-0.285, 0.825), (-0.335, 1.018), (0.045, 1.022), (0.330, 0.900), (0.540, 0.818)],
          [(-0.335, 0.835), (-0.385, 1.016), (-0.545, 1.000), (-0.445, 0.845)]],
    shuts=[[(0.850, 0.730), (0.870, 0.630), (0.870, 0.270)], [(-0.300, 0.770), (-0.170, 0.600), (-0.090, 0.450), (-0.060, 0.270), (0.870, 0.270)]],
    cut_side=[([(-0.420, 0.375), (-0.555, 0.545), (-0.790, 0.555), (-0.760, 0.350)], (0.020, 0.060), "Rubber")],
    lines=[("Trim", 0.013, 0.003, [(1.66, 0.405), (0.872, 0.418), (-0.06, 0.436)]),
           ("Paint", 0.120, 0.030, [(0.84, 0.190), (-0.84, 0.215)])],
    side_parts=(
        # the slatted rear corner of the cabin
        P("Trim", 0.006, [(-0.470, 0.850), (-0.570, 1.004), (-0.690, 0.975), (-0.790, 0.868)])
        + [p for k in range(6) for p in P("Paint", 0.014, [(-0.495 - 0.014 * k, 0.871 + 0.021 * k), (-0.495 - 0.014 * k, 0.879 + 0.021 * k),
                                                         (-0.772 + 0.016 * k, 0.884 + 0.018 * k), (-0.772 + 0.016 * k, 0.876 + 0.018 * k)])]
        + P("Trim", 0.006, box(-0.150, 0.655, -0.040, 0.700, 0.008)) + P("Chrome", 0.010, box(-0.142, 0.662, -0.095, 0.693, 0.005))
        + P("Accent", 0.008, oval(1.740, 0.470, 0.022))
        # the upright panel that carries the wing
        + P("Trim", 0.004, [(-1.690, 0.500), (-1.830, 0.765), (-1.990, 0.765), (-1.990, 0.500)]) + P("Paint", 0.016, [(-1.705, 0.506), (-1.838, 0.760), (-1.990, 0.760), (-1.990, 0.506)])
    ),
    top_parts=(
        P("Rubber", 0.004, [(0.070, 1.830), (0.085, 1.800), (0.235, 1.650), (0.235, 1.800)], True)
        + P("Chrome", 0.006, box(-0.018, 1.975, 0.018, 2.015)) + P("Glass", 0.008, box(-0.007, 1.978, 0.007, 2.012))
        + P("Rubber", 0.004, box(0.060, 0.930, 0.440, 0.985, 0.010), True)
        + P("Paint", 0.016, box(-0.030, -2.000, 0.030, -0.900, 0.010))
    ),
    bands=shut(0.404, ("front",)),
    cut_front=[(_tiger_mouth, 0.070, False), (_tiger_hole, 0.060, True)],
    cut_rear=[(_tiger_pipes, 0.050, True), (_tiger_arch, 0.150, True), (box(-0.240, 0.215, 0.240, 0.290), 0.05, False)],
    front=(mesh(_tiger_mouth, 34, 4, "Trim", 0.022, thick=0.003)
           + P("Rubber", 0.006, box(0.486, 0.238, 0.634, 0.354, 0.014), True) + P("Chrome", 0.010, box(0.506, 0.258, 0.612, 0.336, 0.012), True)
           + P("HeadLight", 0.014, box(0.512, 0.264, 0.606, 0.330, 0.010), True)
           + P("Trim", 0.004, box(0.526, 0.414, 0.744, 0.476, 0.006), True) + P("HeadLight", 0.008, box(0.534, 0.421, 0.604, 0.469), True)
           + P("Accent", 0.008, box(0.608, 0.421, 0.737, 0.469), True)),
    rear=(
        P("Rubber", 0.006, [(0.372, 0.528), (0.362, 0.668), (0.800, 0.662), (0.808, 0.528)], True)
        + P("TailLight", 0.011, box(0.374, 0.536, 0.424, 0.658), True)
        + [p for a, b in ((0.430, 0.520), (0.526, 0.616), (0.622, 0.718)) for p in P("TailLight", 0.011, box(a, 0.602, b, 0.658), True)]
        + [p for a, b in ((0.430, 0.520), (0.526, 0.718)) for p in P("Rim", 0.010, box(a, 0.536, b, 0.596), True)]
        + P("Rim", 0.010, box(0.724, 0.536, 0.794, 0.655), True)
        + plate(0.590, h=0.120, w=0.50)
        + [p for x in (0.447, 0.533) for p in rings(x, 0.400, ((0.040, "Chrome"), (0.032, "Rubber")), 0.040, True)]
        + bars("Paint", 0.050, box(-0.240, 0.215, 0.240, 0.290), 7, 0.016, True)
    ),
    fins=[(0.700, 0.840, -1.800, -2.060, 0.050), (0.800, 0.835, -1.850, -2.100, 0.046), (0.900, 0.815, -1.880, -2.120, 0.042),
          (0.955, 0.775, -1.895, -2.125, 0.038), (0.975, 0.735, -1.900, -2.125, 0.036)],
    wing_rear=dict(path=[(0.0, -1.890, 0.985), (0.735, -1.890, 0.975)], chord=0.235, thick=0.036, mat="Paint"),
    wing_cowl=dict(path=[(0.0, 1.050, 0.850), (0.480, 1.030, 0.850), (0.720, 0.965, 0.842)], chord=0.085, thick=0.022, mat="Paint",
                   legs=((0.0, 1.010, 0.843), (0.460, 1.000, 0.843))),
    seams=[seam("top", [(0.475, 0.93), (0.475, 1.30), (0.440, 2.03), (0.400, 2.06), (0.0, 2.07)]),
           seam("top", [(0.520, 1.930), (0.770, 1.900), (0.780, 1.600), (0.525, 1.625), (0.520, 1.930)]), seam("rear", [(0.0, 0.702), (0.780, 0.702), (0.780, 0.770)])],
    exhaust=[],
)

# ------------------------------------------------------------------ Bizarro 2000
_biz_mouth = sym([(0.0, 0.424), (0.395, 0.424), (0.412, 0.408), (0.392, 0.318), (0.350, 0.298), (0.0, 0.292)])
_biz_slot = [(0.040, 0.508), (0.390, 0.530), (0.395, 0.518), (0.075, 0.488)]
_biz_lamp = soft([(0.390, 2.040), (0.430, 1.950), (0.550, 1.820), (0.680, 1.725), (0.775, 1.715), (0.815, 1.790), (0.760, 1.905), (0.590, 2.020)], 1)
_biz_amber = soft([(0.375, 2.055), (0.450, 1.950), (0.620, 1.780), (0.785, 1.705), (0.838, 1.790), (0.780, 1.930), (0.600, 2.052)], 1)
_biz_fog = box(0.480, 0.305, 0.840, 0.420, 0.055)
_biz_tail = [(0.190, 0.628), (0.640, 0.632), (0.760, 0.622), (0.795, 0.585), (0.780, 0.530), (0.720, 0.502), (0.235, 0.502)]
_biz_grille = sym([(0.0, 0.420), (0.385, 0.420), (0.400, 0.405), (0.365, 0.235), (0.340, 0.220), (0.0, 0.215)])
_biz_intake = [(-0.470, 0.545), (-0.560, 0.585), (-0.670, 0.580), (-0.745, 0.515), (-0.770, 0.420), (-0.750, 0.315), (-0.690, 0.260), (-0.470, 0.255)]
CARS["bizarro_2000"] = dict(
    paint="#d3121a", wheel="wires", wheelbase=2.55, width=0.965, cabin=(0.790, 0.600), track=(0.825, 0.840), tyre=(1.15, 1.45), arch=(0.385, 0.390), handles=False,
    nose=[(0.145, 2.120), (0.210, 2.190), (0.300, 2.235), (0.400, 2.262), (0.470, 2.255), (0.520, 2.215), (0.560, 2.160), (0.605, 2.085)],
    sweep_f=(0.34, 2.3), nose_w=0.84, round=(0.16, 0.16, 0.045),
    tail=[(0.175, -1.960), (0.30, -2.030), (0.46, -2.070), (0.650, -2.065), (0.685, -2.085), (0.735, -2.075)],
    sweep_r=(0.20, 2.6), tail_w=0.90, sill=0.17,
    top=[(-1.80, 0.740), (-1.28, 0.825), (-0.90, 0.865), (-0.40, 0.865), (0.3, 0.850), (0.8, 0.855), (1.15, 0.845), (1.27, 0.828), (1.60, 0.755), (1.90, 0.655)],
    wing=[(-2.1, 0.115), (-1.6, 0.095), (-1.1, 0.045), (-0.6, 0.0), (2.0, 0.0)],
    waist=[(-2.0, 0.680), (-1.28, 0.690), (0.0, 0.660), (1.27, 0.600), (2.1, 0.460)], shoulder=0.160, tuck=0.045, flare=0.018,
    roof=[(0.235, 1.150), (0.275, 1.160), (0.330, 1.145), (0.600, 1.010), (0.850, 0.890), (0.960, 0.862)],
    rglass=0.240, rtop=0.235, fglass=0.315, bow=(0.22, 0.0), open=-0.42, doors=(0.80, -0.30),
    side=[[(0.10, 0.70), (0.10, 1.130), (0.275, 1.128), (0.540, 0.985), (0.740, 0.890), (0.750, 0.70)]],
    shuts=[[(0.800, 0.790), (0.805, 0.560), (0.790, 0.290), (0.700, 0.260), (0.0, 0.235)], [(-0.300, 0.790), (-0.320, 0.700), (-0.300, 0.600)]],
    cut_side=[([(0.640, 0.300), (0.300, 0.405), (0.0, 0.500), (-0.300, 0.580), (-0.500, 0.612), (-0.680, 0.605), (-0.775, 0.530), (-0.800, 0.420),
                (-0.775, 0.300), (-0.700, 0.240), (-0.450, 0.232), (0.0, 0.245), (0.500, 0.265)], (0.0, 0.165), "Paint")],
    lines=[("Trim", 0.022, 0.004, [(0.800, 0.715), (1.08, 0.712)])],
    side_parts=(
        P("Rubber", -0.118, _biz_intake) + bars("Trim", -0.108, _biz_intake, 9, 0.006, upright=True)
        + P("Paint", 0.014, oval(-0.400, 0.800, 0.060, 0.044)) + P("Rubber", 0.018, oval(-0.400, 0.800, 0.046, 0.033))
        + P("Chrome", 0.004, box(-0.870, 0.355, -0.812, 0.378))
        + P("Trim", 0.004, [(-1.720, 0.690), (-2.000, 0.700), (-2.000, 0.680), (-1.720, 0.672)])
    ),
    bonnet_lamps=True,
    top_parts=(
        P("Accent", 0.003, _biz_amber, True) + P("Chrome", 0.007, _biz_lamp, True) + P("HeadLight", 0.011, shrink(_biz_lamp, 0.012), True)
        + rings(0.680, 1.840, ((0.052, "Chrome"), (0.040, "HeadLight")), 0.014, True)
        # the ribbed cowl at the foot of the windscreen
        + P("Rubber", 0.012, [(0.0, 1.345), (0.35, 1.310), (0.62, 1.205), (0.72, 1.090), (0.62, 1.095), (0.35, 1.180), (0.0, 1.215),
                              (-0.35, 1.180), (-0.62, 1.095), (-0.72, 1.090), (-0.62, 1.205), (-0.35, 1.310)])
        # the slatted vents on the outside of the fairings
        + P("Rubber", 0.004, [(0.450, -0.560), (0.610, -0.580), (0.590, -0.960), (0.540, -1.000)], True)
        + [p for k in range(6) for p in P("Chrome", 0.010, [(0.470 + 0.012 * k, -0.606 - 0.060 * k), (0.600 - 0.002 * k, -0.606 - 0.060 * k),
                                                         (0.600 - 0.002 * k, -0.594 - 0.060 * k), (0.470 + 0.012 * k, -0.594 - 0.060 * k)], True)]
    ),
    cut_front=[(_biz_mouth, 0.060, False), (_biz_slot, 0.030, True), (sym([(0.0, 0.205), (0.34, 0.205), (0.42, 0.146), (0.0, 0.146)]), 0.10, False)],
    cut_rear=[(_biz_grille, 0.045, False)],
    front=(bars("Chrome", 0.045, _biz_mouth, 4, 0.006) + P("Chrome", 0.006, oval(0.0, 0.530, 0.022, 0.014))),
    front_wrap=(
        P("Rubber", 0.004, _biz_fog, True) + P("Rim", 0.007, box(0.495, 0.318, 0.825, 0.407, 0.045), True)
        + P("Chrome", 0.011, box(0.540, 0.325, 0.680, 0.400, 0.010), True) + P("HeadLight", 0.015, box(0.548, 0.333, 0.672, 0.392, 0.008), True)
        + rings(0.755, 0.362, ((0.045, "Chrome"), (0.037, "Glass"), (0.016, "HeadLight")), 0.011, True)
    ),
    rear=(
        P("Rubber", 0.005, sym([(0.0, 0.622), (0.190, 0.622), (0.230, 0.506), (0.0, 0.506)])) + bars("Trim", 0.011, box(-0.20, 0.510, 0.20, 0.618), 8, 0.006)
        + badge(0.565, 0.030, core="TailLight")
        + mesh(_biz_grille, 0, 9, "Trim", 0.030, thick=0.008) + plate(0.320, depth=0.050, h=0.110, w=0.42)
    ),
    rear_wrap=(P("Glass", 0.005, _biz_tail, True) + P("TailLight", 0.010, shrink(_biz_tail, 0.030), True)
               + P("HeadLight", 0.011, [(0.205, 0.616), (0.290, 0.617), (0.325, 0.514), (0.243, 0.513)], True)),
    humps=[(-0.380, 0.360, 0.255, 0.985, 0.780), (-0.420, 0.360, 0.275, 1.000, 0.780), (-0.560, 0.365, 0.275, 0.985, 0.780), (-0.800, 0.375, 0.265, 0.945, 0.780),
           (-1.050, 0.390, 0.235, 0.890, 0.760), (-1.250, 0.400, 0.180, 0.830, 0.740)],
    wing_rear=dict(path=[(0.0, -1.860, 0.882), (0.520, -1.850, 0.880), (0.760, -1.820, 0.866), (0.860, -1.800, 0.835)], chord=0.190, thick=0.040, mat="Paint"),
    seams=[seam("top", [(0.0, -1.560), (0.560, -1.540), (0.640, -1.700)])],
    exhaust=[(-0.560, 0.040, 0.200), (-0.470, 0.040, 0.200), (0.470, 0.040, 0.200), (0.560, 0.040, 0.200)],
)

# ------------------------------------------------------------------ Cavallari 256
# measured on a side photo: wheelbase 2550, length 4480, 1976 wide, 1135 high
_c256_mouth = sym([(0.0, 0.452), (0.395, 0.452), (0.425, 0.436), (0.412, 0.372), (0.372, 0.326), (0.300, 0.309), (0.0, 0.305)])
_c256_lamp = [(0.448, 0.420), (0.474, 0.447), (0.776, 0.445), (0.792, 0.432), (0.772, 0.356), (0.735, 0.325), (0.440, 0.322), (0.426, 0.338)]
_c256_panel = sym([(0.0, 0.738), (0.935, 0.738), (0.940, 0.582), (0.0, 0.582)])
_c256_slot = sym([(0.0, 0.372), (0.330, 0.372), (0.385, 0.398), (0.560, 0.398), (0.515, 0.322), (0.480, 0.312), (0.0, 0.312)])


def _c256_strake(k):
    """One of the five blades along the door, rising towards the rear."""
    a, b = 0.322 + 0.0475 * k, 0.362 + 0.056 * k
    return (P("Trim", 0.003, [(0.600, a - 0.014), (0.600, a), (-0.250, b - 0.010), (-0.250, b - 0.028)])
            + P("Paint", 0.010, [(0.615, a), (0.615, a + 0.014), (-0.575, b + 0.014), (-0.575, b)]))


CARS["cavallari_256"] = dict(
    paint="#cf1019", wheel="broad", wheelbase=2.55, width=0.985, cabin=(0.725, 0.560), track=(0.820, 0.850), tyre=(1.10, 1.45), arch=(0.368, 0.385), handles=False, seats=2,
    nose=[(0.165, 2.310), (0.205, 2.345), (0.260, 2.310), (0.330, 2.322), (0.440, 2.350), (0.495, 2.345), (0.525, 2.300), (0.560, 2.200)],
    sweep_f=(0.20, 2.6), nose_w=0.88, round=(0.05, 0.13, 0.030),
    tail=[(0.220, -1.850), (0.300, -1.955), (0.390, -2.065), (0.450, -2.115), (0.550, -2.122), (0.574, -2.035), (0.742, -2.025), (0.764, -2.050), (0.830, -2.040)],
    sweep_r=(0.05, 4.0), tail_w=0.985, sill=0.16,
    top=[(-1.90, 0.838), (-1.28, 0.862), (-0.70, 0.838), (-0.20, 0.800), (0.50, 0.772), (0.90, 0.776), (1.10, 0.764), (1.30, 0.740), (1.60, 0.692), (1.90, 0.628)],
    plan=[(-2.1, 1.0), (-1.28, 1.0), (-0.65, 0.985), (-0.20, 0.958), (0.60, 0.938), (1.27, 0.945), (2.3, 0.935)],
    waist=[(-2.0, 0.745), (-1.28, 0.765), (-0.80, 0.750), (-0.30, 0.705), (0.20, 0.640), (0.70, 0.590), (1.27, 0.555), (1.65, 0.520), (2.2, 0.512)], step=0.012, shoulder=0.085, tuck=0.030, flare=0.012,
    roof=[(-1.90, 0.850), (-1.50, 0.945), (-1.00, 1.055), (-0.65, 1.108), (-0.30, 1.134), (-0.05, 1.134), (0.20, 1.098), (0.50, 0.985), (1.00, 0.788)],
    rglass=-0.78, fglass=0.20, bow=(0.20, 0.0), doors=(0.80, -0.26), rscreen=(0.84, -0.96), rtop=-0.80, taper=(0.03, 0.10),
    sails=[(-1.95, 0.845), (-1.00, 0.885), (-0.82, 1.065), (-0.78, 1.30)],
    side=[[(-0.240, 0.825), (-0.300, 1.074), (-0.05, 1.076), (0.130, 1.050), (0.330, 0.962), (0.560, 0.820)],
          [(-0.305, 0.830), (-0.360, 1.070), (-0.640, 1.052), (-0.690, 0.862)]],
    shuts=[[(0.835, 0.720), (0.850, 0.600), (0.850, 0.215)], [(-0.262, 0.790), (-0.262, 0.215)], [(0.850, 0.215), (-0.262, 0.215)]],
    # the door's ribbed hollow, which ends in the big intake
    cut_side=[([(0.640, 0.572), (-0.250, 0.620), (-0.250, 0.318), (0.640, 0.296)], (0.0, 0.050), "Paint"),
              ([(-0.256, 0.620), (-0.560, 0.645), (-0.605, 0.625), (-0.590, 0.520), (-0.560, 0.390), (-0.500, 0.330), (-0.420, 0.316), (-0.256, 0.312)], (0.050, 0.115), "Rubber")],
    lines=[("Trim", 0.013, 0.003, [(1.66, 0.514), (2.10, 0.512)]), ("Trim", 0.013, 0.003, [(0.86, 0.205), (-0.86, 0.225)])],
    side_parts=[p for k in range(5) for p in _c256_strake(k)]
    + P("Trim", 0.003, oval(-0.850, 0.950, 0.074, 0.056)) + P("Paint", 0.006, oval(-0.850, 0.950, 0.067, 0.049))
    + P("Accent", 0.006, box(1.720, 0.458, 1.820, 0.486, 0.004)) + P("TailLight", 0.006, box(-1.790, 0.532, -1.690, 0.560, 0.004)),
    top_parts=(
        # the radiator breathes out through a slot at the foot of the windscreen
        P("Paint", 0.016, [(-0.400, 1.345), (0.400, 1.345), (0.440, 1.225), (-0.440, 1.225)])
        + P("Rubber", 0.006, box(-0.395, 1.340, 0.395, 1.372, 0.008))
        # black engine lid between its two slatted sides, then the blades across the tail
        + P("Rubber", 0.006, box(-0.480, -1.450, 0.480, -1.000, 0.020)) + P("Trim", 0.016, box(-0.265, -1.440, 0.265, -1.010, 0.015))
        + [p for k in range(11) for p in P("Paint", 0.014, box(0.285, -1.437 + 0.040 * k, 0.465, -1.419 + 0.040 * k), True)]
        + [p for k in range(6) for p in P("Rubber", 0.005, box(-0.500, -1.835 + 0.062 * k, 0.500, -1.805 + 0.062 * k, 0.006))]
    ),
    bands=shut(0.512, ("front",)) + [("front", 0.168, 0.192, "Rubber", 0.006)],
    cut_front=[(_c256_mouth, 0.060, False), ([(0.500, 0.282), (0.690, 0.282), (0.670, 0.242), (0.520, 0.242)], 0.060, True)],
    cut_rear=[(_c256_panel, 0.030, False), (_c256_slot, 0.060, False), ([(-0.215, 0.500), (0.215, 0.500), (0.185, 0.398), (-0.185, 0.398)], 0.025, False)],
    front=(
        mesh(_c256_mouth, 0, 3, "Chrome", 0.036, thick=0.006) + mesh(_c256_mouth, 6, 0, "Trim", 0.030, thick=0.006)
    ),
    front_wrap=(
        P("Trim", 0.003, _c256_lamp, True) + P("Chrome", 0.007, shrink(_c256_lamp, 0.007), True)
        # a bright inner lamp, ribbed glass beside it, the indicator at the outer end
        + P("HeadLight", 0.012, [(0.446, 0.336), (0.480, 0.432), (0.610, 0.432), (0.610, 0.336)], True)
        + [q for k in range(5) for q in P("Glass", 0.011, box(0.622 + 0.014 * k, 0.344, 0.627 + 0.014 * k, 0.432), True)]
        + P("Accent", 0.013, [(0.694, 0.345), (0.694, 0.434), (0.764, 0.434), (0.752, 0.358), (0.736, 0.345)], True)
    ),
    rear=(
        # the lamps glow through the slats
        P("TailLight", 0.012, box(0.520, 0.588, 0.800, 0.732), True) + P("Accent", 0.012, box(0.810, 0.588, 0.920, 0.732), True)
        + bars("Trim", 0.032, _c256_panel, 6, 0.022)
        + plate(0.449, depth=0.030, h=0.088, w=0.350)
        + P("Rubber", 0.006, sym([(0.0, 0.345), (0.470, 0.345), (0.470, 0.322), (0.0, 0.322)]))
    ),
    seams=[seam("top", [(0.430, 1.40), (0.430, 2.180)]), seam("top", [(0.815, 1.20), (0.800, 2.110)]), seam("top", [(0.430, 1.960), (0.805, 1.945)]),
           seam("rear", [(0.645, 0.765), (0.645, 0.820)]), seam("rear", [(0.590, 0.398), (0.810, 0.400), (0.805, 0.260)])],
    exhaust=[(-0.487, 0.033, 0.355), (-0.413, 0.033, 0.355), (0.413, 0.033, 0.355), (0.487, 0.033, 0.355)],
)

# ------------------------------------------------------------------ Lataura Devil
# measured on a side photo: wheelbase 2650, length 4460, 2040 wide, 1105 high
_devil_slats = [(-0.255, 0.432), (-0.500, 0.438), (-0.640, 0.300), (-0.635, 0.232), (-0.420, 0.228)]
_devil_lamp_hole = [(0.455, 0.292), (0.690, 0.292), (0.690, 0.185), (0.670, 0.168), (0.475, 0.168), (0.455, 0.185)]
_devil_grille = sym([(0.0, 0.795), (0.500, 0.795), (0.500, 0.640), (0.0, 0.640)])
_devil_vent = [(0.520, 0.610), (0.900, 0.610), (0.800, 0.535), (0.560, 0.535)]
CARS["lataura_devil"] = dict(
    paint="#5d2b93", wheel="teledial", wheelbase=2.65, width=1.015, cabin=(0.790, 0.500), track=(0.835, 0.860), tyre=(1.15, 1.60), arch=(0.368, 0.395), handles=False, seats=2,
    nose=[(0.120, 2.250), (0.155, 2.310), (0.195, 2.285), (0.300, 2.290), (0.420, 2.262), (0.475, 2.225), (0.500, 2.150)],
    sweep_f=(0.30, 2.5), nose_w=0.86, round=(0.045, 0.16, 0.050),
    tail=[(0.210, -1.800), (0.300, -1.950), (0.420, -2.075), (0.505, -2.090), (0.530, -2.000), (0.620, -2.020), (0.720, -2.010), (0.800, -1.990), (0.865, -1.960)],
    sweep_r=(0.10, 3.2), tail_w=0.94, sill=0.16,
    top=[(-1.90, 0.868), (-1.28, 0.895), (-0.70, 0.862), (-0.20, 0.818), (0.30, 0.772), (0.75, 0.728), (1.05, 0.745), (1.30, 0.728), (1.60, 0.668), (1.90, 0.585)],
    plan=[(-2.1, 1.0), (-1.28, 1.0), (-0.65, 0.985), (-0.20, 0.950), (0.60, 0.920), (1.27, 0.955), (2.3, 0.930)],
    waist=[(-2.0, 0.720), (-1.28, 0.750), (-0.50, 0.690), (0.30, 0.620), (0.90, 0.580), (1.27, 0.570), (1.70, 0.525), (2.2, 0.500)], shoulder=0.10, tuck=0.035, flare=0.012,
    roof=[(-1.80, 0.880), (-1.50, 0.930), (-1.10, 0.988), (-0.70, 1.040), (-0.35, 1.085), (0.0, 1.105), (0.20, 1.096), (0.42, 1.050), (0.80, 0.900), (1.16, 0.745)],
    rglass=-0.42, fglass=0.40, bow=(0.20, 0.0), doors=(0.90, -0.22), rscreen=(0.80, -0.62), rtop=-0.44, taper=(0.06, 0.10),
    sails=[(-1.85, 0.872), (-1.00, 0.935), (-0.62, 0.965), (-0.46, 1.055), (-0.42, 1.30)],
    side=[[(0.880, 0.740), (0.200, 0.812), (-0.110, 0.850), (-0.100, 1.040), (0.180, 1.048), (0.380, 1.010)],
          [(-0.190, 0.850), (-0.185, 1.040), (-0.320, 1.025), (-0.640, 0.900)]],
    shuts=[[(1.010, 0.700), (0.930, 0.560), (0.890, 0.420), (0.885, 0.285)], [(-0.205, 0.800), (-0.285, 0.690), (-0.285, 0.560), (-0.225, 0.440)],
           [(0.885, 0.285), (0.500, 0.335), (-0.090, 0.360), (-0.170, 0.395)]],
    # the hollow over the sill deepens into three slanted intakes
    cut_side=[([(0.800, 0.275), (0.300, 0.325), (-0.150, 0.372), (-0.250, 0.432), (-0.415, 0.228), (0.600, 0.218)], (0.0, 0.050), "Paint"),
              (_devil_slats, (0.050, 0.100), "Rubber")],
    side_parts=[p for k in range(2) for p in P("Paint", 0.006, [(-0.330 - 0.082 * k, 0.436), (-0.366 - 0.082 * k, 0.436), (-0.535 - 0.060 * k, 0.228), (-0.487 - 0.060 * k, 0.228)])]
    + P("Rubber", 0.004, [(-0.700, 0.910), (-0.740, 0.985), (-1.180, 0.945), (-1.060, 0.920)])  # the duct behind the window
    + P("Accent", 0.006, oval(1.660, 0.470, 0.016)),
    lines=[("Trim", 0.013, 0.003, [(-0.250, 0.448), (-0.870, 0.462)]), ("Trim", 0.013, 0.003, [(-1.70, 0.518), (-1.98, 0.518)])],
    bands=shut(0.482, ("front",)) + [("front", 0.118, 0.142, "Trim", 0.008)],
    wing_rear=dict(path=[(0.0, -1.620, 1.045), (0.600, -1.635, 1.045), (0.880, -1.690, 1.010), (0.915, -1.700, 0.985)], chord=0.255, thick=0.050, mat="Paint", legs=[(0.600, -1.735, 1.030)]),
    top_parts=(
        # intakes at the foot of the windscreen; slats in the engine lid
        P("Rubber", 0.003, [(0.610, 1.235), (0.760, 1.215), (0.745, 1.265), (0.660, 1.275)], True)
        + P("Rubber", 0.005, sym([(0.0, -0.980), (0.120, -0.980), (0.250, -1.330), (0.0, -1.330)][::-1]))
        + [p for k in range(7) for p in P("Trim", 0.014, box(-0.135 - 0.016 * k, -1.022 - 0.045 * k, 0.135 + 0.016 * k, -1.002 - 0.045 * k))]
        + P("Rubber", 0.006, sym([(0.0, -1.440), (0.400, -1.440), (0.420, -1.500), (0.0, -1.500)]))
    ),
    cut_front=[(_devil_lamp_hole, 0.060, True), ([(0.725, 0.285), (0.775, 0.285), (0.785, 0.215), (0.745, 0.205)], 0.040, True)],
    cut_rear=[(_devil_grille, 0.030, False), (_devil_vent, 0.050, True), ([(0.515, 0.820), (0.895, 0.815), (0.900, 0.640), (0.515, 0.640)], 0.022, True)],
    front=(
        P("Chrome", 0.045, box(0.468, 0.200, 0.568, 0.284, 0.012), True) + P("HeadLight", 0.050, box(0.476, 0.208, 0.560, 0.276, 0.010), True)
        + P("Chrome", 0.045, box(0.580, 0.200, 0.680, 0.284, 0.012), True) + P("HeadLight", 0.050, box(0.588, 0.208, 0.672, 0.276, 0.010), True)
        + P("Trim", 0.052, box(0.626, 0.208, 0.634, 0.276), True) + P("Trim", 0.052, box(0.588, 0.238, 0.672, 0.246), True)
    ),
    front_wrap=(
        P("Trim", 0.003, box(0.595, 0.362, 0.845, 0.452, 0.012), True) + P("Accent", 0.009, box(0.695, 0.372, 0.835, 0.442, 0.008), True)
        + P("HeadLight", 0.009, box(0.606, 0.372, 0.688, 0.442, 0.008), True)
    ),
    rear=(
        bars("Trim", 0.032, _devil_grille, 7, 0.014) + bars("Trim", 0.040, _devil_vent, 4, 0.010, both=True)
        + P("Paint", 0.006, [(0.525, 0.812), (0.885, 0.806), (0.890, 0.648), (0.525, 0.648)], True)
        + rings(0.620, 0.730, ((0.076, "Trim"), (0.069, "TailLight"), (0.030, "Trim"), (0.024, "TailLight")), 0.012, True)
        + rings(0.795, 0.727, ((0.076, "Trim"), (0.069, "Accent"), (0.030, "Trim"), (0.024, "Accent")), 0.012, True)
        + plate(0.585, w=0.48, h=0.095) + P("HeadLight", 0.008, box(0.470, 0.420, 0.570, 0.470, 0.006), True)
    ),
    seams=[seam("top", [(0.450, 1.36), (0.400, 2.140)]), seam("top", [(0.425, 1.740), (0.735, 1.720)]), seam("top", [(0.735, 1.720), (0.690, 1.960)]), seam("top", [(0.690, 1.960), (0.412, 1.990)]),
           seam("top", [(0.430, -1.000), (0.480, -1.900)]), seam("rear", [(0.340, 0.505), (0.330, 0.400)])],
    exhaust=[(s * x, 0.040, 0.315) for s in (-1, 1) for x in (0.300, 0.392)],
)

# ------------------------------------------------------------------ Buggio 100
# measured on side and front photos: wheelbase 2550, length 4400, 1940 wide, 1125 high
_buggio_lamp = [(0.190, 1.965), (0.280, 1.700), (0.625, 1.690), (0.632, 1.850), (0.745, 1.835), (0.700, 1.925), (0.610, 1.965)]
_buggio_grille = [(0.075, 0.262), (0.455, 0.262), (0.478, 0.240), (0.490, 0.140), (0.085, 0.140)]
_buggio_horse = sym([(0.0, 0.318), (0.028, 0.310), (0.046, 0.280), (0.044, 0.165), (0.0, 0.165)])
_buggio_cheek = [(0.695, 0.275), (0.770, 0.275), (0.775, 0.155), (0.695, 0.160)]
_buggio_tail_lamp = soft([(0.490, 0.765), (0.525, 0.795), (0.780, 0.795), (0.832, 0.755), (0.832, 0.660), (0.780, 0.620), (0.525, 0.620), (0.490, 0.650)], 2)
_buggio_black = sym([(0.0, 0.498), (0.890, 0.498), (0.760, 0.215), (0.0, 0.205)])
_buggio_slots = [box(0.145, 0.752, 0.245, 0.786, 0.006), box(0.285, 0.752, 0.400, 0.786, 0.006), box(0.300, 0.692, 0.400, 0.726, 0.006), box(0.300, 0.632, 0.400, 0.666, 0.006)]
CARS["buggio_100"] = dict(
    paint="#f4cd16", wheel="sevenarm", wheelbase=2.55, width=0.965, cabin=(0.735, 0.490), track=(0.790, 0.815), tyre=(1.15, 1.55), arch=(0.372, 0.388), handles=False, seats=2,
    nose=[(0.105, 2.265), (0.130, 2.302), (0.180, 2.272), (0.300, 2.285), (0.380, 2.262), (0.425, 2.215), (0.462, 2.120)],
    sweep_f=(0.34, 2.5), nose_w=0.84, round=(0.11, 0.17, 0.055),
    tail=[(0.190, -1.820), (0.260, -1.920), (0.380, -2.050), (0.500, -2.110), (0.535, -2.100), (0.555, -2.045), (0.640, -2.050), (0.740, -2.035), (0.815, -1.985), (0.862, -1.900)],
    sweep_r=(0.12, 3.0), tail_w=0.95, sill=0.14,
    top=[(-1.85, 0.862), (-1.28, 0.885), (-0.60, 0.862), (-0.20, 0.832), (0.50, 0.785), (0.90, 0.765), (1.10, 0.762), (1.30, 0.732), (1.60, 0.652), (1.90, 0.550)],
    plan=[(-2.1, 1.0), (-1.28, 1.0), (-0.65, 0.985), (-0.20, 0.965), (0.60, 0.955), (1.27, 0.975), (2.3, 0.960)],
    waist=[(-2.0, 0.745), (-1.28, 0.790), (-0.50, 0.760), (0.30, 0.700), (1.27, 0.600), (1.70, 0.520), (2.2, 0.450)], shoulder=0.095, tuck=0.030, flare=0.010,
    roof=[(-1.75, 0.895), (-1.40, 0.958), (-1.00, 1.025), (-0.60, 1.080), (-0.20, 1.115), (0.05, 1.122), (0.28, 1.098), (0.60, 0.985), (0.90, 0.860), (1.16, 0.762)],
    rglass=-0.36, fglass=0.26, bow=(0.19, 0.0), doors=(0.90, -0.22), rscreen=(0.80, -1.120), rtop=-0.40, taper=(0.04, 0.06),
    side=[[(0.820, 0.790), (-0.195, 0.870), (-0.225, 1.066), (0.060, 1.072), (0.270, 1.045), (0.560, 0.920)]],
    shuts=[[(1.000, 0.725), (0.990, 0.670), (0.870, 0.540), (0.815, 0.400), (0.800, 0.245)], [(-0.215, 0.830), (-0.215, 0.700), (-0.150, 0.520), (-0.060, 0.370), (0.030, 0.258)], [(0.800, 0.245), (0.030, 0.258)]],
    cut_side=[([(0.800, 0.392), (-0.480, 0.410), (-0.530, 0.392), (-0.600, 0.225), (0.760, 0.200)], (0.0, 0.075), "Paint")],
    side_parts=[p for y, z in ((-0.475, 1.030), (-0.480, 0.980), (-0.480, 0.925), (-0.630, 1.000), (-0.630, 0.945)) for p in P("Rubber", 0.004, oval(y, z, 0.056, 0.020, 8.0))]
    + P("Trim", 0.003, [(-0.245, 0.905), (-0.255, 1.050), (-0.262, 1.050), (-0.252, 0.905)]) + P("Trim", 0.003, [(-0.390, 0.950), (-0.370, 1.050), (-0.377, 1.050), (-0.397, 0.950)])
    + P("TailLight", 0.004, [(0.975, 0.600), (0.880, 0.495), (0.832, 0.380), (0.822, 0.285), (0.848, 0.285), (0.860, 0.370), (0.902, 0.478), (0.992, 0.580)])
    + P("Accent", 0.006, oval(1.130, 0.665, 0.014))
    + P("Rubber", 0.003, [(-1.740, 0.480), (-1.755, 0.480), (-1.775, 0.300), (-1.755, 0.295)]) + P("Trim", 0.003, [(-1.740, 0.490), (-1.960, 0.494), (-1.960, 0.487), (-1.740, 0.483)]),
    lines=[("Trim", 0.013, 0.003, [(-0.230, 0.800), (-0.490, 0.815)])],
    bonnet_lamps=True,
    bands=shut(0.400, ("front",)),
    wing_rear=dict(path=[(0.0, -1.600, 1.015), (0.620, -1.600, 1.015), (0.830, -1.640, 0.985)], chord=0.360, thick=0.045, mat="Paint", legs=[(0.520, -1.740, 1.000)]),
    mirror_at=((0.800, 0.690, 0.760), (0.880, 0.660, 0.925)),
    top_parts=(
        # lamps under clear covers, slats at their inner ends
        P("Rubber", 0.003, _buggio_lamp, True) + P("HeadLight", 0.009, [(0.290, 1.945), (0.345, 1.716), (0.610, 1.706), (0.612, 1.940)], True)
        + rings(0.395, 1.825, ((0.080, "Chrome"), (0.068, "HeadLight"), (0.024, "Chrome")), 0.012, True) + rings(0.555, 1.800, ((0.045, "Chrome"), (0.036, "HeadLight")), 0.012, True)
        + [q for k in range(4) for q in P("Paint", 0.009, [(0.222 + 0.018 * k, 1.930 - 0.060 * k), (0.275 + 0.014 * k, 1.930 - 0.060 * k), (0.280 + 0.014 * k, 1.908 - 0.060 * k), (0.228 + 0.018 * k, 1.908 - 0.060 * k)], True)]
        + P("Accent", 0.009, [(0.630, 1.945), (0.630, 1.868), (0.725, 1.852), (0.692, 1.915)], True)
        + P("Rubber", 0.005, box(-0.600, -1.865, 0.600, -1.790, 0.010))
    ),
    cut_front=[(_buggio_grille, 0.060, True), (_buggio_horse, 0.050, False), (_buggio_cheek, 0.045, True)],
    cut_rear=[(s, 0.030, True) for s in _buggio_slots] + [(box(-0.115, 0.752, 0.115, 0.786, 0.006), 0.030, False), (_buggio_black, 0.030, False)],
    front=(
        P("Paint", 0.062, [(0.075, 0.222), (0.484, 0.222), (0.484, 0.210), (0.075, 0.210)], True) + P("Paint", 0.062, [(0.080, 0.180), (0.488, 0.180), (0.488, 0.168), (0.080, 0.168)], True)
        + mesh(_buggio_horse, 4, 8, "Trim", 0.030, thick=0.004) + mesh(_buggio_cheek, 3, 5, "Trim", 0.020, True, 0.005)
    ),
    rear=(
        P("Trim", 0.003, _buggio_tail_lamp, True) + P("TailLight", 0.009, shrink(_buggio_tail_lamp, 0.010), True)
        + bars("Trim", 0.011, shrink(_buggio_tail_lamp, 0.014), 7, 0.004, both=True)
        + P("TailLight", 0.014, box(0.590, 0.632, 0.690, 0.672, 0.004), True)
        + [q for x in (0.300, 0.620) for q in P("Trim", 0.032, box(x, 0.240, x + 0.012, 0.440), True)] + P("Trim", 0.032, box(-0.740, 0.232, 0.740, 0.250))
        + plate(0.640, w=0.50, h=0.100)
    ),
    seams=[seam("top", [(0.640, 1.18), (0.630, 1.690)]), seam("top", [(0.0, 1.968), (0.190, 1.968)]), seam("rear", [(0.0, 0.580), (0.880, 0.582)])],
    exhaust=[(-0.185, 0.046, 0.365), (0.185, 0.046, 0.365)],
)

# ------------------------------------------------------------------ Dermoro 16
# no side photo: wheelbase 2690, length 4440, 2050 wide, 1120 high; heights read off photos of both ends
_dermoro_grille = sym([(0.0, 0.332), (0.690, 0.332), (0.735, 0.262), (0.0, 0.250)])
_dermoro_end_lamp = [(0.470, 0.395), (0.470, 0.472), (0.945, 0.472), (0.985, 0.455), (0.955, 0.402)]
_dermoro_intake = [(-0.330, 0.735), (-0.920, 0.765), (-0.885, 0.610), (-0.800, 0.495), (-0.330, 0.510)]
_dermoro_recess = sym([(0.0, 0.630), (0.560, 0.630), (0.600, 0.530), (0.0, 0.530)])
CARS["dermoro_16"] = dict(
    paint="#d8141c", wheel="bolted", wheelbase=2.69, width=1.020, cabin=(0.790, 0.500), track=(0.835, 0.860), tyre=(1.20, 1.70), arch=(0.380, 0.400), handles=False, seats=2,
    nose=[(0.125, 2.205), (0.160, 2.270), (0.205, 2.255), (0.245, 2.202), (0.335, 2.205), (0.430, 2.212), (0.485, 2.188), (0.512, 2.110)],
    sweep_f=(0.30, 2.6), nose_w=0.87, round=(0.040, 0.14, 0.045),
    tail=[(0.220, -1.810), (0.310, -1.945), (0.420, -2.030), (0.500, -2.050), (0.525, -1.985), (0.600, -1.965), (0.660, -1.995), (0.760, -1.995), (0.830, -1.970), (0.885, -1.940)],
    sweep_r=(0.12, 3.0), tail_w=0.95, sill=0.16,
    top=[(-1.90, 0.888), (-1.28, 0.900), (-0.70, 0.868), (-0.20, 0.832), (0.20, 0.802), (0.70, 0.768), (1.08, 0.762), (1.30, 0.738), (1.60, 0.665), (1.90, 0.582)],
    plan=[(-2.1, 1.0), (-1.28, 1.0), (-0.65, 0.985), (-0.20, 0.950), (0.60, 0.925), (1.27, 0.950), (2.3, 0.930)],
    waist=[(-2.0, 0.750), (-1.28, 0.780), (-0.50, 0.745), (0.30, 0.690), (0.90, 0.640), (1.27, 0.600), (1.70, 0.545), (2.2, 0.510)], shoulder=0.090, tuck=0.045, flare=0.012,
    roof=[(-1.60, 0.915), (-1.20, 0.972), (-0.80, 1.038), (-0.40, 1.096), (-0.05, 1.120), (0.20, 1.104), (0.50, 0.995), (0.85, 0.856), (1.14, 0.757)],
    rglass=-0.32, fglass=0.20, bow=(0.20, 0.0), doors=(0.90, -0.26), rscreen=(0.82, -0.980), rtop=-0.36, taper=(0.05, 0.08),
    side=[[(0.800, 0.800), (0.030, 0.872), (-0.095, 1.060), (0.180, 1.066), (0.360, 1.020)],
          [(-0.400, 0.900), (-0.335, 1.050), (-0.480, 1.030), (-0.930, 0.935)]],
    shuts=[[(1.010, 0.720), (0.930, 0.580), (0.880, 0.430), (0.875, 0.230)], [(-0.090, 0.830), (-0.250, 0.740), (-0.270, 0.600), (-0.190, 0.240)], [(0.875, 0.230), (-0.190, 0.240)]],
    # the big intake behind the door, with curved blades standing in it
    cut_side=[(_dermoro_intake, (0.020, 0.110), "Rubber")],
    side_parts=[p for k in range(4) for p in P("Paint", 0.004, [(-0.440 - 0.112 * k, 0.742 + 0.006 * k), (-0.470 - 0.112 * k, 0.744 + 0.006 * k), (-0.466 - 0.104 * k, 0.630), (-0.425 - 0.092 * k, 0.505),
                                                                (-0.400 - 0.092 * k, 0.505), (-0.438 - 0.104 * k, 0.630)])]
    + [p for k in range(5) for p in P("Rubber", 0.004, [(-0.155 + 0.011 * k, 0.935 + 0.020 * k), (-0.315 + 0.011 * k, 0.935 + 0.020 * k), (-0.313 + 0.011 * k, 0.945 + 0.020 * k), (-0.153 + 0.011 * k, 0.945 + 0.020 * k)])],
    lines=[("Trim", 0.013, 0.003, [(-1.70, 0.514), (-1.97, 0.514)])],
    bands=shut(0.492, ("front",)) + [("front", 0.122, 0.142, "Trim", 0.008)],
    # the wing grows out of the two flanks
    wing_rear=dict(path=[(0.0, -1.720, 1.000), (0.640, -1.710, 0.998), (0.790, -1.590, 0.950), (0.860, -1.440, 0.885)], chord=0.300, thick=0.050, mat="Paint"),
    top_parts=(
        [q for k in range(5) for q in P("Rubber", 0.004, [(0.480 + 0.040 * k, 1.420), (0.498 + 0.040 * k, 1.420), (0.522 + 0.040 * k, 1.265), (0.504 + 0.040 * k, 1.265)], True)]
        + [q for k in range(5) for q in P("Rubber", 0.005, box(-0.320, -1.170 - 0.060 * k, 0.320, -1.145 - 0.060 * k))]
    ),
    cut_front=[(_dermoro_grille, 0.060, False)],
    cut_rear=[(_dermoro_recess, 0.070, False), (sym([(0.0, 0.330), (0.330, 0.330), (0.390, 0.245), (0.0, 0.245)]), 0.060, False)],
    front=(
        bars("Trim", 0.050, sym([(0.0, 0.326), (0.450, 0.326), (0.450, 0.258), (0.0, 0.258)]), 4, 0.008)
        + [q for x in (0.465, 0.585) for q in P("Chrome", 0.045, box(x, 0.264, x + 0.108, 0.322, 0.008), True) + P("HeadLight", 0.050, box(x + 0.008, 0.271, x + 0.100, 0.315, 0.006), True)]
    ),
    front_wrap=(
        P("Trim", 0.003, _dermoro_end_lamp, True) + P("Chrome", 0.007, [(0.482, 0.403), (0.482, 0.464), (0.700, 0.464), (0.700, 0.403)], True)
        + P("HeadLight", 0.011, box(0.490, 0.409, 0.610, 0.458, 0.006), True) + P("HeadLight", 0.011, box(0.618, 0.409, 0.692, 0.458, 0.006), True)
        + P("Accent", 0.008, [(0.712, 0.404), (0.712, 0.464), (0.935, 0.464), (0.965, 0.452), (0.942, 0.409)], True)
        + [q for k in range(4) for q in P("Trim", 0.010, box(0.712, 0.412 + 0.012 * k, 0.950, 0.419 + 0.012 * k), True)]
    ),
    rear=(
        P("Rubber", 0.006, sym([(0.0, 0.868), (0.560, 0.868), (0.600, 0.838), (0.0, 0.838)])) + plate(0.745, w=0.50, h=0.110)
    ),
    # long smoked lamps, turning the corner
    rear_wrap=(
        P("Trim", 0.003, [(0.500, 0.665), (0.500, 0.818), (1.090, 0.830), (1.120, 0.700), (1.060, 0.668)], True)
        + P("TailLight", 0.009, [(0.512, 0.676), (0.512, 0.806), (0.740, 0.811), (0.740, 0.676)], True)
        + P("Accent", 0.009, [(0.752, 0.676), (0.752, 0.811), (1.080, 0.819), (1.106, 0.704), (1.055, 0.678)], True)
        + [q for k in range(8) for q in P("Trim", 0.013, box(0.512, 0.686 + 0.016 * k, 1.085, 0.695 + 0.016 * k), True)]
    ),
    seams=[seam("top", [(0.470, 1.36), (0.415, 2.120)]), seam("top", [(0.700, 1.360), (0.665, 2.020)]), seam("top", [(0.445, 1.690), (0.683, 1.680)]), seam("top", [(0.425, 1.985), (0.668, 1.965)])],
    exhaust=[(s * x, 0.040, 0.580) for s in (-1, 1) for x in (0.395, 0.487)],
)

# ------------------------------------------------------------------ Pago Vento
# measured on a side photo: wheelbase 2730, length 4395, 2055 wide, 1151 high
_vento_mouth = [(0.040, 0.290), (0.530, 0.290), (0.465, 0.168), (0.040, 0.168)]
_vento_panel = sym([(0.0, 0.785), (0.610, 0.785), (0.610, 0.470), (0.0, 0.470)])
_vento_under = sym([(0.0, 0.425), (0.640, 0.425), (0.760, 0.220), (0.0, 0.220)])
CARS["pago_vento"] = dict(
    paint="#b9bdc4", wheel="pairs", wheelbase=2.73, width=1.005, cabin=(0.745, 0.450), track=(0.825, 0.845), tyre=(1.20, 1.75), arch=(0.378, 0.412), handles=False, seats=2,
    nose=[(0.128, 2.115), (0.150, 2.165), (0.180, 2.125), (0.285, 2.135), (0.325, 2.128), (0.390, 2.070), (0.450, 1.985), (0.497, 1.900)],
    sweep_f=(0.36, 2.4), nose_w=0.88, round=(0.10, 0.13, 0.060),
    tail=[(0.210, -1.930), (0.300, -2.030), (0.420, -2.055), (0.560, -2.045), (0.700, -2.015), (0.800, -1.980), (0.862, -1.930)],
    sweep_r=(0.14, 2.8), tail_w=0.94, sill=0.15,
    top=[(-1.85, 0.840), (-1.28, 0.865), (-0.80, 0.838), (-0.30, 0.802), (0.30, 0.765), (0.80, 0.745), (1.05, 0.735), (1.27, 0.708), (1.55, 0.635), (1.80, 0.546)],
    wing=[(-2.10, 0.012), (-1.70, 0.040), (-1.25, 0.072), (-0.80, 0.035), (-0.40, 0.0), (3.0, 0.0)],
    crest=[(0.70, 0.0), (1.00, 0.030), (1.27, 0.062), (1.55, 0.058), (1.85, 0.015), (2.10, 0.0), (3.0, 0.0)],
    plan=[(-2.1, 1.0), (-1.28, 1.0), (-0.65, 0.970), (-0.20, 0.930), (0.50, 0.915), (1.27, 0.985), (2.3, 0.960)],
    waist=[(-2.0, 0.700), (-1.28, 0.740), (-0.50, 0.680), (0.30, 0.640), (0.90, 0.620), (1.27, 0.600), (1.70, 0.480), (2.2, 0.330)], shoulder=0.130, edge=0.060, tuck=0.030, flare=0.020,
    roof=[(-1.50, 0.860), (-1.00, 0.938), (-0.60, 1.005), (-0.38, 1.058), (-0.12, 1.122), (0.15, 1.150), (0.38, 1.130), (0.60, 1.048), (0.85, 0.908), (1.14, 0.742)],
    rglass=-0.10, fglass=0.36, bow=(0.24, 0.0), doors=(0.80, -0.14), rscreen=(0.84, -0.560), rtop=-0.14, taper=(0.06, 0.20),
    side=[[(0.650, 0.800), (-0.075, 0.872), (-0.030, 1.050), (0.060, 1.085), (0.300, 1.082), (0.440, 1.010)],
          [(-0.135, 0.880), (-0.095, 1.035), (-0.220, 0.990), (-0.370, 0.910)]],
    shuts=[[(0.820, 0.690), (0.930, 0.560), (0.870, 0.400), (0.860, 0.340)], [(-0.120, 0.840), (-0.185, 0.740), (-0.240, 0.700), (-0.110, 0.385)]],
    cut_side=[([(0.740, 0.205), (0.640, 0.325), (0.540, 0.345), (-0.270, 0.395), (-0.350, 0.375), (-0.530, 0.205)], (0.0, 0.070), "Paint")],
    lines=[("Trim", 0.016, 0.003, [(0.90, 0.335), (-0.15, 0.405), (-0.88, 0.480)]), ("Trim", 0.050, 0.014, [(0.90, 0.168), (-0.88, 0.175)]),
           ("Trim", 0.014, 0.003, [(-1.70, 0.600), (-2.00, 0.625)])],
    side_parts=P("Chrome", 0.005, oval(0.690, 0.560, 0.055, 0.016)) + P("Accent", 0.008, oval(0.715, 0.560, 0.024, 0.012))
    + P("Rubber", 0.004, oval(-0.225, 0.690, 0.018, 0.042)) + P("Chrome", 0.005, oval(-0.110, 0.690, 0.011)),
    bands=shut(0.322, ("front",)) + [("front", 0.126, 0.152, "Trim", 0.012)],
    # two wings, one over each half of the tail
    wing_rear=dict(path=[(0.110, -1.840, 0.985), (0.850, -1.850, 0.975)], chord=0.190, thick=0.040, mat="Paint", legs=[(0.140, -1.900, 0.975), (0.790, -1.900, 0.965)]),
    mirror_at=((0.620, 0.640, 0.930), (0.800, 0.580, 1.075)),
    top_parts=(
        P("Rubber", 0.004, [(-0.060, 1.440), (0.060, 1.440), (0.012, 1.580), (-0.012, 1.580)])
        + P("Trim", 0.005, [(-0.300, -0.060), (-0.320, 0.330), (0.320, 0.330), (0.300, -0.060)])
        + P("Trim", 0.016, sym([(0.0, -1.020), (0.190, -1.020), (0.235, -1.190), (0.0, -1.190)][::-1])) + P("Rubber", 0.019, sym([(0.0, -1.050), (0.165, -1.050), (0.200, -1.180), (0.0, -1.180)][::-1]))
    ),
    cut_front=[(_vento_mouth, 0.070, True)],
    cut_rear=[(_vento_panel, 0.025, False), (_vento_under, 0.070, False)],
    front=(
        # four round lamps in dark drops
        [q for x, z in ((0.560, 0.500), (0.735, 0.505)) for q in P("Rubber", 0.006, oval(x + 0.012, z + 0.025, 0.056, 0.088, -10.0), True)
         + rings(x, z, ((0.047, "Chrome"), (0.041, "Rubber"), (0.033, "HeadLight"), (0.014, "Chrome")), 0.014, True)]
        + P("Chrome", 0.006, oval(0.640, 0.232, 0.026), True) + P("HeadLight", 0.010, oval(0.640, 0.232, 0.019), True)
        + P("HeadLight", 0.006, box(0.560, 0.372, 0.650, 0.398, 0.010), True) + P("Accent", 0.006, box(0.662, 0.370, 0.752, 0.396, 0.010), True)
    ),
    rear=(
        # mesh over the engine, and the four pipes in one ring
        [q for x0, x1 in ((0.125, 0.590),) for q in P("Chrome", 0.029, box(x0, 0.495, x1, 0.760, 0.030), True) + P("Rubber", 0.031, box(x0 + 0.006, 0.501, x1 - 0.006, 0.754, 0.026), True)
         + bars("Trim", 0.034, box(x0 + 0.010, 0.505, x1 - 0.010, 0.750), 9, 0.006, both=True) + bars("Trim", 0.036, box(x0 + 0.010, 0.505, x1 - 0.010, 0.750), 15, 0.006, True, True)]
        + rings(0.0, 0.628, ((0.128, "Chrome"), (0.104, "Rubber")), 0.040, False)
        + P("Trim", 0.003, box(0.645, 0.462, 0.905, 0.795, 0.035), True) + P("Paint", 0.008, box(0.653, 0.470, 0.897, 0.787, 0.032), True)
        + rings(0.775, 0.700, ((0.064, "Trim"), (0.058, "TailLight"), (0.020, "Trim")), 0.012, True)
        + rings(0.775, 0.555, ((0.064, "Trim"), (0.058, "Chrome"), (0.030, "Accent")), 0.012, True)
        + plate(0.395, depth=0.085, w=0.46, h=0.100)
        + [q for x in (0.140, 0.330) for q in P("Trim", 0.060, box(x, 0.225, x + 0.014, 0.340), True)]
    ),
    seams=[seam("top", [(0.0, 1.560), (0.0, 2.090)], False)],
    exhaust=[(x, 0.034, 0.628 + z) for x in (-0.042, 0.042) for z in (-0.042, 0.042)],
)

# ------------------------------------------------------------------ Zago Rexo
# measured on a side photo: wheelbase 2650, length 4380, 2020 wide, 1095 high
_rexo_mouth = sym([(0.0, 0.272), (0.700, 0.278), (0.770, 0.245), (0.740, 0.150), (0.650, 0.112), (0.0, 0.102)])
_rexo_lamp = soft([(0.635, 0.400), (0.605, 0.490), (0.640, 0.590), (0.740, 0.645), (0.860, 0.660), (0.890, 0.630), (0.860, 0.540), (0.790, 0.410), (0.720, 0.380)], 2)
_rexo_tail = sym([(0.0, 0.790), (0.600, 0.790), (0.640, 0.770), (0.570, 0.650), (0.530, 0.632), (0.0, 0.628)])
_rexo_louvre = oval(0.300, -0.860, 0.130, 0.215, 12.0)
CARS["zago_rexo"] = dict(
    paint="#68a9b9", wheel="broad", wheelbase=2.65, width=1.000, cabin=(0.740, 0.530), track=(0.830, 0.845), tyre=(1.20, 1.65), arch=(0.370, 0.392), handles=False, seats=2, chin=True,
    nose=[(0.075, 2.170), (0.095, 2.205), (0.270, 2.210), (0.310, 2.195), (0.400, 2.130), (0.480, 2.050), (0.545, 1.965)],
    sweep_f=(0.48, 2.3), nose_w=0.82, round=(0.10, 0.14, 0.060), skirt=0.465,
    tail=[(0.230, -1.780), (0.330, -1.945), (0.430, -2.020), (0.520, -2.040), (0.560, -2.030), (0.700, -1.965), (0.800, -1.880), (0.850, -1.800)],
    sweep_r=(0.22, 2.5), tail_w=0.92, sill=0.14,
    top=[(-1.75, 0.842), (-1.28, 0.868), (-0.70, 0.848), (-0.30, 0.822), (0.20, 0.785), (0.60, 0.758), (1.00, 0.745), (1.27, 0.728), (1.55, 0.672), (1.85, 0.580)],
    wing=[(-2.0, 0.0), (-1.28, 0.022), (-0.60, 0.0), (3.0, 0.0)],
    crest=[(0.70, 0.0), (1.10, 0.034), (1.40, 0.054), (1.75, 0.035), (2.05, 0.0), (3.0, 0.0)],
    plan=[(-2.1, 1.0), (-1.28, 1.0), (-0.75, 0.985), (-0.35, 0.925), (0.60, 0.915), (1.27, 0.975), (2.3, 0.950)],
    waist=[(-2.0, 0.680), (-1.28, 0.740), (-0.50, 0.680), (0.30, 0.620), (0.90, 0.600), (1.27, 0.600), (1.70, 0.480), (2.2, 0.330)], shoulder=0.140, edge=0.070, tuck=0.030, flare=0.018,
    roof=[(-1.55, 0.860), (-1.10, 0.938), (-0.75, 1.008), (-0.40, 1.062), (-0.05, 1.082), (0.25, 1.076), (0.46, 1.030), (0.80, 0.890), (1.14, 0.750)],
    rglass=-0.60, fglass=0.44, bow=(0.24, 0.0), doors=(0.86, -0.28), rscreen=(0.90, -0.600), taper=(0.04, 0.14), visor=True, bubbles=0.022,
    side=[[(0.700, 0.800), (0.050, 0.828), (-0.270, 0.862), (-0.325, 1.018), (0.300, 1.030), (0.440, 0.990)],
          [(-0.330, 0.868), (-0.380, 1.016), (-0.640, 0.990), (-0.690, 0.940), (-0.600, 0.890), (-0.480, 0.868)]],
    shuts=[[(-0.255, 0.830), (-0.130, 0.560), (-0.090, 0.520), (0.870, 0.440)], [(-0.035, 0.518), (-0.045, 0.330)], [(-0.045, 0.330), (-0.450, 0.345), (-0.870, 0.275)], [(1.080, 0.770), (1.110, 0.690)]],
    cut_side=[([(0.050, 0.268), (-0.450, 0.318), (-0.640, 0.280), (-0.450, 0.205), (-0.150, 0.176), (0.050, 0.172)], (0.0, 0.085), "Rubber")],
    lines=[("Trim", 0.230, 0.004, [(0.900, 0.190), (-0.900, 0.190)])],
    side_parts=P("Accent", 0.006, oval(0.930, 0.660, 0.016)),
    mirror_at=((0.880, 0.620, 0.700), (0.985, 0.540, 0.860)),
    top_parts=(
        # three little fins before the windscreen; the snorkel on the roof between two louvred ovals
        [q for x in (-0.260, 0.0, 0.260) for q in P("Chrome", 0.026, [(x - 0.006, 1.500), (x + 0.006, 1.500), (x + 0.017, 1.395), (x - 0.017, 1.395)])]
        + P("Rubber", 0.046, box(-0.115, -0.440, 0.115, -0.395))
        + [q for k in range(5) for q in P("Paint", 0.062 - 0.011 * k, box(-0.135 + 0.014 * k, -0.475 - 0.060 * k, 0.135 - 0.014 * k, -0.412 - 0.060 * k, 0.010))]
        + P("Rubber", 0.005, _rexo_louvre, True) + bars("Trim", 0.018, _rexo_louvre, 8, 0.024, both=True)
    ),
    cut_front=[(_rexo_mouth, 0.110, False)],
    cut_rear=[(_rexo_tail, 0.035, False)],
    front=(
        mesh(sym([(0.0, 0.258), (0.480, 0.258), (0.530, 0.122), (0.0, 0.122)]), 26, 5, "Trim", 0.030, thick=0.006)
        + P("Chrome", 0.105, [(0.500, 0.262), (0.525, 0.262), (0.590, 0.125), (0.560, 0.125)], True)
        + [q for x in (0.625, 0.715) for q in rings(x, 0.212, ((0.044, "Trim"), (0.036, "Rubber")), 0.060, True)]
        # two lamps and a streak of amber under one clear cover
        + P("Trim", 0.004, _rexo_lamp, True) + P("Rim", 0.009, shrink(_rexo_lamp, 0.012), True)
        + rings(0.705, 0.495, ((0.068, "Chrome"), (0.060, "Rubber"), (0.050, "HeadLight"), (0.020, "Chrome")), 0.014, True) + rings(0.805, 0.575, ((0.036, "Chrome"), (0.030, "Rubber"), (0.023, "HeadLight")), 0.014, True)
        + P("Accent", 0.014, [(0.690, 0.592), (0.760, 0.625), (0.850, 0.640), (0.840, 0.622), (0.765, 0.606), (0.700, 0.578)], True)
    ),
    rear=(
        # one red lamp across the top of the slats
        P("TailLight", 0.030, sym([(0.0, 0.784), (0.590, 0.784), (0.618, 0.768), (0.480, 0.748), (0.0, 0.742)]))
        + bars("Trim", 0.030, between(_rexo_tail, 0.632, 0.738), 5, 0.013)
        + P("Chrome", 0.006, box(0.430, 0.372, 0.600, 0.448, 0.008), True) + plate(0.545, w=0.48, h=0.100)
    ),
    exhaust=[(s * x, 0.028, 0.410) for s in (-1, 1) for x in (0.475, 0.555)],
)
