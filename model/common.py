"""Things every scheme shares: layer names and colours, area take-offs."""

LAYERS = {
    # name: (rgb, opacity)
    "Site":              ((0.62, 0.68, 0.56), 1.0),
    "Slab":              ((0.62, 0.62, 0.60), 1.0),
    "Walls-Ext-Sheathing": ((0.93, 0.92, 0.89), 1.0),
    "Walls-Ext-Cellulose": ((0.72, 0.70, 0.66), 1.0),
    "Walls-Ext-Framing":   ((0.86, 0.72, 0.50), 1.0),
    "Walls-Ext-Drywall":   ((0.98, 0.98, 0.97), 1.0),
    "Walls-Interior":    ((0.97, 0.97, 0.95), 1.0),
    "Walls-Shed":        ((0.80, 0.77, 0.70), 1.0),   # unheated 2x6 shed walls with siding
    "Finish-Studio-Walls":   ((0.82, 0.71, 0.55), 1.0),   # tan paint
    "Finish-Studio-Ceiling": ((0.98, 0.98, 0.97), 1.0),   # white paint
    "Floors":            ((0.78, 0.66, 0.50), 1.0),
    "Roof":              ((0.33, 0.35, 0.38), 1.0),
    "Exposed-Framing":   ((0.70, 0.52, 0.33), 1.0),   # rafters and collar ties left visible
    "Scale-Figure":      ((0.80, 0.42, 0.32), 1.0),   # 5'-9" person for scale
    "Roof-Framing-Concealed": ((0.86, 0.72, 0.50), 1.0),   # dormer rafters, hidden above the ceiling
    "Glazing":           ((0.55, 0.75, 0.88), 0.35),
    "Doors":             ((0.55, 0.40, 0.28), 1.0),
    "Stair":             ((0.70, 0.56, 0.40), 1.0),
    "Studio-Equipment":  ((0.20, 0.32, 0.45), 1.0),
    "Studio-Zones":      ((0.95, 0.55, 0.20), 0.30),
    "ADU-Furniture":     ((0.62, 0.70, 0.62), 1.0),
    "ADU-Piano":         ((0.07, 0.07, 0.08), 1.0),
}


def room_area(rect, subtract):
    a = (rect[2] - rect[0]) * (rect[3] - rect[1])
    for r in subtract:
        a -= (r[2] - r[0]) * (r[3] - r[1])
    return a


def rooms_html(rooms, floor_names):
    rows = "".join(
        f"<tr><td>{floor_names[lvl]}</td><td>{name}</td>"
        f"<td class='n'>{room_area(r, sub):,.0f} sf</td></tr>"
        for lvl, name, r, sub in rooms)
    return (f"<div><h2>Rooms (net)</h2><table><tr><th>Floor</th><th>Room</th>"
            f"<th style='text-align:right'>Area</th></tr>{rows}</table></div>")


def viewer_settings(length, depth, presets, inside, inside_label, inside_cut):
    """Camera and section presets for the browser viewer. Three.js is y-up, so
    a model point (x, y, z) sits at (x, z, -y)."""
    cx, cz = length / 2, -depth / 2
    s = max(length, depth) / 36   # framing was tuned on the 36' scheme
    return {
        "center": [cx, 0, cz],
        "presets": presets,
        "inLabel": inside_label,
        "inCut": inside_cut,
        "cams": {
            "sw": {"pos": [cx - 52 * s, 30 * s, cz + 52 * s], "tgt": [cx, 9, cz]},
            "ne": {"pos": [cx + 54 * s, 34 * s, cz - 54 * s], "tgt": [cx, 9, cz]},
            "top": {"pos": [cx + 0.01, 85 * s, cz], "tgt": [cx, 0, cz]},
            "in": inside,
        },
    }
