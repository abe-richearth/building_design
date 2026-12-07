"""Scheme B: ADU on the ground floor, print studio above.

30' north-south x 25' east-west, ridge running north-south so the gables
face north and south. The north gable is glazed for studio north light; the
south gable has loading doors and a hoist beam for getting the press upstairs.
A shed dormer on the east roof starts at the ridge and lifts the east side of
the studio, with its face wall set 2' back from the east wall on the main roof.
A full-width 25' x 12' storage shed runs along the north wall under a 7:12
gable roof like the studio's, with a shed dormer on its east slope over the
stair. The studio is reached through it: a stair starts in the shed and climbs
south along its east wall, through a door in the building's north wall onto a
landing, then turns and climbs west along the north wall, over the ADU's
mechanical room, to the studio floor.

Units: feet. x = east, y = north, z = up. Origin = SW corner of the
building, top of ground-floor slab.
"""
import walls
from common import LAYERS, room_area, rooms_html, viewer_settings  # noqa: F401
from furniture import etching_press, person, steinway_s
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
# The dormer rafters run full depth at 2:12 from the ridge, flush with the main
# ridge. Only their upper ends taper: where they meet the main rafters near the
# ridge, the underside is cut to the 7:12 rafter line so they sit on the pairs.
DORMER_TAPER = DORMER_RAFTER[1] / (PITCH - DORMER_PITCH)   # length of the cut, horizontally


def dormer_ceiling(x):
    """Underside of the dormer rafters (the dormer ceiling) at x."""
    dx = x - LENGTH / 2
    return max(RIDGE - DORMER_PITCH * dx - DORMER_RAFTER[1], RIDGE - PITCH * dx)


DORMER_TOP = dormer_ceiling(DORMER_FACE)    # rafter underside at the face

RISERS = 16
RISE = FLOOR2 / RISERS                 # 7"
TREAD = 10 / 12
STAIR_W = 4.0                          # stair and entry, north-south
STAIR_YS = DEPTH - EXT_WALL - STAIR_W  # south side of the stair (north face of the 1-hr wall)
# Flight 1: in the shed, along its east wall, climbing south to a landing just
# inside the north wall. Flight 2: from the landing, west along the north wall.
RISERS_1 = 7
LANDING_Z = RISERS_1 * RISE            # 4'-1"
LANDING_THICK = 0.75
FLIGHT1_X = (21.0, LENGTH - 0.5)       # between the shed's east wall and an open (guarded) side
FLIGHT1_YB = DEPTH + (RISERS_1 - 1) * TREAD   # bottom riser, in the shed
STAIR_XB = 20.75                       # west edge of the landing = first riser of flight 2
STAIR_XT = STAIR_XB - (RISERS - RISERS_1 - 1) * TREAD   # top riser, at the studio floor
DOOR_H = 6 + 8 / 12
STAIR_SLOPE = RISE / TREAD
MECH_WALL = STAIR_YS - INT_WALL        # ADU / mech room + stair wall (south face)

# Storage shed against the north wall, west of the studio door
SHED_X = (0.0, LENGTH)                  # full width of the building
SHED_W = SHED_X[1] - SHED_X[0]
SHED_DEPTH = 12.0                       # north-south
SHED_CLEAR = 7.0                        # wall height (clear inside); more toward the ridge
SHED_WALL = 0.5                         # 2x6 framing and siding, unheated
SHED_PITCH = PITCH                      # 7:12, matching the studio roof; ridge runs north-south
# Shed dormer on the east slope, over the studio stair: its roof falls east at
# 2:12 from where it meets the gable slope, high enough to clear the stair and
# the door at its landing, and low enough to stay under the studio's north window.
SHED_DORMER_Z = 11.0                    # underside of the dormer roof at the east wall (inside face)
SHED_DORMER_PITCH = 2 / 12
SHED_DORMER_Y1 = DEPTH + 6.0            # its north cheek (inside face), past the bottom of the stair
SHED_ROOF_THICK = 0.6
SHED_OVERHANG = 1.0
PLAN_EXTRA_NORTH = SHED_DEPTH + 5.0     # plans reach far enough north to show it and its door swings

_W, _N, _E = EXT_WALL, DEPTH - EXT_WALL, LENGTH - EXT_WALL
_X = 14.5                               # living / bedroom-bath wall (south face)
# The bath and the studio wet room share the same walls, one above the other,
# so the drains and the fume-hood duct stack.
_WX = (14.5, 20.75)                     # bath / wet room: outer faces of the west and east walls
_WY = 17.5                              # wet room south wall (south face); north wall is the stair guard
PRESS_Y = 19.0

ROOMS = [
    ("ground", "Living / Kitchen", (_W, _W, _E, _X), []),
    ("ground", "Bedroom", (_W, _X + INT_WALL, _WX[0], MECH_WALL), []),
    ("ground", "Bath", (_WX[0] + INT_WALL, _X + INT_WALL, _WX[1] - INT_WALL, MECH_WALL), []),
    ("ground", "Laundry / pantry", (_WX[1], _X + INT_WALL, _E, MECH_WALL), []),
    ("ground", "Mech / storage", (_W, STAIR_YS, _E, _N), []),
    ("ground", "Storage shed", (SHED_X[0] + SHED_WALL, DEPTH, SHED_X[1] - SHED_WALL,
                                DEPTH + SHED_DEPTH - SHED_WALL), []),
    ("upper", "Print Studio", (_W, _W, _E, _N),
     [(_WX[0], _WY, _WX[1], STAIR_YS), (STAIR_XT, STAIR_YS, _E, _N)]),
    ("upper", "Wet room", (_WX[0] + INT_WALL, _WY + INT_WALL, _WX[1] - INT_WALL, MECH_WALL), []),
    ("upper", "Stair", (STAIR_XT, STAIR_YS, _E, _N), []),
]
LABEL_AT = {
    "Living / Kitchen": (9.0, 2.6),
    "Bedroom": (7.0, 16.2),
    "Bath": (16.6, 19.8),
    "Mech / storage": (10.5, 27.25),
    "Storage shed": (10.0, 36.0),
    "Stair": (17.4, 27.25),
    "Print Studio": (9.0, 14.4),
    "Wet room": (16.6, 21.0),
    "Laundry / pantry": (22.6, 18.6),
}
LABEL_VERTICAL = {"Laundry / pantry"}

ZONES = [
    ("Press clearance", (1.5, PRESS_Y - 3.5, 13.5, PRESS_Y + 3.3)),
    ("Dirty zone", (8.25, PRESS_Y + 3.3, _WX[0], MECH_WALL)),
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
    E.append(box("Apron at shed doors", "Slab", SHED_DOORS_X - 5, D + SHED_DEPTH, -0.5,
                 SHED_DOORS_X + 5, D + SHED_DEPTH + 5, -0.05))
    E.append(box("Path to studio door", "Slab", 20.5, D + SHED_DEPTH, -0.5, 24.5,
                 D + SHED_DEPTH + 8, -0.05))
    E.append(box("Path to ADU entry", "Slab", -10, 9.0, -0.5, 0, 14.0, -0.05))
    E.append(box("Ground floor slab", "Slab", 0, 0, -0.5, L, D, 0, level="ground"))

    # --- exterior walls -----------------------------------------------------------
    south = [
        O(2, 8, 2, 7.5, name="Living south window 1"),
        O(10, 17, 2, 7.5, name="Living south window 2"),
        O(19.5, 23.5, 3.5, 7, name="Kitchen south window"),
        O(3, 7, u + 2.5, u + 5.25, name="Studio south window"),
        O(9.5, 15.5, u, PLATE, "door", "+d", name="Studio loading doors (pair, 6')"),
        O(21.5, 23.5, u + 2.5, u + 5.25, name="Studio south window 2"),
    ]
    north = [
        O(21, 24, LANDING_Z, LANDING_Z + DOOR_H, "door", "-b",
          name="Studio door (from the shed stair, at the landing)"),
        O(2.5, 7, u + 3.0, u + 5.25, name="Studio north window 1"),       # sills raised to clear the shed roof
        O(21.25, 23.75, u + 3.0, u + 5.25, name="Studio north window 3"),   # clears the shed roof
    ]
    west = [
        O(3, 9, 2, 7.5, name="Living west window"),
        O(10, 13, 0, 7, "door", "+a", name="ADU entry door"),
        O(18, 22, 2.5, 7, name="Bedroom west window"),
        O(STAIR_YS + 0.5, STAIR_YS + 3.5, 0, 7, "door", "+a", name="Mech room door (exterior)"),
        O(3, 7, u + 3.75, u + 5.25, name="Studio west window 1"),
        O(9, 13, u + 3.75, u + 5.25, name="Studio west window 2"),
    ]
    east = [
        O(4.5, 8.5, 3.75, 7, name="Kitchen east window"),
        O(19.0, 21.0, 4.5, 7, name="Laundry east window"),
        O(9, 13, u + 2.5, u + 5.25, name="Studio east window"),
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
                 _W, _W, z0, _E, STAIR_YS, z1, level="upper"))
    E.append(box("Studio floor at top of stair", "Floors", _W, STAIR_YS, z0, STAIR_XT, _N, z1,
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
    E += wall("Mech room / stair wall (1-hr, ADU / studio)", "Walls-Interior", "x", _W, _E,
              MECH_WALL, STAIR_YS, 0, top, level=g)
    E += wall("Living / bedroom wall", "Walls-Interior", "x", _W, _E, _X, _X + iw, 0, top,
              [O(10.5, 13.17, 0, 7, "door", "+a", name="Bedroom door"),
               O(15.5, 18.0, 0, 7, "door", "+a", name="Bath door"),
               O(21.5, 24.0, 0, 7, "door", "+a", name="Laundry door")], g)
    E += wall("Bedroom / bath wall", "Walls-Interior", "y", _X + iw, MECH_WALL,
              _WX[0], _WX[0] + iw, 0, top, level=g)
    E += wall("Bath / laundry wall", "Walls-Interior", "y", _X + iw, MECH_WALL,
              _WX[1] - iw, _WX[1], 0, top, level=g)

    # --- upper floor partitions (studio) -----------------------------------------------
    up = "upper"
    wx0, wx1 = _WX
    E += wall("Stair guard wall (42\")", "Walls-Interior", "x", STAIR_XT, wx0, MECH_WALL, STAIR_YS,
              u, u + 3.5, level=up)
    E += wall("Stair guard wall, east (42\")", "Walls-Interior", "x", wx1, _E, MECH_WALL,
              STAIR_YS, u, u + 3.5, level=up)
    hc = u + WET_CEIL                             # wet room ceiling; the collar ties rest on it
    E += wall("Wet room north wall (over the stair)", "Walls-Interior", "x", wx0, wx1,
              MECH_WALL, STAIR_YS, u, hc, level=up)
    E += wall("Wet room south wall", "Walls-Interior", "x", wx0, wx1, _WY, _WY + iw, u, hc,
              level=up)
    E += wall("Wet room west wall", "Walls-Interior", "y", _WY + iw, MECH_WALL, wx0, wx0 + iw,
              u, hc, [O(19.5, 22.5, u, u + 7, "door", "+a", name="Wet room door (3')")], up)
    E += wall("Wet room east wall", "Walls-Interior", "y", _WY + iw, MECH_WALL, wx1 - iw, wx1,
              u, hc, level=up)
    E.append(box("Wet room ceiling (keeps fumes in)", "Finish-Studio-Ceiling",
                 wx0 + iw, _WY + iw, hc - 0.1, wx1 - iw, MECH_WALL, hc))

    # --- stair (studio only): flight 1 in the shed climbing south, a landing just
    # inside the north wall, flight 2 climbing west along the north wall -----------------
    ys, yn = STAIR_YS, _N
    fx0, fx1 = FLIGHT1_X
    for k in range(1, RISERS_1):                  # flight 1: treads 1-6
        y = FLIGHT1_YB - k * TREAD
        E.append(box(f"Tread {k}", "Stair", fx0, y, k * RISE - 0.15, fx1, y + TREAD + 0.08,
                     k * RISE, level=g))
    E.append(prism("Stair stringer, flight 1", "Stair",
                   [(fx1 - 0.15, FLIGHT1_YB, 0), (fx1 - 0.15, D, LANDING_Z - RISE),
                    (fx1 - 0.15, D, LANDING_Z), (fx1 - 0.15, FLIGHT1_YB, RISE)], (0.15, 0, 0)))
    E.append(prism("Stair guard, flight 1 (shed side, 36\")", "Stair",
                   [(fx0, FLIGHT1_YB, 0), (fx0, D, LANDING_Z - RISE), (fx0, D, LANDING_Z + 3.0),
                    (fx0, FLIGHT1_YB, RISE + 3.0)], (0.12, 0, 0)))
    E.append(box("Stair landing", "Stair", STAIR_XB, ys, LANDING_Z - LANDING_THICK, _E, yn,
                 LANDING_Z))
    E.append(box("Landing threshold (in the north wall)", "Stair", 21.0, yn, LANDING_Z - 0.15,
                 24.0, D, LANDING_Z))
    n2 = RISERS - RISERS_1                        # flight 2: 9 risers, 8 treads
    for j in range(1, n2):
        x = STAIR_XB - j * TREAD
        z = LANDING_Z + j * RISE
        E.append(box(f"Tread {RISERS_1 - 1 + j}", "Stair", x - 0.08, ys, z - 0.15,
                     x + TREAD, yn, z))
    E.append(prism("Stair stringer, flight 2", "Stair",
                   [(STAIR_XB, yn - 0.15, LANDING_Z - LANDING_THICK),
                    (STAIR_XT, yn - 0.15, FLOOR2 - RISE), (STAIR_XT, yn - 0.15, FLOOR2),
                    (STAIR_XB, yn - 0.15, LANDING_Z + RISE)], (0, 0.15, 0)))
    rail = 2.83                                   # 34" above the tread nosings
    E.append(prism("Handrail, flight 2", "Stair",
                   [(STAIR_XB, ys + 0.05, LANDING_Z + RISE + rail),
                    (STAIR_XT, ys + 0.05, FLOOR2 - RISE + rail),
                    (STAIR_XT, ys + 0.05, FLOOR2 - RISE + rail + 0.15),
                    (STAIR_XB, ys + 0.05, LANDING_Z + RISE + rail + 0.15)], (0, 0.15, 0)))
    # 1-hr gypsum soffit under flight 2 and the landing: the mech room's ceiling there
    zl = LANDING_Z - LANDING_THICK
    E.append(prism("Stair soffit (1-hr, mech room ceiling)", "Finish-Studio-Ceiling",
                   [(STAIR_XB, ys, zl), (STAIR_XT, ys, top), (STAIR_XT, ys, top + 0.1),
                    (STAIR_XB, ys, zl + 0.1)], (0, yn - ys, 0), plan=False))
    E.append(box("Landing soffit (1-hr)", "Finish-Studio-Ceiling", STAIR_XB, ys, zl - 0.1,
                 _E, yn, zl, plan=False))

    # --- ADU furniture -------------------------------------------------------------------
    f = "ADU-Furniture"
    E.append(box("Sofa", f, 1.0, 2.5, 0, 4.0, 9.5, 2.75, level=g))
    E.append(box("Coffee table", f, 5.0, 4.5, 0, 7.0, 7.5, 1.5, level=g))
    # piano: pianist faces the south window, lid opens west toward the sofa
    E += steinway_s(kx=16.5, yn=10.0, z=0, facing="south")
    # kitchen: an L in the south-east corner
    E.append(box("Kitchen counter (south)", f, 18.5, _W, 0, _E, _W + 2.15, 3, level=g))
    E.append(box("Kitchen counter (east)", f, _E - 2.15, _W + 2.15, 0, _E, 9.2, 3, level=g))
    E.append(box("Refrigerator", f, _E - 2.4, 9.3, 0, _E, 12.1, 6.5, level=g))
    E.append(box("Dining table", f, 5.0, 10.5, 0, 10.0, 13.5, 2.5, level=g))
    # bedroom (west)
    bw = _WX[0]
    E.append(box("Closet", f, bw - 2.05, 18.0, 0, bw - 0.05, 23.5, 8, level=g))
    E.append(box("Queen bed", f, 4.25, MECH_WALL - 6.67, 0, 9.25, MECH_WALL - 0.05, 2, level=g))
    # bath (under the wet room)
    bx0, bx1 = _WX[0] + iw, _WX[1] - iw
    E.append(box("Bathtub / shower", f, bx0 + 0.05, MECH_WALL - 2.5, 0, bx0 + 5.05,
                 MECH_WALL - 0.05, 1.75, level=g))
    E.append(box("Toilet", f, bx1 - 2.3, 15.2, 0, bx1 - 0.05, 16.75, 1.4, level=g))
    E.append(box("Vanity", f, bx1 - 1.85, 18.75, 0, bx1 - 0.05, 21.75, 2.8, level=g))
    # laundry / pantry (east)
    E.append(box("Stacked washer/dryer", f, _E - 2.5, MECH_WALL - 2.6, 0, _E - 0.05,
                 MECH_WALL - 0.05, 6, level=g))
    E.append(box("Pantry shelves", f, _E - 1.3, 15.4, 0, _E - 0.05, 18.6, 7, level=g))
    # mech room (under the stair, full height at the west end)
    E.append(box("Heat pump water heater", f, 5.75, _N - 1.6, 0, 7.25, _N - 0.1, 5.5, level=g))
    E.append(box("Electrical panel", f, 3.25, _N - 0.35, 3.5, 4.75, _N - 0.05, 6.5, level=g))
    E.append(box("Mini-split air handler", f, 1.0, _N - 1.0, 0, 2.75, _N - 0.1, 4.0, level=g))

    # --- studio equipment ----------------------------------------------------------------
    s = "Studio-Equipment"
    E += etching_press(px=7.5, py=PRESS_Y, z=u)   # over the bedroom; a beam carries it
    E += person(12.0, PRESS_Y, u)                 # 5'-9" figure at the end of the press bed, for scale
    gy = MECH_WALL                                # studio face of the stair guard
    E.append(box("Inking table (glass slab top)", s, 8.5, gy - 2.45, u, 14.25, gy - 0.1, u + 3,
                 level=up))
    E.append(box("Glass inking slab", "Glazing", 9.0, gy - 2.2, u + 3, 13.75, gy - 0.35, u + 3.08,
                 level=up))
    E.append(box("Paper prep / blotter table", s, 15.0, 11.0, u, 18.0, 17.0, u + 3, level=up))
    E.append(box("Paper soaking tray", s, 15.0, 8.0, u, 18.0, 10.5, u + 2.6, level=up))
    E.append(box("Flat files 1", s, _W + 0.1, 3.0, u, _W + 3.75, 7.5, u + 3.5, level=up))
    E.append(box("Flat files 2", s, _W + 0.1, 7.5, u, _W + 3.75, 12.0, u + 3.5, level=up))
    E.append(box("Clean work table", s, 6.5, 8.0, u, 12.5, 12.0, u + 3, level=up))
    E.append(box("Drying rack", s, 18.4, 3.0, u, 20.25, 8.0, u + 5, level=up))
    wx0, wx1 = _WX[0] + iw, _WX[1] - iw            # wet room, inside faces
    E.append(box("Deep sink (5' stainless)", s, wx0 + 0.15, gy - 2.1, u, wx0 + 5.15, gy - 0.1,
                 u + 3, level=up))
    E.append(box("Fume hood base", s, wx1 - 2.1, 18.0, u, wx1 - 0.1, 21.0, u + 3, level=up))
    E.append(box("Fume hood (ducted)", s, wx1 - 2.1, 18.0, u + 3, wx1 - 0.1, 21.0, u + 7,
                 level=up))
    dx = wx1 - 0.75
    E.append(box("Fume hood exhaust duct", s, dx - 0.35, 19.15, u + 7, dx + 0.35, 19.85,
                 dormer_ceiling(dx) + 1.5))   # up through the dormer roof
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


def dormer_window_band():
    """Sill and head of the dormer windows: the rectangle of face wall between
    the main roof deck (inside) and the dormer roof (outside)."""
    lo = RIDGE - PITCH * (DORMER_FACE_IN - LENGTH / 2)      # deck underside at the inside face
    return lo + 0.25, DORMER_TOP - 0.25


def dormer():
    """Shed dormer on the east roof, built on top of the main rafter pairs: a
    face wall standing on the rafters DORMER_SETBACK in from the east wall,
    cheek walls on the rafters at 7' and 23', and concealed 2x8 rafters at
    16" o.c., cut at their upper ends to sit on the rafter pairs, stopping at
    the face wall. The
    eave is boxed in, so no rafter tails show."""
    E = []
    L = LENGTH
    xo, xi = DORMER_FACE, DORMER_FACE_IN

    def under(x):                                  # underside of the dormer rafters (ceiling)
        return dormer_ceiling(x)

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

    # concealed 2x8 rafters at 16" o.c., full depth, their upper ends cut to sit on the rafter pairs
    # at the ridge and bearing on the face wall, between the cheeks
    xe = xo + DORMER_EAVE
    y = DORMER_Y0 + walls.THICKNESS / 2 + DORMER_RAFTER_OC
    k = 1
    while y < DORMER_Y1 - walls.THICKNESS / 2 - 0.1:
        y0 = y - dr_w / 2
        xt = L / 2 + DORMER_TAPER          # end of the cut where it bears on the rafter pairs
        poly = [(L / 2, y0, RIDGE), (xo, y0, rtop(xo)), (xo, y0, under(xo)), (xt, y0, under(xt))]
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


SHED_DOORS_X = 10.0                     # centre of the shed's double doors


def shed():
    """Unheated storage shed across the whole north wall: 2x6 walls 7' clear, a
    7:12 gable roof with its ridge running north-south like the studio's, a
    pair of 4' doors and the studio's own door in the north gable end. The
    studio stair starts inside it along the east wall, under a shed dormer."""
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
              [O(SHED_DOORS_X - 4, SHED_DOORS_X + 4, 0, DOOR_H, "door", "+d",
                 name="Shed doors (pair of 4', 6'-8\" tall)"),
               O(21.0, 24.0, 0, DOOR_H, "door", "+b", name="Studio entry door (into the shed)")],
              level=g)
    E.append(prism("Shed north gable", "Walls-Shed",
                   [(x0, yn - w, SHED_CLEAR), (x1, yn - w, SHED_CLEAR), (xm, yn - w, ridge)],
                   (0, w, 0), level=g))
    yb = yn + SHED_OVERHANG
    oh = SHED_OVERHANG
    # west slope, full length
    xe = x0 - oh
    E.append(prism("Shed roof, west slope (7:12)", "Roof",
                   [(xe, D, under(xe)), (xm, D, ridge), (xm, D, ridge + t), (xe, D, under(xe) + t)],
                   (0, yb - D, 0)))
    # east slope: full north of the dormer, ridge-to-dormer beside it
    yc = SHED_DORMER_Y1 + w                       # outside face of the dormer's north cheek
    xe = x1 + oh
    E.append(prism("Shed roof, east slope (7:12)", "Roof",
                   [(xe, yc, under(xe)), (xm, yc, ridge), (xm, yc, ridge + t), (xe, yc, under(xe) + t)],
                   (0, yb - yc, 0)))
    xj, zj = SHED_DORMER_X, under(SHED_DORMER_X)
    E.append(prism("Shed roof, east slope beside the dormer", "Roof",
                   [(xj, D, zj), (xm, D, ridge), (xm, D, ridge + t), (xj, D, zj + t)], (0, yc - D, 0)))
    # the dormer: raised east wall, north cheek and a 2:12 roof
    E.append(box("Shed dormer east wall", "Walls-Shed", x1 - w, D, SHED_CLEAR, x1, yc,
                 shed_dormer(x1), level=g))
    E.append(prism("Shed dormer north cheek", "Walls-Shed",
                   [(xj, SHED_DORMER_Y1, zj), (x1, SHED_DORMER_Y1, SHED_CLEAR),
                    (x1, SHED_DORMER_Y1, shed_dormer(x1))], (0, w, 0), level=g))
    xd = x1 + 0.75
    E.append(prism("Shed dormer roof (2:12, metal)", "Roof",
                   [(xj, D, zj), (xd, D, shed_dormer(xd)), (xd, D, shed_dormer(xd) + t),
                    (xj, D, zj + t)], (0, yc + 0.5 - D, 0)))
    return E


def shed_dormer(x):
    """Underside of the shed dormer roof at x."""
    return SHED_DORMER_Z + SHED_DORMER_PITCH * (LENGTH - SHED_WALL - x)


def _shed_dormer_x():
    """Where the dormer roof meets the shed's east slope (both undersides)."""
    xm = (SHED_X[0] + SHED_X[1]) / 2
    # SHED_CLEAR + PITCH * (x1 - x) == SHED_DORMER_Z + DP * (x1 - w - x), solved for x
    x1, w = SHED_X[1], SHED_WALL
    d = (SHED_DORMER_Z - SHED_CLEAR - SHED_DORMER_PITCH * w) / (SHED_PITCH - SHED_DORMER_PITCH)
    return max(xm, x1 - d)


SHED_DORMER_X = _shed_dormer_x()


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
    under_d = dormer_ceiling
    sill, head = dormer_window_band()
    dormer_windows = [O(a, b, sill, head) for a, b in DORMER_WINDOWS]
    E += skin("Dormer face wall paint", "y", DORMER_Y0 + T, DORMER_Y1 - T, x_in, -1,
              RIDGE - PITCH * (x_in - L / 2), under_d(x_in), dormer_windows)
    cheek_y = ((DORMER_Y0 + T, +1), (DORMER_Y1 - T, -1))
    for y, inward in cheek_y:
        # from the main rafter line up to the ceiling, which steps at the taper
        xt = L / 2 + DORMER_TAPER
        poly = [(L / 2, RIDGE), (x_in, RIDGE - PITCH * (x_in - L / 2)), (x_in, under_d(x_in)), (xt, under_d(xt))]
        c0 = min(y, y + inward * SKIN)
        E.append(prism(f"Dormer cheek paint ({'south' if inward > 0 else 'north'})", tan,
                       [(x, c0, z) for x, z in poly], (0, SKIN, 0), level=up))

    # interior partitions in the studio, both faces
    iw = INT_WALL
    wx0, wx1 = _WX
    gs, gn = MECH_WALL, STAIR_YS
    E += skin("Stair guard wall paint (studio side)", "x", STAIR_XT, wx0, gs, -1, u, u + 3.5)
    E += skin("Stair guard wall paint (stair side)", "x", STAIR_XT, wx0, gn, +1, u, u + 3.5)
    E += skin("Stair guard (east) paint (studio side)", "x", wx1, _E, gs, -1, u, u + 3.5)
    E += skin("Stair guard (east) paint (stair side)", "x", wx1, _E, gn, +1, u, u + 3.5)
    hc = u + WET_CEIL
    E += skin("Wet room north wall paint (stair side)", "x", wx0, wx1, gn, +1, u, hc)
    E += skin("Wet room north wall paint (wet room side)", "x", wx0 + iw, wx1 - iw, gs, -1, u, hc)
    E += skin("Wet room south wall paint (studio side)", "x", wx0, wx1, _WY, -1, u, hc)
    E += skin("Wet room south wall paint (wet room side)", "x", wx0 + iw, wx1 - iw, _WY + iw, +1,
              u, hc)
    door = [O(19.5, 22.5, u, u + 7)]
    E += skin("Wet room west wall paint (studio side)", "y", _WY, gn, wx0, -1, u, hc, door)
    E += skin("Wet room west wall paint (wet room side)", "y", _WY + iw, gs, wx0 + iw, +1, u, hc,
              door)
    E += skin("Wet room east wall paint (wet room side)", "y", _WY + iw, gs, wx1 - iw, -1, u, hc)
    E += skin("Wet room east wall paint (studio side)", "y", _WY, gn, wx1, +1, u, hc)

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
    xt = L / 2 + DORMER_TAPER
    ceiling("Studio ceiling, dormer (at the ridge)", L / 2, xt, under_d, PITCH, DORMER_Y0 + T, DORMER_Y1 - T)
    ceiling("Studio ceiling, dormer", xt, x_in, under_d, DORMER_PITCH, DORMER_Y0 + T, DORMER_Y1 - T)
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
    stair = 0.0   # the studio stair starts in the shed; the ground floor is all ADU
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
        "shed_dormer": SHED_DORMER_Z,
        "dormer_width": DORMER_W,
        "dormer_pitch": f"{int(DORMER_PITCH * 12)}:12",
        "dormer_setback": DORMER_SETBACK,
        "dormer_face_low": RIDGE - PITCH * (DORMER_FACE_IN - LENGTH / 2) - FLOOR2,
        "dormer_east_height": dormer_ceiling(DORMER_FACE_IN) - FLOOR2,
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
  {s['plain_east_height']:g} ft east wall.</p>
  <p>A {s['shed']} storage shed runs the full width of the north wall, with
  {s['shed_clear']:g} ft walls and a {s['roof_pitch']} gable roof that matches the studio's, its
  ridge also running north-south. A pair of 4' doors and the studio's own 3' door open in its
  north gable end. Over the stair, a shed dormer lifts the east slope to
  {s['shed_dormer']:g} ft at the east wall, falling at 2:12, so the stair and the door at its
  landing have full headroom. The shed ridge covers the middle of the studio's north wall, so the
  studio's north light there comes from the high glass in its gable, above the shed ridge; the
  north windows at the west end and over the stair landing stay.</p>
  <p>The studio is reached through the shed. Just inside the studio door, a stair climbs south
  along the shed's east wall ({RISERS_1} risers, with a 36&quot; guard on its open side), passes
  through a door in the building's north wall at {LANDING_Z:.1f} ft, and lands in the north-east
  corner. It then turns and climbs west along the north wall ({RISERS - RISERS_1} risers) to the
  studio floor. The dormer gives headroom all the way, and the
  door at the landing is the line between the unheated shed and the studio. The stair never
  connects to the ADU. Upstairs, a 42&quot; guard runs along the open stair and landing.</p>
  <p>Under the landing and the upper flight, the ADU's mechanical room runs the full width of the
  north wall, {STAIR_W:g} ft deep. It is full height for its western 13 ft, where the water heater,
  panel and air handler sit, with low storage under the stair and landing. It has its own exterior
  door on the west wall. Wet work is in a closed room just south of the stair, directly over the
  ADU bath, so drains stack and the fume-hood duct runs straight up through the dormer roof.</p>
  <p>Below, the ADU is one living and kitchen space across the south, with the kitchen in an L
  in the south-east corner. The bedroom (west window), the bath (an interior room with an exhaust
  fan), and a laundry and pantry with an east window line up along the mechanical-room wall.</p>
</div>
<div>
  <h2>Key numbers</h2>
  <table>
    <tr><td>Footprint</td><td class="n">{s['footprint']}</td></tr>
    <tr><td>Storage shed (north side)</td><td class="n">{s['shed']}</td></tr>
    <tr><td>Shed height: walls / under ridge</td><td class="n">{s['shed_clear']:g} ft / {s['shed_ridge']:.2f} ft</td></tr>
    <tr><td>Gross area per floor</td><td class="n">{s['gross_per_floor']:,.0f} sf</td></tr>
    <tr><td>ADU (gross)</td><td class="n">{s['adu_gross']:,.0f} sf</td></tr>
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
    bedroom, so a beam in the floor carries it to the walls and the foundation. An engineer should size this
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
    should check them. The dormer rafters are full depth, with only their upper ends cut where they
    sit on the rafter pairs at the ridge, so the dormer roof is flush with the main ridge, and
    its eave is boxed in. At 2:12 it needs standing-seam metal or a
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
    <li><b>Site.</b> The studio is reached through the shed from the north, and the ADU from the
    west. Is the north side where the driveway or alley is?</li>
    <li><b>Height limit.</b> Do you know your city's ADU height cap?</li>
  </ol>
</div>
"""
