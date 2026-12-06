"""Scheme B: ADU on the ground floor, print studio above.

30' north-south x 25' east-west, ridge running north-south so the gables
face north and south. The north gable is glazed for studio north light; the
south gable has loading doors and a hoist beam for getting the press upstairs.
A shed dormer on the east roof starts at the ridge and lifts the east side of
the studio, with its face wall set 4' back from the east wall on the main roof.
The studio is reached from the north: its own door opens onto a stair that rises
south along the east wall. A 19' x 12' storage shed with 7' walls runs along the
north wall from the west corner, under a 7:12 gable roof like the studio's,
stopping short of the studio door.

Units: feet. x = east, y = north, z = up. Origin = SW corner of the
building, top of ground-floor slab.
"""
import math

import walls
from common import LAYERS, room_area, rooms_html, viewer_settings  # noqa: F401
from furniture import etching_press, steinway_s
from geometry import Opening as O, box, prism, wall

# ---------------------------------------------------------------------------
# Key parameters
# ---------------------------------------------------------------------------
LENGTH = 25.0            # east-west, exterior face to exterior face
DEPTH = 30.0             # north-south (the ridge runs this way)
EXT_WALL = walls.THICKNESS
INT_WALL = 0.375

ADU_WALL = 8.0           # ADU walls: slab to underside of the studio floor
STUDIO_WALL = 6.0        # studio walls: floor to plate, vaulted above
FLOOR_THICK = 16 / 12    # deeper floor framing to carry the press
FLOOR2 = ADU_WALL + FLOOR_THICK
PLATE = FLOOR2 + STUDIO_WALL
PITCH = 7 / 12
EAVE = 1.5               # east & west overhangs
RAKE = 1.0               # north & south overhangs
ROOF_THICK = 0.8
RIDGE = PLATE + PITCH * LENGTH / 2

# Shed dormer on the east roof. The main rafter pairs run unbroken through it;
# the dormer is built on top of them: cheek walls centred on the rafters at 7'
# and 23', a face wall standing on the rafters, and concealed 2x8 dormer
# rafters at 16" o.c. that bear on the rafter pairs at the ridge and on the
# face wall, falling east at 2:12.
DORMER_W = 16.0 + walls.THICKNESS        # north-south, outside of cheek to outside of cheek
DORMER_Y0 = 7.0 - walls.THICKNESS / 2    # south face
DORMER_Y1 = DORMER_Y0 + DORMER_W
DORMER_SETBACK = 2.0                     # face wall: outside plane this far in from the east wall
DORMER_FACE = LENGTH - DORMER_SETBACK    # x of the face wall's outside plane
DORMER_FACE_IN = DORMER_FACE - walls.THICKNESS   # and of its inside face
DORMER_EAVE = 1.0                        # dormer roof overhang past the face wall
DORMER_RAFTER = (1.5 / 12, 7.25 / 12)    # concealed 2x8 dormer rafters (width, depth)
DORMER_RAFTER_OC = 16 / 12               # 16" o.c.
DORMER_PITCH = 2 / 12                    # standing-seam metal
DORMER_OVERHANG = 0.5                    # past each cheek
# The dormer rafters taper to a point at the ridge, so the dormer roof is flush
# with the main ridge: their tops run at 2:12 from the ridge, and their
# undersides (the dormer ceiling) fall a little faster, from the same point down
# to the full 2x8 depth at the inside of the face wall.
DORMER_CEIL_SLOPE = DORMER_PITCH + DORMER_RAFTER[1] / (DORMER_FACE_IN - LENGTH / 2)
DORMER_TOP = RIDGE - DORMER_CEIL_SLOPE * (DORMER_FACE - LENGTH / 2)   # rafter underside at the face

STAIR_X0 = LENGTH - EXT_WALL - 3.625   # studio stair runs up the east wall
RISERS = 16
RISE = FLOOR2 / RISERS                 # 7"
TREAD = 10 / 12
STAIR_Y0 = 26.0                        # first riser; the stair climbs south from the north door
STAIR_Y1 = STAIR_Y0 - (RISERS - 1) * TREAD   # top riser, at the studio landing
HALL_WALL = STAIR_Y1 - INT_WALL         # stair hall / mech room wall (south face)

# Storage shed against the north wall, west of the studio door
SHED_X = (0.0, 19.0)                    # from the west wall, stopping short of the studio door
SHED_W = SHED_X[1] - SHED_X[0]
SHED_DEPTH = 12.0                       # north-south
SHED_CLEAR = 7.0                        # wall height (clear inside); more toward the ridge
SHED_WALL = 0.5                         # 2x6 framing and siding, unheated
SHED_PITCH = PITCH                      # 7:12, matching the studio roof; ridge runs north-south
SHED_ROOF_THICK = 0.6
SHED_OVERHANG = 1.0
PLAN_EXTRA_NORTH = SHED_DEPTH + 5.0     # plans reach far enough north to show it and its door swings

_W, _N, _E = EXT_WALL, DEPTH - EXT_WALL, LENGTH - EXT_WALL
_SP = STAIR_X0 - INT_WALL               # ADU side of the stair partition
_X = 19.5                               # bedroom / bath wall (south face)
_WET = (14.5, 21.5)                     # studio wet room: SW corner of its walls (over the bath)

ROOMS = [
    ("ground", "Living / Kitchen", (_W, _W, _SP, _X), []),
    ("ground", "Bedroom", (_W, _X + INT_WALL, 12.0, _N), []),
    ("ground", "Bath", (12.375, _X + INT_WALL, _SP, _N), []),
    ("ground", "Studio stair", (STAIR_X0, STAIR_Y1, _E, _N), []),
    ("ground", "Mech / storage", (STAIR_X0, _W, _E, HALL_WALL), []),
    ("ground", "Storage shed", (SHED_X[0] + SHED_WALL, DEPTH, SHED_X[1] - SHED_WALL,
                                DEPTH + SHED_DEPTH - SHED_WALL), []),
    ("upper", "Print Studio", (_W, _W, _SP, _N), [(_WET[0], _WET[1], _SP, _N)]),
    ("upper", "Wet room", (_WET[0] + INT_WALL, _WET[1] + INT_WALL, _SP, _N), []),
    ("upper", "Landing", (STAIR_X0, _W, _E, STAIR_Y1), []),
]
LABEL_AT = {
    "Living / Kitchen": (8.5, 12.0),
    "Bath": (16.6, 24.6),
    "Studio stair": (22.4, 21.5),
    "Mech / storage": (22.4, 7.0),
    "Print Studio": (9.0, 14.4),
    "Wet room": (17.4, 25.8),
}
LABEL_VERTICAL = {"Studio stair", "Mech / storage", "Landing"}

ZONES = [
    ("Press clearance", (1.5, 16.2, 13.5, 23.2)),
    ("Dirty zone", (2.0, 24.0, 14.25, _N)),
    ("Clean zone", (_W + 0.1, 1.0, 14.0, 13.5)),
]

LEVELS = {
    "ground": {"title": "Ground floor: ADU", "floor": 0.0, "cut": 4.0},
    "upper": {"title": "Upper floor: Print Studio", "floor": FLOOR2, "cut": FLOOR2 + 4.0},
}


def build():
    E = []
    L, D = LENGTH, DEPTH
    u = FLOOR2

    # --- site & slab ---------------------------------------------------------
    E.append(box("Ground", "Site", -24, -22, -0.55, L + 24, D + SHED_DEPTH + 18, -0.5))
    shed_mid = (SHED_X[0] + SHED_X[1]) / 2
    E.append(box("Apron at shed doors", "Slab", shed_mid - 5, D + SHED_DEPTH, -0.5,
                 shed_mid + 5, D + SHED_DEPTH + 5, -0.05))
    E.append(box("Path to studio door", "Slab", 20.5, D, -0.5, 24.5, D + SHED_DEPTH + 8, -0.05))
    E.append(box("Path to ADU entry", "Slab", -10, 9.0, -0.5, 0, 14.0, -0.05))
    E.append(box("Ground floor slab", "Slab", 0, 0, -0.5, L, D, 0, level="ground"))

    # --- exterior walls -----------------------------------------------------------
    south = [
        O(2, 8, 2, 7.5, name="Living south window 1"),
        O(10, 17, 2, 7.5, name="Living south window 2"),
        O(21, 24, 0, 7, "door", "+b", name="Mech room door"),
        O(3, 7, u + 2.5, u + 5.25, name="Studio south window"),
        O(9.5, 15.5, u, PLATE, "door", "+d", name="Studio loading doors (pair, 6')"),
        O(21.5, 23.5, u + 2.5, u + 5.25, name="Stair window"),
    ]
    north = [
        O(21, 24, 0, 7, "door", "-b", name="Studio entry door"),
        O(2.5, 7, u + 3.0, u + 5.25, name="Studio north window 1"),       # sills raised to clear the shed roof
        O(11.0, 14.25, u + 3.5, u + 5.25, name="Studio north window 2"),
        O(16, 19.5, u + 3.5, u + 5.25, name="Wet room window"),
        O(21.25, 23.75, u + 2.5, u + 5.25, name="Stair hall upper window"),
    ]
    west = [
        O(3, 9, 2, 7.5, name="Living west window"),
        O(10, 13, 0, 7, "door", "+a", name="ADU entry door"),
        O(15, 18.5, 3, 7, name="Dining west window"),
        O(22, 26, 2.5, 7, name="Bedroom west window"),
        O(3, 7, u + 3.75, u + 5.25, name="Studio west window 1"),
        O(9, 13, u + 3.75, u + 5.25, name="Studio west window 2"),
    ]
    east = [
        O(9, 12, 4, 7, name="Mech room window"),
        O(26.25, 28.5, 3, 7, name="Stair hall window"),
        O(9, 13, u + 2.5, u + 5.25, name="Landing window"),
    ]
    sides = [
        walls.Side("South wall", "x", 0, +1, L, south),
        walls.Side("North wall", "x", D, -1, L, north),
        walls.Side("West wall", "y", 0, +1, D, west),
        walls.Side("East wall", "y", L, -1, D, east),
    ]
    storeys = [(0, FLOOR2 - FLOOR_THICK), (FLOOR2, PLATE)]
    north_light = (8.5, 16.5, PLATE + 0.25, PLATE + 4.0)   # glass high in the north gable
    # the 6' studio wall is lower than the loading doors, so they run up into the gable
    loading_top = (9.5, 15.5, PLATE, u + 7, "door")
    E += walls.build_walls(sides, 0, PLATE, storeys, gables=[
        walls.Gable("South gable", "x", 0, +1, L, PLATE, RIDGE, windows=[loading_top]),
        walls.Gable("North gable", "x", D, -1, L, PLATE, RIDGE, windows=[north_light]),
    ])
    E += dormer()
    E += finishes(sides)
    E += exposed_framing()

    # --- upper floor (stair opening cut out) ---------------------------------------
    z0, z1 = FLOOR2 - FLOOR_THICK, FLOOR2
    E.append(box("Studio floor (16\" deep, sized for the press)", "Floors",
                 _W, _W, z0, STAIR_X0, _N, z1, level="upper"))
    E.append(box("Studio floor at landing", "Floors", STAIR_X0, _W, z0, _E, STAIR_Y1, z1,
                 level="upper"))
    E += shed()

    # --- roof: ridge north-south ------------------------------------------------------
    t = ROOF_THICK
    z_eave = PLATE - PITCH * EAVE
    # the east roof stops at the dormer cheeks
    for nm, x_eave, y0, y1 in (("West roof", -EAVE, -RAKE, D + RAKE),
                               ("East roof, south of dormer", L + EAVE, -RAKE, DORMER_Y0),
                               ("East roof, north of dormer", L + EAVE, DORMER_Y1, D + RAKE)):
        poly = [(x_eave, y0, z_eave), (L / 2, y0, RIDGE),
                (L / 2, y0, RIDGE + t), (x_eave, y0, z_eave + t)]
        E.append(prism(nm, "Roof", poly, (0, y1 - y0, 0)))
    # below the dormer, the main roof runs from the eave up to the face wall
    xf = DORMER_FACE
    zf = RIDGE - PITCH * (xf - L / 2)
    poly = [(L + EAVE, DORMER_Y0, z_eave), (xf, DORMER_Y0, zf), (xf, DORMER_Y0, zf + t),
            (L + EAVE, DORMER_Y0, z_eave + t)]
    E.append(prism("East roof, below dormer", "Roof", poly, (0, DORMER_W, 0)))

    # --- ground floor partitions (ADU) -------------------------------------------------
    g, iw, top = "ground", INT_WALL, FLOOR2 - FLOOR_THICK
    E += wall("Stair partition (1-hr, ADU / studio)", "Walls-Interior", "y", _W, _N,
              _SP, STAIR_X0, 0, top, level=g)
    E += wall("Stair hall end wall", "Walls-Interior", "x", STAIR_X0, _E, HALL_WALL, STAIR_Y1,
              0, top, level=g)
    E += wall("Bedroom / bath south wall", "Walls-Interior", "x", _W, _SP, _X, _X + iw, 0, top,
              [O(9.0, 11.67, 0, 7, "door", "+a", name="Bedroom door"),
               O(14.0, 16.5, 0, 7, "door", "+a", name="Bath door")], g)
    E += wall("Bedroom / bath wall", "Walls-Interior", "y", _X + iw, _N, 12.0, 12.0 + iw, 0, top,
              level=g)

    # --- upper floor partitions (studio) -----------------------------------------------
    up = "upper"
    E += wall("Stair guard wall (42\")", "Walls-Interior", "y", STAIR_Y1, _WET[1], _SP, STAIR_X0,
              u, u + 3.5, level=up)
    wx, wy = _WET
    hc = u + WET_CEIL                             # wet room ceiling; the collar ties rest on it
    E += wall("Wet room south wall", "Walls-Interior", "x", wx, _SP, wy, wy + iw, u, hc, level=up)
    E += wall("Wet room west wall", "Walls-Interior", "y", wy + iw, _N, wx, wx + iw, u, hc,
              [O(22.25, 25.25, u, u + 7, "door", "+a", name="Wet room door (3')")], up)
    E += wall("Wet room east wall (over the stair)", "Walls-Interior", "y", wy, _N, _SP, STAIR_X0,
              u, hc, level=up)
    E.append(box("Wet room ceiling (keeps fumes in)", "Finish-Studio-Ceiling",
                 wx + iw, wy + iw, hc - 0.1, _SP, _N, hc))

    # --- stair (studio only, from its own door on the north, climbing south) ------------
    sx0, sx1 = STAIR_X0, _E
    for i in range(RISERS - 1):
        y = STAIR_Y0 - (i + 1) * TREAD
        E.append(box(f"Tread {i + 1}", "Stair", sx0, y - 0.08, (i + 1) * RISE - 0.15,
                     sx1, y + TREAD, (i + 1) * RISE, level=g if i < 6 else None))
    E.append(prism("Stair stringer", "Stair",
                   [(sx1 - 0.15, STAIR_Y0, 0), (sx1 - 0.15, STAIR_Y1, FLOOR2 - RISE),
                    (sx1 - 0.15, STAIR_Y1, FLOOR2), (sx1 - 0.15, STAIR_Y0, RISE)],
                   (0.15, 0, 0)))
    rail = 2.83                                   # 34" above the tread nosings
    E.append(prism("Handrail", "Stair",
                   [(sx0 + 0.05, STAIR_Y0, RISE + rail), (sx0 + 0.05, STAIR_Y1, FLOOR2 - RISE + rail),
                    (sx0 + 0.05, STAIR_Y1, FLOOR2 - RISE + rail + 0.15),
                    (sx0 + 0.05, STAIR_Y0, RISE + rail + 0.15)], (0.15, 0, 0)))

    # --- ADU furniture -------------------------------------------------------------------
    f = "ADU-Furniture"
    E.append(box("Sofa", f, 1.0, 2.5, 0, 4.0, 9.5, 2.75, level=g))
    E.append(box("Coffee table", f, 5.0, 4.5, 0, 7.0, 7.5, 1.5, level=g))
    # piano: pianist faces the south window, lid opens west toward the sofa
    E += steinway_s(kx=16.5, yn=10.0, z=0, facing="south")
    E.append(box("Kitchen counter", f, _SP - 2.15, 11.5, 0, _SP, 17.0, 3, level=g))
    E.append(box("Refrigerator", f, _SP - 2.5, 17.0, 0, _SP, _X - 0.1, 6.5, level=g))
    E.append(box("Island / peninsula", f, 13.5, 14.0, 0, 16.5, 17.0, 3, level=g))
    E.append(box("Dining table", f, 4.5, 14.5, 0, 9.5, 17.5, 2.5, level=g))
    E.append(box("Closet", f, 1.0, _X + iw, 0, 7.0, _X + iw + 2.0, 8, level=g))
    E.append(box("Queen bed", f, 5.3, 22.75, 0, 11.95, 27.75, 2, level=g))
    E.append(box("Bathtub / shower", f, 12.4, _N - 2.5, 0, 17.4, _N - 0.05, 1.75, level=g))
    E.append(box("Toilet", f, 18.6, 23.5, 0, 20.15, 25.8, 1.4, level=g))
    E.append(box("Vanity", f, 18.4, 20.0, 0, 20.2, 23.0, 2.8, level=g))
    E.append(box("Stacked washer/dryer", f, 12.4, 23.5, 0, 14.9, 26.0, 6, level=g))
    E.append(box("Heat pump water heater", f, 22.25, 10.0, 0, 23.75, 11.5, 5.5, level=g))

    # --- studio equipment ----------------------------------------------------------------
    s = "Studio-Equipment"
    E += etching_press(px=7.5, py=19.7, z=u)   # sits over the bedroom / bath wall line
    E += person(12.0, 19.7, u)                 # 5'-9" figure at the end of the press bed, for scale
    E.append(box("Inking table (glass slab top)", s, 4.0, _N - 2.75, u, 10.0, _N - 0.1, u + 3,
                 level=up))
    E.append(box("Glass inking slab", "Glazing", 4.5, _N - 2.5, u + 3, 9.5, _N - 0.35, u + 3.08,
                 level=up))
    E.append(box("Paper prep / blotter table", s, 15.0, 14.5, u, 18.0, 20.5, u + 3, level=up))
    E.append(box("Paper soaking tray", s, 15.0, 11.5, u, 18.0, 14.0, u + 2.6, level=up))
    E.append(box("Flat files 1", s, _W + 0.1, 3.0, u, _W + 3.75, 7.5, u + 3.5, level=up))
    E.append(box("Flat files 2", s, _W + 0.1, 7.5, u, _W + 3.75, 12.0, u + 3.5, level=up))
    E.append(box("Clean work table", s, 6.5, 8.0, u, 12.5, 12.0, u + 3, level=up))
    E.append(box("Drying rack", s, _SP - 1.85, 3.0, u, _SP - 0.1, 8.0, u + 5, level=up))
    E.append(box("Deep sink (5' stainless)", s, 15.1, _N - 2.1, u, 20.1, _N - 0.1, u + 3,
                 level=up))
    E.append(box("Fume hood base", s, _SP - 2.1, 22.25, u, _SP - 0.1, 25.25, u + 3, level=up))
    E.append(box("Fume hood (ducted)", s, _SP - 2.1, 22.25, u + 3, _SP - 0.1, 25.25, u + 7,
                 level=up))
    E.append(box("Fume hood exhaust duct", s, _SP - 1.45, 23.4, u + 7, _SP - 0.75, 24.1, u + 11))
    E.append(box("Hoist beam (1/2-ton trolley, for the press)", s,
                 L / 2 - 0.25, -4.0, APEX_LOW - 0.6, L / 2 + 0.25, 3.0,
                 APEX_LOW))   # under the apex: the gable wall and first rafter pair carry it
    E.append(box("Loading door guard rail (removable)", "Doors", 9.5, -0.35, u + 3.0, 15.5, -0.2,
                 u + 3.15))
    for nm, rect in ZONES:
        x0, y0, x1, y1 = rect
        E.append(box(nm, "Studio-Zones", x0, y0, u, x1, y1, u + 0.02, level=up, zone=True))
    return E


DORMER_WINDOWS = [(8.0, 10.5), (11.75, 14.25), (15.75, 18.25), (19.5, 22.0)]   # between the rafter lines


def person(cx, cy, z, height=5.75, layer="Scale-Figure"):
    """A simple standing figure, facing west, for scale."""
    k = height / 5.75
    E = []
    for side, sgn in (("left", -1), ("right", 1)):
        yl = cy + sgn * 0.3 * k
        E.append(box(f"Figure {side} leg", layer, cx - 0.25 * k, yl - 0.22 * k, z,
                     cx + 0.25 * k, yl + 0.22 * k, z + 2.75 * k))
        ya = cy + sgn * 0.88 * k
        E.append(box(f"Figure {side} arm", layer, cx - 0.17 * k, ya - 0.15 * k, z + 2.55 * k,
                     cx + 0.17 * k, ya + 0.15 * k, z + 4.5 * k))
    E.append(box("Figure torso", layer, cx - 0.38 * k, cy - 0.7 * k, z + 2.75 * k,
                 cx + 0.38 * k, cy + 0.7 * k, z + 4.6 * k))
    E.append(box("Figure neck", layer, cx - 0.17 * k, cy - 0.17 * k, z + 4.6 * k,
                 cx + 0.17 * k, cy + 0.17 * k, z + 4.85 * k))
    r = 0.36 * k
    head = [(cx + r * math.cos(a * math.pi / 4), cy + r * math.sin(a * math.pi / 4), z + 4.85 * k)
            for a in range(8)]
    E.append(prism("Figure head", layer, head, (0, 0, 0.9 * k)))
    return E


def dormer_window_band():
    """Sill and head of the dormer windows: the rectangle of face wall between
    the main roof deck (inside) and the dormer roof (outside)."""
    lo = RIDGE - PITCH * (DORMER_FACE_IN - LENGTH / 2)      # deck underside at the inside face
    return lo + 0.25, DORMER_TOP - 0.25


def dormer():
    """Shed dormer on the east roof, built on top of the main rafter pairs: a
    face wall standing on the rafters DORMER_SETBACK in from the east wall,
    cheek walls on the rafters at 7' and 23', and concealed 2x8 rafters at
    16" o.c. that taper to a point at the ridge and stop at the face wall. The
    eave is boxed in, so no rafter tails show."""
    E = []
    L = LENGTH
    xo, xi = DORMER_FACE, DORMER_FACE_IN

    def under(x):                                  # underside of the dormer rafters (ceiling)
        return RIDGE - DORMER_CEIL_SLOPE * (x - L / 2)

    def rtop(x):                                   # top of the dormer rafters (deck underside)
        return RIDGE - DORMER_PITCH * (x - L / 2)
    dr_w, dr_d = DORMER_RAFTER

    def deck(x):                                   # underside of the main roof deck
        return RIDGE - PITCH * (x - L / 2)

    # face wall: a rectangle from the deck (inside) to the dormer roof (outside),
    # running through the cheeks, plus wedges top and bottom where the two roofs slope
    z0, z1 = deck(xi), DORMER_TOP
    sill, head = dormer_window_band()
    windows = [O(a, b, sill, head, name=f"Dormer window {i + 1}")
               for i, (a, b) in enumerate(DORMER_WINDOWS)]
    face = walls.Side("Dormer face wall", "y", xo, -1, DORMER_W, windows,
                      start=DORMER_Y0, through=True)
    for e in walls.build_walls([face], z0, z1, [(z0, z1)]):
        e.meta["level"] = None
        E.append(e)
    for layer, o0, o1 in walls.LAYERS:
        xa, xb = xo - o1, xo - o0
        # the top runs up between the dormer rafters to the deck (blocking)
        for nm, pts in (("top", [(xa, z1), (xb, z1), (xb, rtop(xb)), (xa, rtop(xa))]),
                        ("bottom", [(xa, deck(xa)), (xb, deck(xb)), (xb, z0), (xa, z0)])):
            pts = [p for i, p in enumerate(pts) if abs(p[1] - pts[i - 1][1]) > 1e-9 or p[0] != pts[i - 1][0]]
            if len(pts) >= 3:
                E.append(prism(f"Dormer face wall {nm} {layer.split('-')[-1].lower()}", layer,
                               [(x, DORMER_Y0, z) for x, z in pts], (0, DORMER_W, 0)))

    # cheek walls, from the ridge down to the face wall, sitting on the trimmer rafters
    for nm, y, inward in (("Dormer south cheek", DORMER_Y0, +1), ("Dormer north cheek", DORMER_Y1, -1)):
        E += walls.Cheek(nm, y, inward, (L / 2, RIDGE), xi, PITCH, DORMER_PITCH).build()

    # concealed 2x8 rafters at 16" o.c., tapering to a point on the rafter pairs
    # at the ridge and bearing on the face wall, between the cheeks
    xe = xo + DORMER_EAVE
    y = DORMER_Y0 + walls.THICKNESS / 2 + DORMER_RAFTER_OC
    k = 1
    while y < DORMER_Y1 - walls.THICKNESS / 2 - 0.1:
        y0 = y - dr_w / 2
        poly = [(L / 2, y0, RIDGE), (xo, y0, rtop(xo)), (xo, y0, under(xo))]
        E.append(prism(f"Dormer rafter {k} (2x8 at 16\" o.c., concealed)", "Roof-Framing-Concealed",
                       poly, (0, dr_w, 0)))
        y += DORMER_RAFTER_OC
        k += 1

    # dormer roof deck and roofing, flush with the main ridge
    t = ROOF_THICK
    y0 = DORMER_Y0 - DORMER_OVERHANG
    poly = [(L / 2, y0, RIDGE), (xe, y0, rtop(xe)), (xe, y0, rtop(xe) + t), (L / 2, y0, RIDGE + t)]
    E.append(prism("Dormer roof (standing-seam metal, 2:12)", "Roof", poly,
                   (0, DORMER_W + 2 * DORMER_OVERHANG, 0)))
    # boxed eave: fascia and soffit close the overhang past the face wall
    poly = [(xo, y0, rtop(xo)), (xe, y0, rtop(xe)), (xe, y0, rtop(xe) - dr_d), (xo, y0, rtop(xo) - dr_d)]
    E.append(prism("Dormer eave, boxed (fascia and soffit)", "Roof", poly,
                   (0, DORMER_W + 2 * DORMER_OVERHANG, 0)))
    return E


def shed():
    """Unheated storage shed on the north wall, running east from the west
    corner: 2x6 walls 7' clear, a 7:12 gable roof with its ridge running
    north-south like the studio's, and a pair of 4' doors in the north gable end."""
    E = []
    D = DEPTH
    x0, x1 = SHED_X
    xm = (x0 + x1) / 2
    yn = D + SHED_DEPTH                          # outside face of the shed's north wall
    t, w, g = SHED_ROOF_THICK, SHED_WALL, "ground"
    under = lambda x: SHED_CLEAR + SHED_PITCH * (SHED_W / 2 - abs(x - xm))   # noqa: E731
    ridge = under(xm)

    E.append(box("Shed slab", "Slab", x0, D, -0.5, x1, yn, 0, level=g))
    E.append(box("Shed west wall", "Walls-Shed", x0, D, 0, x0 + w, yn - w, SHED_CLEAR, level=g))
    E.append(box("Shed east wall", "Walls-Shed", x1 - w, D, 0, x1, yn - w, SHED_CLEAR, level=g))
    E += wall("Shed north wall", "Walls-Shed", "x", x0, x1, yn - w, yn, 0, SHED_CLEAR,
              [O(xm - 4, xm + 4, 0, 6 + 8 / 12, "door", "+d", name="Shed doors (pair of 4', 6'-8\" tall)")],
              level=g)
    E.append(prism("Shed north gable", "Walls-Shed",
                   [(x0, yn - w, SHED_CLEAR), (x1, yn - w, SHED_CLEAR), (xm, yn - w, ridge)],
                   (0, w, 0), level=g))
    yb = yn + SHED_OVERHANG
    for nm, xe in (("Shed roof, west slope (7:12)", x0 - SHED_OVERHANG),
                   ("Shed roof, east slope (7:12)", x1 + SHED_OVERHANG)):
        E.append(prism(nm, "Roof", [(xe, D, under(xe)), (xm, D, ridge), (xm, D, ridge + t),
                                    (xe, D, under(xe) + t)], (0, yb - D, 0)))
    return E


T_AND_G_FACE = 5.125 / 12   # exposed face of a 2x6 tongue-and-groove board
WET_CEIL = 7.5                       # wet room ceiling, under the collar ties
SKIN = 0.02   # thickness of a paint "skin" laid on a finished surface (about 1/4")


def finishes(sides):
    """Paint in the studio: a thin tan skin on every wall surface and a white
    skin under the roof. They sit on their own layers so they can be turned
    off, or recoloured in one place (common.LAYERS)."""
    E = []
    L, D, T, u = LENGTH, DEPTH, walls.THICKNESS, FLOOR2
    tan, white, up = "Finish-Studio-Walls", "Finish-Studio-Ceiling", "upper"

    def skin(name, axis, a0, a1, c, inward, z0, z1, openings=()):
        c0, c1 = sorted((c, c + inward * SKIN))
        ops = [o for o in openings if o.head > z0 and o.sill < z1]
        return wall(name, tan, axis, a0, a1, c0, c1, z0, z1, ops, level=up, infill=False)

    # exterior walls, studio storey
    for sd in sides:
        face = sd.face + sd.inward * T
        a0, a1 = (_W, _E) if sd.axis == "x" else (_W + SKIN, _N - SKIN)
        # under the eaves the ceiling meets the wall a little above the plate
        top = PLATE if sd.axis == "x" else PLATE + PITCH * T
        E += skin(f"{sd.name} studio paint", sd.axis, a0, a1, face, sd.inward, u, top, sd.openings)

    # gable ends: the triangle above the plate, minus its windows / door top
    for nm, y, inward, wins in (("South gable", 0, +1, [(9.5, 15.5, PLATE, u + 7)]),
                                ("North gable", D, -1, [(8.5, 16.5, PLATE + 0.25, PLATE + 4.0)])):
        g = walls.Gable(nm, "x", y, inward, L, PLATE, RIDGE, windows=wins)
        c0 = min(y + inward * T, y + inward * (T + SKIN))
        for i, poly in enumerate(g.pieces()):
            E.append(prism(f"{nm} paint {i}", tan, [(a, c0, z) for a, z in poly], (0, SKIN, 0)))

    # dormer: face wall and the inside of both cheeks
    x_in = DORMER_FACE_IN
    under_d = lambda x: RIDGE - DORMER_CEIL_SLOPE * (x - L / 2)   # noqa: E731
    sill, head = dormer_window_band()
    dormer_windows = [O(a, b, sill, head) for a, b in DORMER_WINDOWS]
    E += skin("Dormer face wall paint", "y", DORMER_Y0 + T, DORMER_Y1 - T, x_in, -1,
              RIDGE - PITCH * (x_in - L / 2), under_d(x_in), dormer_windows)
    cheek_y = ((DORMER_Y0 + T, +1), (DORMER_Y1 - T, -1))
    for y, inward in cheek_y:
        ch = walls.Cheek("", y, inward, (L / 2, RIDGE), x_in, PITCH, DORMER_CEIL_SLOPE)   # up to the ceiling
        c0 = min(y, y + inward * SKIN)
        E.append(prism(f"Dormer cheek paint ({'south' if inward > 0 else 'north'})", tan,
                       [(x, c0, z) for x, z in ch.polygon()], (0, SKIN, 0), level=up))

    # interior partitions in the studio, both faces
    iw = INT_WALL
    E += skin("Stair guard wall paint (studio side)", "y", STAIR_Y1, _WET[1], _SP, -1, u, u + 3.5)
    E += skin("Stair guard wall paint (stair side)", "y", STAIR_Y1, _WET[1], STAIR_X0, +1, u, u + 3.5)
    wx, wy = _WET
    hc = u + WET_CEIL
    E += skin("Wet room south wall paint (studio side)", "x", wx, _SP, wy, -1, u, hc)
    E += skin("Wet room south wall paint (wet room side)", "x", wx + iw, _SP, wy + iw, +1, u, hc)
    door = [O(22.25, 25.25, u, u + 7)]
    E += skin("Wet room west wall paint (studio side)", "y", wy + iw, _N, wx, -1, u, hc, door)
    E += skin("Wet room west wall paint (wet room side)", "y", wy + iw, _N, wx + iw, +1, u, hc, door)
    E += skin("Wet room east wall paint (wet room side)", "y", wy + iw, _N, _SP, -1, u, hc)
    E += skin("Wet room east wall paint (stair side)", "y", wy, _N, STAIR_X0, +1, u, hc)

    # ceiling: 2x6 tongue-and-groove decking, painted white, laid across the
    # rafters (boards run north-south) on the underside of the roof planes and
    # of the dormer roof. Each board is its own piece so the joints read.
    def ceiling(nm, xr, xe, z_at, pitch, y0, y1):
        """Boards from the ridge side xr out to xe, 5-1/8" face measured on the slope."""
        step = T_AND_G_FACE / (1 + pitch ** 2) ** 0.5
        sgn = 1 if xe > xr else -1
        n = int(abs(xe - xr) / step + 0.999)
        for k in range(n):
            a = xr + sgn * k * step
            b = xr + sgn * min((k + 1) * step, abs(xe - xr))
            poly = [(a, y0, z_at(a)), (b, y0, z_at(b)), (b, y0, z_at(b) - SKIN), (a, y0, z_at(a) - SKIN)]
            E.append(prism(f"{nm}, T&G board {k + 1}", white, poly, (0, y1 - y0, 0), level=None))

    under_main = lambda x: RIDGE - PITCH * abs(x - L / 2)   # noqa: E731
    ceiling("Studio ceiling, west slope", L / 2, _W, under_main, PITCH, _W, _N)
    ceiling("Studio ceiling, east slope (south)", L / 2, _E, under_main, PITCH, _W, DORMER_Y0 + T)
    ceiling("Studio ceiling, east slope (north)", L / 2, _E, under_main, PITCH, DORMER_Y1 - T, _N)
    ceiling("Studio ceiling, east slope (below dormer)", x_in, _E, under_main, PITCH,
            DORMER_Y0 + T, DORMER_Y1 - T)
    ceiling("Studio ceiling, dormer", L / 2, x_in, under_d, DORMER_CEIL_SLOPE, DORMER_Y0 + T, DORMER_Y1 - T)
    return E


COLLAR_Z = 8.0                       # underside, above the studio floor
COLLAR_DEPTH = 7.25 / 12             # 2x8
BOARD = 1.5 / 12                     # one 2x
RAFTER_DEPTH = 9.25 / 12             # 4x10, all exposed
RAFTER_W = 3.5 / 12                  # 4x lumber
RAFTER_SPACING = 4.0                 # 48" o.c.
RAFTER_Y = tuple(15.0 + k * RAFTER_SPACING for k in range(-3, 4))   # 3' to 27', symmetric
COLLAR_Y = RAFTER_Y                  # a tie on every rafter
RAFTER_DV = RAFTER_DEPTH * (1 + PITCH ** 2) ** 0.5   # vertical depth of a sloped 4x10
APEX_LOW = RIDGE - RAFTER_DV         # underside of the rafter pairs where they meet at the ridge


def exposed_framing():
    """The studio's roof structure, all exposed: 4x10 rafter pairs at 48" o.c.
    that meet at the ridge (no ridge beam), each with a pair of 2x8 collar ties,
    so every 4' there is a complete rafter-and-tie assembly carrying the roof.
    The pairs run unbroken through the dormer, which sits on top of them; under
    the dormer they are open to the room. The white T&G deck sits on the
    rafters, so insulation goes above the deck."""
    E = []
    L, T = LENGTH, walls.THICKNESS
    lay = "Exposed-Framing"
    top = lambda x: RIDGE - PITCH * abs(x - L / 2)          # noqa: E731  top edge of the rafters
    dv = RAFTER_DV

    def rafter(name, y, side):
        """side -1 = west, +1 = east. Plumb cut at the ridge against its mate,
        bird's mouth seat on the wall plate."""
        xa = L / 2
        xe = T - 0.25 if side < 0 else L - T + 0.25      # bears on the inner stud row's plate
        x_seat = L / 2 + side * (RIDGE - dv - PLATE) / PITCH
        y0 = y - RAFTER_W / 2
        poly = [(xa, y0, top(xa)), (xe, y0, top(xe)), (xe, y0, PLATE),
                (x_seat, y0, PLATE), (xa, y0, top(xa) - dv)]
        E.append(prism(name, lay, poly, (0, RAFTER_W, 0)))

    zb = FLOOR2 + COLLAR_Z
    zt = zb + COLLAR_DEPTH
    run = lambda z: (RIDGE - z) / PITCH     # noqa: E731  half-width where z meets the rafter tops
    for i, y in enumerate(RAFTER_Y):
        rafter(f"Rafter pair {i + 1}, west (4x10, exposed)", y, -1)
        rafter(f"Rafter pair {i + 1}, east (4x10, exposed)", y, +1)
        for side, y0 in (("south", y - RAFTER_W / 2 - BOARD), ("north", y + RAFTER_W / 2)):
            poly = [(L / 2 - run(zb), y0, zb), (L / 2 + run(zb), y0, zb),
                    (L / 2 + run(zt), y0, zt), (L / 2 - run(zt), y0, zt)]
            E.append(prism(f"Collar tie {i + 1}, {side} 2x8 (exposed)", lay, poly, (0, BOARD, 0)))
    return E


def summary():
    gross = LENGTH * DEPTH
    stair = (LENGTH - _SP) * (DEPTH - HALL_WALL)  # studio stair hall on the ground floor
    return {
        "footprint": f"{DEPTH:g}' N-S x {LENGTH:g}' E-W",
        "gross_per_floor": gross,
        "adu_gross": gross - stair,
        "studio_gross": gross,
        "stair_gross": stair,
        "adu_ceiling": FLOOR2 - FLOOR_THICK,
        "studio_plate": PLATE - FLOOR2,
        "studio_peak": APEX_LOW - FLOOR2,                # under the rafter apex
        "ridge_height": RIDGE + ROOF_THICK,
        "roof_pitch": f"{int(PITCH * 12)}:12",
        "shed": f"{SHED_X[1] - SHED_X[0]:g}' E-W x {SHED_DEPTH:g}' N-S",
        "shed_clear": SHED_CLEAR,
        "shed_ridge": SHED_CLEAR + SHED_PITCH * SHED_W / 2,
        "dormer_width": DORMER_W,
        "dormer_pitch": f"{int(DORMER_PITCH * 12)}:12",
        "dormer_setback": DORMER_SETBACK,
        "dormer_face_low": RIDGE - PITCH * (DORMER_FACE_IN - LENGTH / 2) - FLOOR2,
        "dormer_east_height": RIDGE - DORMER_CEIL_SLOPE * (DORMER_FACE_IN - LENGTH / 2) - FLOOR2,
        "dormer_glass": dormer_window_band()[1] - dormer_window_band()[0],
        "plain_east_height": PLATE - FLOOR2,
    }


TITLE = "Studio Loft + ADU"
SUBTITLE = "Scheme B · ADU below, studio above · 30' × 25' · ridge north-south · east shed dormer"
FLOOR_NAMES = {"ground": "Ground", "upper": "Upper"}
VIEW = viewer_settings(LENGTH, DEPTH,
                       presets=[["Whole building", 31], ["Studio floor", FLOOR2 + 5.75],
                                ["ADU floor", 7.5]],
                       inside={"pos": [18.5, FLOOR2 + 5.5, -3.0], "tgt": [7.5, FLOOR2 + 5.0, -27]},
                       inside_label="Inside studio", inside_cut=31)


def brief():
    s = summary()
    return f"""
<div>
  <h2>The idea</h2>
  <p>The ADU sits at grade, so the home has step-free entry, a short walk from the street, and
  room for the piano. The print studio is a vaulted loft above, under a roof whose ridge runs
  north-south. That puts a gable on the north, which is glazed high up for steady north light,
  and a gable on the south with a pair of 6' loading doors and a hoist beam for lifting the press,
  paper and flat files in.</p>
  <p>A {s['dormer_width']:g}' shed dormer on the east roof starts at the ridge and drops at a
  shallow {s['dormer_pitch']} to a face wall {s['dormer_setback']:g} ft in from the east wall.
  It is built on top of the main rafter pairs, which run through it unbroken and stay open to
  the room: the side walls sit on the rafters at 7' and 23', the face wall stands on the
  rafters, and concealed 2x8 dormer rafters at 16&quot; o.c. sit above a white T&amp;G ceiling.
  Inside, the dormer face runs from
  {s['dormer_face_low']:.1f} ft to {s['dormer_east_height']:.1f} ft above the floor, with a band
  of four clerestory windows (about {s['dormer_glass'] * 12:.0f}&quot; of glass) for morning
  light. East of it, the main roof slopes down to the
  {s['plain_east_height']:g} ft wall over the stair and landing.</p>
  <p>The studio has its own door on the north side, at the east end. Inside, an enclosed stair
  climbs south along the east wall to a landing at the south end of the studio; it never connects
  to the ADU. Wet work is in a closed room on the north side, directly over the ADU bath, so drains
  stack and the fume-hood duct runs straight up.</p>
  <p>A {s['shed']} storage shed runs along the north wall from the west corner, with
  {s['shed_clear']:g} ft walls and a {s['roof_pitch']} gable roof that matches the studio's, its ridge also
  running north-south. A pair of 4' doors opens in the north gable end. It stops 2 ft short of the
  studio door, which keeps its own path. The shed covers the bedroom's and the bath's north walls:
  the bedroom keeps its west window, and the bath gets an exhaust fan. Upstairs, the studio's
  north windows sit higher (sills at 3' and 3'-6"), and the second shifts east of the shed ridge,
  so both clear the shed roof.</p>
</div>
<div>
  <h2>Key numbers</h2>
  <table>
    <tr><td>Footprint</td><td class="n">{s['footprint']}</td></tr>
    <tr><td>Storage shed (north side)</td><td class="n">{s['shed']}</td></tr>
    <tr><td>Shed height: walls / under ridge</td><td class="n">{s['shed_clear']:g} ft / {s['shed_ridge']:.2f} ft</td></tr>
    <tr><td>Gross area per floor</td><td class="n">{s['gross_per_floor']:,.0f} sf</td></tr>
    <tr><td>ADU (gross, excl. studio stair)</td><td class="n">{s['adu_gross']:,.0f} sf</td></tr>
    <tr><td>Studio (gross, incl. stair opening)</td><td class="n">{s['studio_gross']:,.0f} sf</td></tr>
    <tr><td>ADU wall / ceiling height</td><td class="n">{s['adu_ceiling']:g} ft</td></tr>
    <tr><td>Studio wall height / under rafter apex</td><td class="n">{s['studio_plate']:g} ft / {s['studio_peak']:.1f} ft</td></tr>
    <tr><td>Roof pitch / ridge height</td><td class="n">{s['roof_pitch']} / {s['ridge_height']:.1f} ft</td></tr>
    <tr><td>East dormer: width / pitch</td><td class="n">{s['dormer_width']:g} ft / {s['dormer_pitch']}</td></tr>
    <tr><td>Dormer face: set back from east wall</td><td class="n">{s['dormer_setback']:g} ft</td></tr>
    <tr><td>Dormer face inside: bottom / top</td><td class="n">{s['dormer_face_low']:.1f} ft / {s['dormer_east_height']:.1f} ft</td></tr>
  </table>
</div>
{rooms_html(ROOMS, FLOOR_NAMES)}
<div>
  <h2>What changes with the studio upstairs</h2>
  <ul>
    <li><b>The press needs structure.</b> A loaded etching press can weigh 1,000 to 2,500 lb on a
    small footprint. The studio floor is drawn 16&quot; deep, and the press sits over the
    bedroom/bath wall line so a beam can carry it to the foundation. An engineer should size this
    for your actual press.</li>
    <li><b>Getting the press up.</b> Presses usually come apart for moving, but the bed and frame
    are still heavy. The hoist beam over the south loading doors takes a chain hoist; the doors
    get a removable guard rail.</li>
    <li><b>Wet work over a dwelling.</b> The wet room needs a waterproof floor with a curb or pan,
    and a sealed ceiling so fumes stay in the hood's reach. Any acid or ferric waste needs
    collecting or neutralizing, never pouring down a drain that runs through the ADU.</li>
    <li><b>Sound both ways.</b> A press is quiet, but footsteps and rolling carts are not. The
    floor gets insulation and a resilient ceiling below, which also keeps the piano out of the studio.</li>
    <li><b>The dormer.</b> It is framed on top of the main rafter pairs, so the roof structure
    is not cut. Its 2x8 rafters bear on the rafter pairs at the ridge and on the face wall, and the
    face wall and side walls bear on the 4x10s, so those rafters carry extra load and an engineer
    should check them. The dormer rafters taper to a point at the ridge, so the dormer roof is flush
    with the main ridge, and its eave is boxed in. At 2:12 it needs standing-seam metal or a
    membrane, not shingles. East glass gives direct morning sun; shades or diffusing glass
    keep it off the work tables.</li>
    <li><b>Exposed roof framing.</b> The roof is carried by plain rafter-and-tie assemblies,
    with no ridge beam: every 4 ft a pair of 4x10 rafters meets at the ridge and is tied by a pair
    of 2x8 collar ties at {COLLAR_Z:g} ft, 2 ft above the wall plate. Ties that low, in the bottom
    third of the rise, keep the rafters from pushing the walls out, so each pair works as a simple
    truss. The pairs run unbroken through the dormer. The ceiling is the roof deck itself: 2x6
    tongue-and-groove boards laid across the rafters and painted white. The 2x6 decking spans the
    4 ft between rafters. With nothing between the rafters, the roof insulation goes above the deck
    as rigid boards under the roofing, which an energy check should confirm.
    Clear height under the rafter apex is {s['studio_peak']:.1f} ft.</li>
    <li><b>Low studio walls.</b> The studio walls are 6 ft, so the ceiling reaches 7 ft about 2 ft in
    from the east and west walls and 8 ft about 4 ft in. Low storage, flat files and drying racks
    fit along the walls; windows are kept below the 6 ft plate, and the loading doors run up into
    the south gable to stay 7 ft tall.</li>
    <li><b>Height.</b> The ridge is {s['ridge_height']:.1f} ft, under the 25 ft cap many cities
    set for ADUs.</li>
  </ul>
</div>
<div>
  <h2>Compared with Scheme A</h2>
  <ul>
    <li>ADU at grade: step-free and better for aging in place, but smaller (about
    {s['adu_gross']:,.0f} sf gross against about 750 sf).</li>
    <li>Studio: brighter and more private, with a vaulted ceiling and north gable glass, but the
    press, paper and supplies all go up a flight of stairs.</li>
    <li>Footprint 750 sf against 864 sf, which helps on a tight lot or with lot-coverage limits.</li>
    <li>No studio WC. The studio would share the ADU bath, which only works if you live there.</li>
  </ul>
</div>
{walls.assembly_html()}
<div class="wide q">
  <h2>Questions for you</h2>
  <ol>
    <li><b>Your press.</b> Make, bed size and weight decide the floor structure and how we lift it.</li>
    <li><b>Who uses the studio?</b> If it's only you and you live in the ADU, sharing the bath is fine.
    If others will work there, it needs its own WC.</li>
    <li><b>Site.</b> The studio and the shed are now reached from the north and the ADU from the
    west. Is the north side where the driveway or alley is?</li>
    <li><b>Height limit.</b> Do you know your city's ADU height cap?</li>
  </ol>
</div>
"""
