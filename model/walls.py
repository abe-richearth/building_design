"""Exterior wall assembly: double-stud wall, dense-pack cellulose.

Layers are listed outside to inside as (layer name, thickness in feet).
The two stud rows sit inside the cellulose layer; cellulose fills the
stud bays and the gap between the rows, so it is one continuous 8" blanket.
"""
from geometry import box, prism, wall

IN = 1 / 12

SHEATHING = 0.5 * IN       # 1/2" plywood / OSB, taped as the air barrier
OUTER_STUDS = 3.5 * IN     # 2x4 row, bearing (carries floor and roof)
GAP = 1.0 * IN             # thermal break between rows
INNER_STUDS = 3.5 * IN     # 2x4 row, non-bearing, carries services
DRYWALL = 0.5 * IN

CORE = OUTER_STUDS + GAP + INNER_STUDS          # 8" double-stud / cellulose depth
THICKNESS = SHEATHING + CORE + DRYWALL          # 9" overall (siding not modelled)

STUD_W = 1.5 * IN          # face width of a 2x stud
SPACING = 2.0              # 24" on centre
PLATE = 1.5 * IN

# offsets from the exterior face: (layer, start, end)
LAYERS = [
    ("Walls-Ext-Sheathing", 0.0, SHEATHING),
    ("Walls-Ext-Cellulose", SHEATHING, SHEATHING + CORE),
    ("Walls-Ext-Drywall", SHEATHING + CORE, THICKNESS),
]
ROWS = [
    ("outer", SHEATHING, SHEATHING + OUTER_STUDS),
    ("inner", SHEATHING + OUTER_STUDS + GAP, SHEATHING + CORE),
]

ASSEMBLY_TABLE = [
    # layer, thickness (in), approx R
    ("Siding on 3/4\" rainscreen battens (not modelled)", None, None),
    ("1/2\" plywood sheathing, taped seams (air barrier)", 0.5, 0.6),
    ("2x4 outer stud row, 24\" o.c., bearing", 3.5, None),
    ("1\" gap between rows (thermal break)", 1.0, None),
    ("2x4 inner stud row, 24\" o.c., services", 3.5, None),
    ("Dense-pack cellulose filling all 8\" (about R-3.6/in)", 8.0, 28.8),
    ("1/2\" drywall, latex paint (vapour retarder)", 0.5, 0.45),
]


class Side:
    """One exterior wall: which axis it runs along, where its outside face is,
    and which way is inward (+1 or -1)."""

    def __init__(self, name, axis, face, inward, length, openings, start=0.0, through=None):
        self.name, self.axis, self.face, self.inward = name, axis, face, inward
        self.length, self.openings, self.start = length, openings, start
        self.through = axis == "x" if through is None else through

    def across(self, o0, o1):
        a, b = self.face + self.inward * o0, self.face + self.inward * o1
        return min(a, b), max(a, b)

    def extent(self, o0, o1):
        """By default x-walls run through the corners and y-walls stop against
        them; `through` overrides that (a dormer face wall runs through)."""
        o = o0 if self.through else o1
        return self.start + o, self.start + self.length - o


class Gable:
    """The triangle of exterior wall above the plate at one end of the ridge.

    `axis` is the direction the gable wall runs: "y" for an east/west gable
    (ridge east-west), "x" for a north/south gable (ridge north-south).
    `span` is the wall's length along that axis, and `windows` are
    (start, end, sill, head) rectangles cut out of the triangle, with an
    optional fifth item "door" for a door that runs up from the wall below."""

    def __init__(self, name, axis, face, inward, span, plate, ridge, windows=()):
        self.name, self.axis, self.face, self.inward = name, axis, face, inward
        self.span, self.plate, self.ridge, self.windows = span, plate, ridge, list(windows)

    def top(self, a):
        """Height of the roof line above the wall at position a."""
        half = self.span / 2
        return self.plate + (self.ridge - self.plate) * (1 - abs(a - half) / half)

    def pieces(self):
        """Triangle minus windows, as convex (a, z) polygons in vertical strips."""
        cuts = {0.0, self.span, self.span / 2}
        for a, b, *_ in self.windows:
            cuts |= {a, b}
        cuts = sorted(cuts)
        polys = []
        for a, b in zip(cuts, cuts[1:]):
            win = next((w for w in self.windows if w[0] <= a and b <= w[1]), None)
            ta, tb = self.top(a), self.top(b)
            if win is None:
                polys.append([(a, self.plate), (b, self.plate), (b, tb), (a, ta)])
                continue
            sill, head = win[2], win[3]
            assert head < min(ta, tb), f"{self.name}: window head above the roof line"
            if sill > self.plate:
                polys.append([(a, self.plate), (b, self.plate), (b, sill), (a, sill)])
            polys.append([(a, head), (b, head), (b, tb), (a, ta)])
        out = []
        for poly in polys:   # drop repeated corners where the roof meets the plate
            clean = [p for i, p in enumerate(poly) if p != poly[i - 1]]
            if len(clean) >= 3:
                out.append(clean)
        return out


class Cheek:
    """Triangular side wall of a shed dormer. It runs east-west (along x) with
    its outside face at y = `face`. Its bottom edge follows the underside of
    the main roof and its top edge the underside of the dormer roof; both
    lines start at the apex (x, z) and fall toward `x_end` at their pitches."""

    def __init__(self, name, face, inward, apex, x_end, pitch_low, pitch_high, high_offset=0.0):
        self.name, self.face, self.inward = name, face, inward
        self.apex, self.x_end = apex, x_end
        self.pitch_low, self.pitch_high = pitch_low, pitch_high
        self.high_offset = high_offset      # top line starts this far above the apex

    def low(self, x):
        return self.apex[1] - self.pitch_low * abs(x - self.apex[0])

    def high(self, x):
        return self.apex[1] + self.high_offset - self.pitch_high * abs(x - self.apex[0])

    def polygon(self):
        xa, za = self.apex
        xe = self.x_end
        pts = [(xa, za), (xe, self.low(xe)), (xe, self.high(xe))]
        return pts + [(xa, self.high(xa))] if self.high_offset > 1e-9 else pts

    def build(self):
        out = []
        for layer, o0, o1 in LAYERS:
            c0 = min(self.face + self.inward * o0, self.face + self.inward * o1)
            out.append(prism(f"{self.name} {layer.split('-')[-1].lower()}", layer,
                             [(x, c0, z) for x, z in self.polygon()], (0, o1 - o0, 0)))
        # studs at 24" o.c. in both rows, cut to the two roof lines
        xa, xe = sorted((self.apex[0], self.x_end))
        for row, o0, o1 in ROWS:
            c0, c1 = sorted((self.face + self.inward * o0, self.face + self.inward * o1))
            x = xa + SPACING
            while x + STUD_W <= xe:
                near, far = (x, x + STUD_W) if self.x_end > self.apex[0] else (x + STUD_W, x)
                zb, zt = self.low(near), self.high(far)
                if zt - zb > 0.25:
                    out.append(box(f"{self.name} {row} stud", "Walls-Ext-Framing",
                                   x, c0 + 0.002, zb, x + STUD_W, c1 - 0.002, zt))
                x += SPACING
        return out


def build_walls(sides, z0, z1, storeys, gables=()):
    out = []
    for sd in sides:
        band = sd.across(0, THICKNESS)
        for layer, o0, o1 in LAYERS:
            a0, a1 = sd.extent(o0, o1)
            c0, c1 = sd.across(o0, o1)
            out += wall(f"{sd.name} {layer.split('-')[-1].lower()}", layer, sd.axis,
                        a0, a1, c0, c1, z0, z1, sd.openings,
                        infill=layer == "Walls-Ext-Cellulose", band=band)
        out += framing(sd, storeys)
    for g in gables:
        for layer, o0, o1 in LAYERS:
            c0 = min(g.face + g.inward * o0, g.face + g.inward * o1)
            t = o1 - o0
            for i, poly in enumerate(g.pieces()):
                if g.axis == "y":
                    pts, vec = [(c0, a, z) for a, z in poly], (t, 0, 0)
                else:
                    pts, vec = [(a, c0, z) for a, z in poly], (0, t, 0)
                out.append(prism(f"{g.name} {layer.split('-')[-1].lower()} {i}", layer, pts, vec))
        c_mid = g.face + g.inward * THICKNESS / 2
        for i, (a, b, sill, head, *kind) in enumerate(g.windows):
            door = kind == ["door"]
            nm, lyr, h = (f"{g.name} door top {i + 1}", "Doors", 0.075) if door else \
                         (f"{g.name} window {i + 1}", "Glazing", 0.03)
            if g.axis == "y":
                out.append(box(nm, lyr, c_mid - h, a, sill, c_mid + h, b, head))
            else:
                out.append(box(nm, lyr, a, c_mid - h, sill, b, c_mid + h, head))
    return out


def framing(sd, storeys):
    """Studs, plates, kings, cripples and headers for both rows of one wall.
    `storeys` is a list of (bottom, top) z for each platform-framed storey."""
    E = []
    eps = 0.002   # keep studs a hair inside the cellulose so faces don't coincide

    def blk(name, a0, a1, c0, c1, zz0, zz1):
        if a1 - a0 <= 1e-6 or zz1 - zz0 <= 1e-6:
            return
        if sd.axis == "x":
            E.append(box(name, "Walls-Ext-Framing", a0, c0 + eps, zz0, a1, c1 - eps, zz1))
        else:
            E.append(box(name, "Walls-Ext-Framing", c0 + eps, a0, zz0, c1 - eps, a1, zz1))

    for row, o0, o1 in ROWS:
        a_start, a_end = sd.extent(o0, o1)
        c0, c1 = sd.across(o0, o1)
        tag = f"{sd.name} {row}"
        for zb, zt in storeys:
            ops = [o for o in sd.openings if o.sill < zt and o.head > zb]
            s0, s1 = zb + PLATE, zt - 2 * PLATE     # stud bottom / top
            # plates (bottom plate is cut out at door openings)
            cursor = a_start
            for o in sorted(ops, key=lambda o: o.a):
                if o.sill <= zb + 0.01:
                    blk(f"{tag} bottom plate", cursor, o.a, c0, c1, zb, s0)
                    cursor = o.b
            blk(f"{tag} bottom plate", cursor, a_end, c0, c1, zb, s0)
            # top plates stop at an opening that runs up through them (e.g. a door
            # landing partway up a stair, whose head is in the storey above)
            cursor = a_start
            for o in sorted((o for o in ops if o.head > s1), key=lambda o: o.a):
                blk(f"{tag} double top plate", cursor, o.a, c0, c1, s1, zt)
                cursor = o.b
            blk(f"{tag} double top plate", cursor, a_end, c0, c1, s1, zt)

            # common studs at 24" o.c., plus an end stud
            positions = [a_start + i * SPACING for i in range(int((a_end - a_start) / SPACING) + 1)]
            if a_end - STUD_W - positions[-1] > STUD_W:
                positions.append(a_end - STUD_W)
            for p in positions:
                p = min(p, a_end - STUD_W)
                hit = [o for o in ops if p + STUD_W > o.a - STUD_W and p < o.b + STUD_W]
                if not hit:
                    blk(f"{tag} stud", p, p + STUD_W, c0, c1, s0, s1)
                    continue
                o = hit[0]
                if p + STUD_W <= o.a or p >= o.b:
                    continue   # falls on a king stud
                hdr = min(o.head + 0.75, s1)
                if o.sill > s0:
                    blk(f"{tag} cripple", p, p + STUD_W, c0, c1, s0, o.sill - PLATE)
                blk(f"{tag} cripple", p, p + STUD_W, c0, c1, hdr, s1)

            for o in ops:
                blk(f"{tag} king stud", o.a - STUD_W, o.a, c0, c1, s0, s1)
                blk(f"{tag} king stud", o.b, o.b + STUD_W, c0, c1, s0, s1)
                if o.head < s1:
                    blk(f"{tag} header", o.a, o.b, c0, c1, o.head, min(o.head + 0.75, s1))
                if o.sill > s0:
                    blk(f"{tag} sill", o.a, o.b, c0, c1, o.sill - PLATE, o.sill)
        # rim board at each floor line, in the bearing (outer) row
        for (zb, zt), (nb, _) in zip(storeys, storeys[1:]):
            if row == "outer" and nb > zt:
                cursor = a_start
                for o in sorted((o for o in sd.openings if o.sill < nb and o.head > zt),
                                key=lambda o: o.a):
                    blk(f"{tag} rim board", cursor, o.a, c0, c1, zt, nb)
                    cursor = o.b
                blk(f"{tag} rim board", cursor, a_end, c0, c1, zt, nb)
    return E


def assembly_html():
    rows = "".join(
        f"<tr><td>{layer}</td><td class='n'>{'' if t is None else f'{t:g}&quot;'}</td>"
        f"<td class='n'>{'' if r is None else f'R-{r:g}'}</td></tr>"
        for layer, t, r in ASSEMBLY_TABLE)
    r_total = sum(r for _, _, r in ASSEMBLY_TABLE if r)
    return f"""
<div class="wide">
  <h2>Exterior wall: 8&quot; double-stud, dense-pack cellulose</h2>
  <p>Two rows of 2x4 studs at 24&quot; on centre with a 1&quot; gap between them make an 8&quot;
  cavity filled with dense-pack cellulose. The gap means no stud runs from inside to outside,
  so the only thermal bridges are the plates, headers and rim. The outer row carries the floor and roof;
  the inner row is non-bearing and holds wiring and plumbing without breaching the air barrier.
  Overall thickness is 9&quot; plus siding.</p>
  <table><tr><th>Layer, outside to inside</th><th style="text-align:right">Thickness</th>
  <th style="text-align:right">Approx. R</th></tr>{rows}
  <tr><td><b>Centre-of-wall, nominal</b></td><td class="n">9&quot;</td><td class="n"><b>about R-{r_total:.0f}</b></td></tr></table>
  <p>Whole-wall R after framing losses is closer to R-26. In cold or mixed climates, use a
  vapour-open sheathing or a ventilated rainscreen so the sheathing can dry; I can tune this
  once we know the climate zone.</p>
</div>"""
