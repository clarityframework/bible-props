"""Set out the unfolded wall in metres. X goes left to right; Z goes up."""

from dataclasses import dataclass
import numpy as np
from math import pi, sin, cos, ceil
from shapely import Polygon, box, union_all, voronoi_polygons, MultiPoint, STRtree

# typical coursed length, lift, half joint, normal corner radius, principal tone and joint tone (sRGB)
stone = {
    "basalt_rubble": (0.327, 0.218, 0.011, 0.051, (76, 78, 79), (144, 124, 94)),
    "limestone_rubble": (0.355, 0.213, 0.012, 0.041, (190, 171, 136), (142, 113, 79)),
    "drafted_ashlar": (0.806, 0.389, 0.0023, 0.008, (212, 189, 146), (135, 116, 85)),
    "mud_brick": (0.375, 0.148, 0.0065, 0.019, (181, 128, 78), (151, 104, 63)),
    "fired_brick": (0.305, 0.081, 0.005, 0.0065, (155, 86, 58), (179, 143, 108)),
    "medieval_fieldstone": (0.367, 0.174, 0.009, 0.023, (132, 129, 111), (168, 156, 130)),
}
kinds = list(stone)


@dataclass
class Wall:
    kind: str = "basalt_rubble"
    w: float = 4.0
    h: float = 2.6
    thick: float = 0.6
    door: float = 0
    window: float = 0
    arch: bool = False
    age: float = 0.6
    seed: int = 5
    finish: str = "bare"
    lod: str = "near"

    def __post_init__(self):
        if (
            self.kind not in stone
            or self.finish not in ["bare", "lime", "earth"]
            or self.lod not in ["near", "far"]
        ):
            raise ValueError("kind, finish or lod")
        if self.door and self.window:
            raise ValueError("one opening per panel")
        self.span = self.door or self.window
        self.r = self.span / 2
        self.mid = self.w / 2
        self.l, self.u = self.mid - self.r, self.mid + self.r
        self.bed = min(0.28, max(0.17, self.span * 0.23))
        self.sill = 0.9 if self.window else 0.0
        self.spring = (
            min(1.64 if self.window else 1.81, self.h - self.r - self.bed - 0.06)
            if self.arch
            else min(1.82 if self.window else 1.96, self.h - 0.371)
        )
        if not (
            1.3 <= self.w <= 8
            and 1 <= self.h <= 4.5
            and 0.2 <= self.thick <= 1.2
            and 0 <= self.age <= 1
            and self.seed >= 0
        ):
            raise ValueError("outside design range")
        if self.arch and not self.span:
            raise ValueError("arch needs a door or window")
        if self.span and not (
            0.34 <= self.span <= 1.6 and self.l >= 0.72 and self.spring >= (1.28 if self.window else 1.54)
        ):
            raise ValueError("opening needs two piers and space above")

    @property
    def index(self):
        return kinds.index(self.kind)


def chunks(g):
    if g.is_empty:
        return
    if g.geom_type == "Polygon":
        yield g
    elif hasattr(g, "geoms"):
        for a in g.geoms:
            yield from chunks(a)


def circle(cx, z, r, aa):
    return [(cx + r * cos(a), z + r * sin(a)) for a in aa]


def outline(c, n=24):
    if not c.span:
        return Polygon()
    head = (
        circle(c.mid, c.spring, c.r, np.linspace(0, pi, n + 1))
        if c.arch
        else [(c.u, c.spring), (c.l, c.spring)]
    )
    return Polygon([(c.l, c.sill), (c.u, c.sill), *head])


def layout(c):
    rng = np.random.default_rng(c.seed)
    rand = rng.uniform
    w, h, t = c.w, c.h, c.thick
    length, lift, gap, radius, *_ = stone[c.kind]
    i = c.index
    loose = i in (0, 1, 5)
    cells = []
    fixed = []

    def add(p, role, regular=False):
        for g in chunks(p):
            if g.area < 0.0009:
                continue
            if g.interiors:
                raise ValueError("uncut aperture")
            joint = gap * rand(0.76, 1.12)
            r = radius * rand(0.48, 1.96)
            if regular:
                r = min(0.011, r)
                joint = min(0.005, joint)
            if loose and not regular:
                joint *= rand(0.86, 1.34)
            # Round corners by opening the outline, retaining mortar at every contact.
            for trial in [r, r * 0.25, 0]:
                inset = g.buffer(-joint - trial, join_style="mitre")
                if inset.area > g.area * 0.048:
                    break
            grown = inset.buffer(trial, quad_segs=2) if trial else inset
            for shaped in chunks(grown.intersection(g.buffer(-joint * 0.85))):
                if shaped.area < 0.00052 or shaped.interiors:
                    continue
                cells.append((shaped, role))
        if role not in ("field", "pin"):
            fixed.append(p)

    # Bed and lintel shoulder project into both piers. Blocks continue around each outer arris.
    if c.span:
        x0, x1, s, b = c.l, c.u, c.spring, c.bed
        if c.arch:
            n = 2 * int(max(3, round(pi * (c.r + b / 2) / (0.23 if i != 4 else 0.107) / 2))) + 1
            for j in range(n):
                angles = np.linspace(j * pi / n, (j + 1) * pi / n, 5)
                add(
                    Polygon(circle(c.mid, s, c.r, angles) + circle(c.mid, s, c.r + b, angles[::-1])),
                    "key" if 2 * j == n - 1 else "wedge",
                    True,
                )
        else:
            add(box(x0 - b, s, x1 + b, s + 0.221), "lintel", True)
        if c.window:
            add(box(x0 - b, 0.75, x1 + b, 0.90), "sill", True)
        base = c.sill
        rows = round((s - base) / max(0.134, lift))
        zz = np.linspace(base, s, max(2, rows) + 1)
        for j, (a, z) in enumerate(zip(zz, zz[1:])):
            for side, x in enumerate([x0, x1]):
                d = b if j % 2 else min(b + 0.12, c.l * 0.49)
                add(box(x - d if not side else x, a, x if not side else x + d, z), "jamb", True)
        fixed.append(outline(c, n * 4 if c.arch else 1))
    n = max(3, round(h / lift))
    rise = (np.arange(n + 1) / n) ** (0.82 if loose else 0.75 if i == 2 else 0.921)
    rise[1:-1] += rand(-0.095, 0.095, n - 1) / n
    for j, (a, b) in enumerate(zip(rise * h, rise[1:] * h)):
        for end in (0, 1):
            # Alternate long faces with long returns. Extra joints lie on the end of the panel.
            header = (end + j) % 2
            extent = min(length * (0.64 if header else 1.21), c.l * 0.427) * rand(0.935, 1.06)
            lap = t * (0.75 if header else 0.295) * rand(0.91, 1.047)

            def interval(left, right):
                return box(left if not end else w - right, a, right if not end else w - left, b)

            add(interval(-lap, extent), "quoin", i == 5)
            add(interval(-t, -lap), "return", i == 5)
    available = box(0, 0, w, h).difference(union_all(fixed))
    # Fieldstone is set in uneven lifts, with a stagger, then given individual Voronoi beds.
    if loose:
        asp = (1.25, 1.32, 1, 1, 1, 1.91)[i]
        points = []
        for j, (z, up) in enumerate(zip(rise * h, rise[1:] * h)):
            pitch = length * (1.24 - 0.42 * z / h)
            x = rand(0.17, 0.8) * pitch
            while x < w:
                points.append((x / asp, z + rand(0.207, 0.806) * (up - z)))
                x += pitch * rand(0.61, 1.39)
        from shapely.affinity import scale

        for g in voronoi_polygons(MultiPoint(points), extend_to=box(0, 0, w, h)).geoms:
            add(scale(g, xfact=asp, yfact=1, origin=(0, 0)).intersection(available), "field")
    else:
        old = []
        for j, (z, up) in enumerate(zip(rise * h, rise[1:] * h)):
            x = length * (0.5 if j % 2 else 1.0)
            xx = [0]
            while x < w - 0.17 * length:
                if old:
                    q = min(old, key=lambda e: abs(x - e))
                    if abs(q - x) < length * 0.2:
                        x = q + (0.25 if x >= q else -0.25) * length
                xx.append(x)
                x += length * rand(*((0.68, 1.33) if i == 2 else (0.952, 1.046)))
            if i == 2:
                # Avoid narrow shards beside a quoin or jamb when bond and frame meet.
                centres = [p.bounds for p, m in cells if m in ("quoin", "jamb", "lintel", "sill")]
                limits = [
                    q
                    for a, y, b, u in centres
                    if min(u, up) - max(y, z) > 0.028
                    for q in [a, b]
                    if 0 < q < w
                ]
                xx = [a for a in xx if a == 0 or not any(abs(a - q) < 0.206 for q in limits)]
            old = xx[1:]
            for a, b in zip(xx, xx[1:] + [w]):
                add(box(a, z, b, up).intersection(available), "field")
    if loose:
        # Pin the widest interstices with smaller fragments. The minimum distance is to real stone.
        from PIL import Image, ImageDraw
        from scipy.ndimage import distance_transform_edt, maximum_filter

        ppm = 208
        mask = Image.new("L", (round(w * ppm) + 1, round(h * ppm) + 1))
        draw = ImageDraw.Draw(mask)
        hole = outline(c, 72)
        for g in [a for a, _ in cells] + ([hole] if c.span else []):
            draw.polygon([(round(x * ppm), round(z * ppm)) for x, z in g.exterior.coords], fill=1)
        draw.rectangle((0, 0, mask.width - 1, mask.height - 1), outline=1)
        d = distance_transform_edt(1 - np.asarray(mask)) / ppm
        y, x = np.where((d == maximum_filter(d, size=13)) & (d > 0.0185))
        tree = STRtree([a for a, _ in cells])
        pins = []
        for k in np.argsort(-d[y, x]):
            cx, cz = x[k] / ppm, y[k] / ppm
            base = min(0.064, d[y[k], x[k]] * 0.85)
            a = rand(0, pi)

            def pts():
                for an in a + np.linspace(0, 2 * pi, int(rand(6, 10)), endpoint=False):
                    u, v = cos(an) * rand(0.9, 1.27) * base, sin(an) * rand(0.59, 0.94) * base
                    yield cx + u * cos(a) - v * sin(a), cz + u * sin(a) + v * cos(a)

            p = Polygon(pts()).convex_hull
            if p.area < 0.0004 or not box(0, 0, w, h).contains(p) or p.distance(hole) < 0.004:
                continue
            if len(tree.query(p, predicate="dwithin", distance=0.003)) or any(
                p.distance(q) < 0.004 for q in pins
            ):
                continue
            pins.append(p)
            cells.append((p, "pin"))
    return cells
