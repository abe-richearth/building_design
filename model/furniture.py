"""Furniture and instruments modelled to their real sizes."""
import math

import numpy as np

from geometry import box, cylinder_y, loft, prism

# Steinway Model S outline, in feet. u runs across the keyboard from the bass
# end (0) to the treble end; v runs from the front of the keys toward the tail.
# 4'-10" (148 cm) wide x 5'-1" (155 cm) long.
STEINWAY_S_WIDTH = 148 / 30.48
STEINWAY_S_LENGTH = 155 / 30.48
_KEYS = 0.55   # how far the keys stand proud of the case front
_S_OUTLINE = [
    (0.00, _KEYS), (0.00, 4.55),                      # straight bass-side spine
    (0.12, 4.82), (0.40, 5.00), (0.80, STEINWAY_S_LENGTH), (1.25, 5.05),  # rounded tail
    (1.62, 4.92), (1.95, 4.68), (2.30, 4.30),         # bentside, concave S-curve
    (2.75, 3.80), (3.30, 3.30), (3.90, 2.80),
    (4.40, 2.25), (4.72, 1.75), (STEINWAY_S_WIDTH, 1.30),
    (STEINWAY_S_WIDTH, _KEYS),                        # straight treble side
]


FACING = {  # pianist's forward direction, and their right hand
    "east": ((1, 0), (0, -1)),
    "south": ((0, -1), (-1, 0)),
    "west": ((-1, 0), (0, 1)),
    "north": ((0, 1), (1, 0)),
}


def steinway_s(kx, yn, z, facing="east", layer="ADU-Piano"):
    """A Steinway Model S grand standing on the floor at height z. (kx, yn) is
    the bass end of the front edge of the keys. `facing` is the way the pianist
    faces; the treble side, where the lid opens, is on the pianist's right."""
    (fx, fy), (rx, ry) = FACING[facing]

    def w(u, v, h):
        return (kx + v * fx + u * rx, yn + v * fy + u * ry, z + h)

    def lbox(name, lyr, u0, v0, h0, u1, v1, h1):
        (xa, ya, za), (xb, yb, zb) = w(u0, v0, h0), w(u1, v1, h1)
        return box(name, lyr, xa, ya, za, xb, yb, zb)

    def outline(h):
        return [w(u, v, h) for u, v in _S_OUTLINE]

    W_, K = STEINWAY_S_WIDTH, _KEYS
    out = [
        prism("Steinway Model S case (ebony)", layer, outline(1.95), (0, 0, 1.15)),
        prism("Steinway Model S lid (closed)", layer, outline(3.10), (0, 0, 0.07), plan=False),
        lbox("Steinway Model S keyboard (88 keys)", "ADU-Furniture",
             0.42, 0, 2.15, W_ - 0.42, K, 2.36),
        lbox("Steinway Model S key slip", layer, 0, 0, 1.95, W_, K, 2.15),
        lbox("Steinway Model S cheek (bass)", layer, 0, 0, 2.15, 0.42, K, 2.55),
        lbox("Steinway Model S cheek (treble)", layer, W_ - 0.42, 0, 2.15, W_, K, 2.55),
        lbox("Steinway Model S music desk", layer, 1.25, 0.95, 3.17, 3.6, 1.05, 4.05),
        lbox("Steinway Model S pedal lyre", layer, 2.1, 0.75, 0, 2.75, 0.95, 1.95),
    ]
    for nm, (u, v) in (("bass leg", (0.35, 0.85)), ("treble leg", (W_ - 0.35, 0.85)),
                       ("tail leg", (0.75, 4.6))):
        out.append(lbox(f"Steinway Model S {nm}", layer, u - 0.17, v - 0.17, 0,
                        u + 0.17, v + 0.17, 1.95))
    out.append(lbox("Piano bench (30\" x 14\")", layer, W_ / 2 - 1.25, -1.75, 0,
                    W_ / 2 + 1.25, -0.6, 1.6))
    return out


def etching_press(px, py, z, layer="Studio-Equipment"):
    """An etching press with a 30" x 60" bed travelling east-west, centred at
    (px, py) on a floor at height z."""
    py0, py1 = py - 1.25, py + 1.25        # bed edges
    return [
        box("Etching press stand", layer, px - 3.5, py0 + 0.25, z, px + 3.5, py1 - 0.25, z + 2.8),
        box("Etching press bed (30\"x60\", 7' travel)", layer, px - 3.5, py0, z + 2.95,
            px + 3.5, py1, z + 3.1),
        box("Press side frame S", layer, px - 1.0, py0 - 0.4, z, px + 1.0, py0, z + 4.6),
        box("Press side frame N", layer, px - 1.0, py1, z, px + 1.0, py1 + 0.4, z + 4.6),
        cylinder_y("Press top roller", layer, px, z + 3.75, 0.55, py0, py1),
        cylinder_y("Press star wheel", layer, px, z + 3.75, 1.6, py1 + 0.4, py1 + 0.55, sides=6),
    ]


# ---- a person for scale ------------------------------------------------------

def person(cx, cy, z, facing="west", height=5.75, layer="Scale-Figure", reach=True):
    """A standing figure for scale, about 5'-9", built as smooth lofted solids
    (torso with neck and head, arms, legs, hands, feet) with natural adult
    proportions. With `reach`, the right hand rests on a surface about 37" high
    in front of the figure (the press bed); otherwise both arms hang."""
    k = height / 5.75                     # scale from the 69" base figure
    fx, fy = {"west": (-1, 0), "east": (1, 0), "south": (0, -1), "north": (0, 1)}[facing]
    rx, ry = -fy, fx                      # the figure's right, as a world direction
    N = 20                                # points per ring
    E = []

    def P(f, s, h):
        """forward / right / up, in inches, to world feet."""
        return (cx + k * (f * fx + s * rx) / 12, cy + k * (f * fy + s * ry) / 12, z + k * h / 12)

    def ang(i):
        return 2 * math.pi * i / N

    # --- torso, neck and head: horizontal ellipses (height, half-width, half-depth, forward)
    body = [(30.0, 1.5, 1.2, -0.2), (30.6, 4.2, 3.0, -0.3), (32.0, 6.3, 4.0, -0.4),
            (34.5, 6.8, 4.3, -0.3), (37.0, 6.5, 4.1, 0.0), (39.5, 5.9, 3.8, 0.2),
            (42.0, 6.0, 3.9, 0.4), (45.0, 6.5, 4.3, 0.5), (48.0, 6.9, 4.6, 0.6),
            (51.0, 7.1, 4.6, 0.5), (53.5, 7.3, 4.3, 0.2), (55.3, 6.9, 3.8, -0.1),
            (56.6, 5.0, 3.1, 0.0), (57.6, 2.5, 2.4, 0.3), (59.5, 2.3, 2.3, 0.6),
            (60.6, 2.3, 2.6, 1.1), (61.4, 2.4, 3.0, 1.5), (62.4, 2.7, 3.4, 1.3),
            (63.6, 2.95, 3.75, 1.1), (65.0, 3.05, 3.9, 1.0), (66.4, 2.95, 3.8, 0.9),
            (67.5, 2.6, 3.4, 0.8), (68.4, 1.8, 2.5, 0.7), (68.9, 0.6, 0.8, 0.7)]
    rings = [[P(f + b * math.sin(ang(i)), a * math.cos(ang(i)), h) for i in range(N)]
             for h, a, b, f in body]
    E.append(loft("Figure body and head", layer, rings))

    def tube(name, path, radii, flat=1.0, up=(0, 0, 1)):
        """Smooth limb along a path of (f, s, h) points with matching radii,
        rounded at both ends. `flat` < 1 squashes the section across `up`."""
        pts = [np.array(p, float) for p in path]
        rings = []
        ref = np.array(up, float)
        for j, (c, r) in enumerate(zip(pts, radii)):
            t = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)])
            t /= np.linalg.norm(t)
            u = ref - np.dot(ref, t) * t
            if np.linalg.norm(u) < 1e-6:
                u = np.cross(t, [0, 1.0, 0])
            u /= np.linalg.norm(u)
            w = np.cross(t, u)
            rings.append([P(*(c + r * (math.cos(ang(i)) * w + flat * math.sin(ang(i)) * u)))
                          for i in range(N)])
        E.append(loft(name, layer, rings))

    def rounded(path, radii, cap=0.6):
        """Add short tapered ends so a tube closes with a dome."""
        a, b = np.array(path[0], float), np.array(path[1], float)
        y, x = np.array(path[-1], float), np.array(path[-2], float)
        da = (a - b) / np.linalg.norm(a - b)
        dy = (y - x) / np.linalg.norm(y - x)
        p = ([tuple(a + da * radii[0] * cap), tuple(a + da * radii[0] * cap * 0.55)] + list(path)
             + [tuple(y + dy * radii[-1] * cap * 0.55), tuple(y + dy * radii[-1] * cap)])
        r = [radii[0] * 0.25, radii[0] * 0.8] + list(radii) + [radii[-1] * 0.8, radii[-1] * 0.25]
        return p, r

    for side, sg in (("left", -1), ("right", 1)):
        # leg: ankle, calf, knee, thigh, hip
        tube(f"Figure {side} leg", *rounded(
            [(0.0, sg * 4.3, 3.2), (0.1, sg * 4.2, 6.5), (0.6, sg * 4.1, 12.5), (0.5, sg * 4.0, 19.5),
             (0.4, sg * 3.9, 25.0), (0.1, sg * 3.8, 31.0), (-0.3, sg * 3.6, 35.0)],
            [1.25, 1.6, 2.3, 2.1, 3.0, 3.5, 3.4]))
        # foot: heel to toes, a flattened section
        tube(f"Figure {side} foot", *rounded(
            [(-2.0, sg * 4.4, 1.6), (0.5, sg * 4.4, 2.0), (3.5, sg * 4.5, 1.7), (6.5, sg * 4.6, 1.2),
             (8.8, sg * 4.6, 0.8)],
            [1.4, 1.7, 1.9, 1.9, 1.4], cap=0.5), flat=0.55, up=(0, 0, 1))

        sh = (-0.2, sg * 7.3, 55.0)
        if reach and sg > 0:
            el, wr = (3.4, sg * 9.0, 44.8), (9.0, sg * 6.2, 38.9)
            tube(f"Figure {side} arm", *rounded([sh, (1.6, sg * 8.3, 50.0), el, (6.2, sg * 7.6, 41.8), wr],
                                               [2.2, 1.9, 1.6, 1.4, 1.05]))
            # hand flat on the bed, fingers forward
            tube(f"Figure {side} hand", *rounded([(9.6, sg * 6.1, 38.2), (12.0, sg * 6.0, 37.75),
                                                   (14.6, sg * 5.9, 37.65)], [1.4, 1.65, 1.3], cap=0.45),
                 flat=0.38, up=(0, 0, 1))
        else:
            el, wr = (0.6, sg * 8.3, 44.0), (1.6, sg * 8.0, 34.2)
            tube(f"Figure {side} arm", *rounded([sh, (0.2, sg * 8.0, 49.5), el, (1.1, sg * 8.2, 39.0), wr],
                                               [2.2, 1.9, 1.6, 1.4, 1.05]))
            # hanging hand, palm toward the thigh
            tube(f"Figure {side} hand", *rounded([(1.8, sg * 7.9, 33.4), (2.0, sg * 7.8, 30.8),
                                                   (1.8, sg * 7.6, 28.0)], [1.4, 1.65, 1.3], cap=0.45),
                 flat=0.38, up=(0, 1, 0))
    # nose and ears
    tube("Figure nose", [(4.3, 0, 64.6), (5.0, 0, 64.0), (5.4, 0, 63.4)], [0.45, 0.4, 0.3])
    for side, sg in (("left", -1), ("right", 1)):
        tube(f"Figure {side} ear", [(0.7, sg * 2.9, 66.0), (0.6, sg * 3.1, 64.9), (0.8, sg * 2.9, 63.7)],
             [0.35, 0.55, 0.35], flat=0.45, up=(0, 1, 0))
    return E
