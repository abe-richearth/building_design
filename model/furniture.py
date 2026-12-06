"""Furniture and instruments modelled to their real sizes."""
from geometry import box, cylinder_y, prism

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
