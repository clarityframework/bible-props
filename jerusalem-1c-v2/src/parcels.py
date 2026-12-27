"""Linked masonry terraces. All four sides of a parcel use shared survey points."""

from relief import *
from district import LIME, TEAL, RUSSET
import shapely as shp
from shapely import Polygon, LineString, box
import csv


def walled():
    return Polygon(np.vstack([WALL, [140, 215], corners[3][:2], SECOND[::-1], FIRST[:3][::-1]])).buffer(0)


def buildable():
    a = walled().buffer(-3.6)
    t = Polygon(V(corners)[:, :2]).buffer(2.7)
    edge = LineString([tick(-58)[:2], tick(599)[:2]]).buffer(5.8)
    shops = LineString([tick(71)[:2], tick(207)[:2]]).buffer(14.1, cap_style="flat")
    # Open three small trading courts along the rising street.
    landings = [
        Polygon([tick(x, y)[:2] for x, y in [(a, 4), (a, 25), (b, 25), (b, 4)]])
        for a, b in ((239, 270), (362, 408), (496, 519))
    ]
    lots = [
        *landings,
        t,
        edge,
        shops,
        LineString(FIRST).buffer(3.4),
        box(-777, -239, -671, -59),
        box(-237, 208, -146, 273),
        box(-275, -73, -137, -57),
        box(-200, -253, -137, -233),
        box(-161, -298, 165, -249),
        box(-268, -870, -204, -809),
    ]
    for loc, (p, w, d) in PADS.items():
        if loc not in ("gate", "camp"):
            w, d = {"lane": (18.8, 37.9), "court": (26.1, 25.5)}[loc]
        lots.append(box(p[0] - w - 1.4, p[1] - d - 1.4, p[0] + w + 1.4, p[1] + d + 1.4))
    return a - shp.union_all(lots)


def streets(u, v):
    # A pair of broad shears gives each neighbourhood its own axis. Keep
    # the first frontages parallel to the surveyed climb out of the valley.
    v = v + 10.4 * sin(u / 47) + 9.1 * sin(u / 91) + 2.4 * sin(u / 18)
    x = u + (9.3 * sin(v / 65) + 3.5 * sin(v / 34 + 1.21) + 8 * sin(v / 118)) * ease((abs(u) - 9) / 195)
    return np.stack((x, v), axis=-1) @ yaw(twist)[:2, :2] + ORIGIN[:2]


def groups(r):
    """Partition a curved strip into intervals of 3 to 5 rows. Trim the boundary
    at walls, stairs and shop fronts before joining adjacent plots."""
    region = buildable()
    shp.prepare(region)
    # At district junctions the contour lanes turn, with a new set of
    # frontages beginning on the far side of the cross street.
    for sign in (-1, 1):
        start = -768.0
        while start < 810.0:
            depth = r.uniform(122, 199)
            a = 5.81
            while a < (844 if sign < 0 else 396):
                n = r.integers(3, 5)
                widths = r.uniform(9.4, 14.75, n)
                u = sign * (a + np.r_[0, np.cumsum(widths)])
                if sign < 0:
                    u = u[::-1]
                a += sum(widths) + r.uniform(2.57, 2.83)
                batches = int(round(depth / r.uniform(41, 54)))
                h = r.uniform(0.885, 1.121, batches)
                h *= (depth - 2.63 * (batches - 1)) / h.sum()
                bottom = start
                for size in h:
                    m = int(np.clip(round(size / r.uniform(10.35, 13.55)), 3, 5))
                    lengths = r.uniform(0.814, 1.19, m)
                    v = bottom + np.r_[0, np.cumsum(lengths) * size / lengths.sum()]
                    bottom = v[-1] + 2.63
                    xx, yy = np.meshgrid(u, v)
                    xx[:, 1:-1] += r.uniform(-1.55, 1.55, (m + 1, n - 1))
                    yy[1:-1, :] += r.uniform(-1.43, 1.43, (m - 1, n + 1))
                    grid = streets(xx, yy)
                    points = np.stack([grid[:-1, :-1], grid[:-1, 1:], grid[1:, 1:], grid[1:, :-1]], 2)
                    polygons = shp.polygons(points.reshape(-1, 4, 2))
                    full = shp.contains(region, polygons)
                    live = shp.intersects(region, polygons)
                    if live.sum() < 5:
                        continue
                    parts = {}
                    for ix in np.where(live)[0]:
                        poly = polygons[ix]
                        if not full[ix]:
                            poly = poly.intersection(region)
                            if poly.geom_type != "Polygon" or poly.area < 39 or poly.interiors:
                                continue
                            if poly.minimum_clearance < 0.01:
                                continue
                        ring = np.array(shp.orient_polygons(poly).exterior.coords)[:-1]
                        parts[divmod(ix, n)] = ring
                    # Components must actually share an edge after clipping.
                    while parts:
                        k, q = parts.popitem()
                        result = [(k, q)]
                        for (j, i), p in result:
                            for key in [(j - 1, i), (j + 1, i), (j, i + 1), (j, i - 1)]:
                                if key in parts and len(shared(p, parts[key])) > 0:
                                    result.append((key, parts.pop(key)))
                        if len(result) >= 5:
                            yield [q for _, q in result]
            start += depth + 2.85


def edges(q):
    return [(tuple(a), tuple(b)) for a, b in zip(q, np.roll(q, -1, 0))]


def shared(a, b):
    return set(edges(a)).intersection((j, i) for i, j in edges(b))


def roof(s, j):
    # The narrow upper room occupies one edge of a 10 m reference parcel.
    # A stairwell, drying platform or open arbour leaves its centre free.
    r = np.random.default_rng(6812 + j)
    name = ("Terrace" if j < 28 else "Atrium") + str(j % 28)
    c = LIME * r.uniform(0.62, 1.07) * [1, r.uniform(0.905, 1.031), r.uniform(0.866, 1.092)]
    clay = c * [0.831, 0.788, 0.728]
    put = lambda p, d, col: s.brick(name, p, d, col)
    left = r.uniform(-4.72, -2.23)
    right = r.uniform(1.9, 4.62)
    w = right - left
    height = r.uniform(2.93, 3.77)
    h = height
    tip = 2.57 if j % 4 else 2.18
    end = 4.77
    if j % 7 not in [0, 6]:
        put([(left + right) / 2, (tip + end) / 2, h / 2 - 0.026], [w, end - tip, h + 0.052], c)
        put([(left + right) / 2, (tip + end) / 2, h + 0.063], [w + 0.15, end - tip + 0.179, 0.149], clay)
        for x in [left + 0.11, right - 0.11]:
            put([x, (tip + end) * 0.5, h + 0.31], [0.21, end - tip, 0.372], c * 0.86)
        put([(left + right) / 2, end - 0.113, h + 0.29], [w - 0.44, 0.194, 0.363], c * 0.916)
        # Windows at least 0.6 m clear even on narrow lots.
        put([left + 0.956, tip, 1.027], [1.137, 0.066, 2.067], cedar * 0.477)
        for x in [right - 0.884, right - 2.65]:
            if x - left > 3.12:
                put([x, tip - 0.013, h - 1.005], [0.846, 0.054, 0.706], void)
                put([x, tip - 0.023, h - 1.397], [0.97, 0.221, 0.092], stone)
        for sign, x in [(-1, left), (1, right)]:
            put([x, 3.558, h - 1.112], [0.068, 0.684, 0.776], void)
        if j % 4 == 1:
            put([-0.5, 4.741, h - 1.062], [0.921, 0.14, 0.711], void)
    if j % 7 in (0, 4, 6):
        cloth = [cedar * 0.886, stone * 0.86, RUSSET * 0.79, TEAL * 0.842, ochre * 0.56][j % 5]
        x0, x1 = -4.32, -1.93
        a, b = -4.32, 1.49 if j % 4 else -0.55
        for x in [x0, x1]:
            for y in [a, b]:
                put([x, y, 1.17], [0.094, 0.104, 2.392], cedar)
        xx, yy = np.meshgrid(lin(x0 - 0.113, x1 + 0.096, 7), lin(a - 0.17, b + 0.171, 3))
        zz = 2.393 - 0.383 * sin((xx - x0) * pi / (x1 - x0)) - 0.22 * sin((yy - a) * pi / (b - a))
        s.grid(name, FLAT, xyz(xx, yy, zz), xx, yy, cloth)
        for y in [a, b]:
            put([(x0 + x1) / 2, y, 2.327], [x1 - x0 + 0.18, 0.149, 0.122], cedar * 0.81)
    if j % 5 in (0, 2):
        for q in range(10):
            put(
                [3.477, tip - 0.178 - q * 0.422, 0.132 * (10 - q) - 0.01],
                [1.142, 0.421, 0.264 * (10 - q) + 0.035],
                c * (0.85 + 0.012 * q),
            )
    if j % 3:
        put([r.uniform(-0.79, 0.97), -4.27, 0.235], [r.uniform(4.31, 6.2), 0.26, 0.53], c * 0.93)
    if j % 6 in (1, 2, 4):
        line = [stone, TEAL, cedar, ochre, red][j % 5]
        put([0.327, -3.18, 0.027], [3.13, 1.15, 0.097], line * 0.684)
    for idx in range(j % 4):
        s.profile(
            name,
            [2.292 + idx * 0.736, -3.17, 0],
            [(0.193, -0.051), (0.321, 0.343), (0.122, 0.609), (0.139, 0.669), (0.015, 0.657)],
            roof_tone(idx),
            FLAT,
            7,
        )
    return name


def roof_tone(i):
    return [RUSSET, LIME * 0.61, cedar][i % 3]


def arrange(s):
    rng = np.random.default_rng(94626)
    ring = []
    records = []
    for b, group in enumerate(groups(np.random.default_rng(488))):
        hmean = rng.uniform(3.15, 4.31) + (rng.random() < 0.26) * 2.15
        albedo = rng.uniform(0.67, 1)
        for p in group:
            ring.append(p)
            records.append((b, hmean, albedo))
    # Compute inscribed rectangles in the local coordinates of each frontage.
    # Very small boundary pieces use a drying frame without a door.
    from scipy.spatial import cKDTree

    centers = np.array([p.mean(0) for p in ring])
    corners = np.concatenate(ring)
    heights = land(*corners.T)
    idx = np.r_[0, np.cumsum([len(x) for x in ring])]
    grade = np.maximum(np.maximum.reduceat(heights, idx[:-1]), land(*centers.T))
    ground = np.minimum.reduceat(heights, idx[:-1])
    tree = cKDTree(centers)
    types = {}
    data = []
    for i, (p, (b, hmean, albedo)) in enumerate(zip(ring, records)):
        c = centers[i]
        u = p[1] - p[0]
        phi = atan2(u[1], u[0]) + rng.integers(4) * pi * 0.5
        axes = yaw(phi)[:2, :2]
        loc = (p - c) @ axes.T
        norm = np.roll(loc, -1, axis=0) - loc
        norm = norm[:, [1, 0]] * [1, -1]
        dist = (loc * norm).sum(1)
        # The entire roof detail must fit. This is exact on convex polygons.
        extent = np.ptp(loc, axis=0)
        extent *= 0.96 * min(1, (2 * dist / (abs(norm) @ extent)).min())
        if min(extent) < 3.32:
            poly = Polygon(p)
            circle = shp.maximum_inscribed_circle(poly, tolerance=0.17)
            c = V(circle.coords[0])
            extent = np.full(2, circle.length * 1.385)
        other = set(types.get(k, -1) for k in tree.query_ball_point(centers[i], 25))
        available = set(range(56)) - other
        if extent[0] < 6.18:
            available = {j for j in available if j % 7 in (0, 6)}
        if extent[0] < 1.61:
            available = {j for j in available if j % 7 == 0}
        j = int(rng.choice(sorted(available)))
        types[i] = j
        z = grade[i] + rng.uniform(-0.07, 0.11) + hmean + (2.84 if rng.random() < 0.21 else 0)
        z -= np.clip((grade[i] - ground[i] - 3) * 0.26, 0, 1.62)
        col = (
            albedo
            * rng.uniform(0.763, 1.103)
            * V([0.668, 0.557, 0.437])
            * [1, rng.uniform(0.947, 1.043), rng.uniform(0.91, 1.055)]
        )
        courtyard = len(p) == 4 and min(extent) > 6.7 and rng.random() < 0.514
        data.append((b, i, j, c, phi, extent, z, ground[i], col, courtyard))
    return ring, data


class Fabric:
    """Flat colour and edge contact shade on joined, non-repeated faces."""

    def __init__(self):
        self.faces = defaultdict(list)

    def quad(self, label, p, col):
        self.faces[label].append((p, np.broadcast_to(col, (4, 3))))

    def flush(self, s):
        for name, panels in self.faces.items():
            pos, colors = map(np.array, zip(*panels))
            n = unit(np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]))
            assert np.linalg.norm(n, axis=-1).min() > 0.99
            mesh = np.zeros((len(pos), 4, 11), "f")
            mesh[:, :, :3] = pos
            mesh[:, :, 3:6] = n[:, None, :]
            mesh[:, :, 8:11] = colors
            f = np.arange(len(pos))[:, None] * 4 + V([0, 1, 2, 0, 2, 3])
            s.add(name, WICK if name == "Shutter light" else FLAT, (mesh.reshape(-1, 11), f.reshape(-1, 3)))


def populate(s):
    graph = Fabric()
    ring, data = arrange(s)
    r = np.random.default_rng(3114)
    for n in range(5):
        plant(s, n)
    names = [roof(s, j) for j in range(56)]
    # A roof is made once. At a common boundary only the higher house
    # owns a vertical face, beginning at the roof of its neighbour.
    edge_to_id = {e: i for i, p in enumerate(ring) for e in edges(p)}
    rows = []
    for p, (block, i, j, c, angle, dim, z, bottom, col, yard) in zip(ring, data):
        tile = col * V([0.842, 0.838, 0.811])
        footprint = np.column_stack([p, np.full(len(p), z)])
        s.at(names[j], [*c, z], angle, [*np.minimum(dim / 10, 1.44), r.uniform(0.78, 1.09)])
        slots = edges(p)
        degree = 0
        if yard:
            # Courtyards sit between the roof chamber and the shade.
            a = r.uniform(0.103, 0.162) * dim[0]
            d = r.uniform(0.127, 0.184) * dim[1]
            court = V([[-a, -d], [a, -d], [a, d], [-a, d]]) @ yaw(angle)[:2, :2] + c
            # Pair corresponding corners in the two counterclockwise rings.
            court = min(
                (np.roll(court, k, axis=0) for k in range(4)), key=lambda pts: np.sum((p - pts) ** 2)
            )
            upper = np.column_stack([court, np.full(4, z)])
            lower = upper - Z * r.uniform(2.78, 3.119)
            for k in range(4):
                graph.quad("Terrace floor", [footprint[k - 1], footprint[k], upper[k], upper[k - 1]], tile)
                graph.quad(
                    "Well walls",
                    [lower[k], lower[k - 1], upper[k - 1], upper[k]],
                    V([0.451, 0.46, 0.96, 0.98])[:, None] * col,
                )
            graph.quad("Well floor", lower, tile * 0.596)
            if (i * 23 + block) % 17 in (0, 1, 2, 5, 7, 11):
                s.at(
                    "Garden" + str(i % 5),
                    lower.mean(0),
                    angle + 3.1,
                    [0.61 * a, 0.65 * d, 1.0 + 0.27 * sin(i)],
                )
        elif len(p) == 4 and Polygon(p).is_valid and Polygon(p).convex_hull.area < Polygon(p).area + 0.0001:
            graph.quad("Terrace floor", footprint, tile)
        else:
            for tri in shp.get_parts(shp.constrained_delaunay_triangles(Polygon(p))):
                a, b, d = shp.orient_polygons(tri).exterior.coords[:-1]
                f = np.column_stack([[a, b, d], np.full(3, z)])
                v = np.column_stack([f, np.tile(Z, (3, 1)), np.zeros((3, 2)), np.tile(tile, (3, 1))])
                s.add("Trimmed terrace", FLAT, (v, V([[0, 1, 2]])))
        for k, (a, b) in enumerate(slots):
            adj = edge_to_id.get((b, a))
            if adj is not None:
                degree += 1
            lo = bottom - 4.21 if adj is None else data[adj][6]
            if lo >= z:
                continue
            A = footprint[k]
            B = footprint[(k + 1) % len(p)]
            w = np.linalg.norm(B - A)
            D = (B - A) / w
            n = V([D[1], -D[0], 0])
            label = "Common wall" if adj is not None else "Street wall"
            graph.quad(label, [[*a, lo], [*b, lo], B, A], V([0.622, 0.633, 1.07, 0.977])[:, None] * col)
            if adj is not None or w < 4.8:
                continue
            # A narrow high parapet makes a shadow on the adjoining roof.
            h = r.uniform(0.224, 0.639)
            x, y = A + Z * h, B + Z * h
            graph.quad("Edge brick", [A, B, y, x], col * 0.921)
            graph.quad("Edge coping", [x, y, y - 0.17 * n, x - 0.17 * n], col * 1.114)
            graph.quad("Edge return", [y - 0.17 * n, x - 0.17 * n, A - 0.17 * n, B - 0.17 * n], col * 0.814)
            if w < 6.2:
                continue

            def opening(at, width, base, top, tint, lamp=False):
                a = A + D * (at - width / 2) + n * 0.012
                b = a + D * width
                graph.quad(
                    "Shutter light" if lamp else "Reveals",
                    [a - Z * base, b - Z * base, b - Z * top, a - Z * top],
                    tint,
                )

            opening(0.49 * w, 1.07, z - bottom + 0.45, max(0.741, z - bottom - 2.19), cedar * 0.541)
            for f in [0.196, 0.792]:
                if r.random() < 0.86:
                    lit = r.random() < 0.069
                    opening(
                        w * f, 0.702, 1.59, 0.767, V([0.613, 0.316, 0.112]) if lit else void * 1.174, lit
                    )
            if z - bottom > 6.3:
                for x in (0.172, 0.843):
                    opening(w * x, 0.552, 4.738, 3.924, void * 0.88)
        rows.append(
            [
                block,
                i,
                names[j],
                *c,
                angle,
                *dim,
                z,
                int(yard),
                degree,
                json.dumps(p.tolist(), separators=(",", ":")),
            ]
        )
    graph.flush(s)
    with (ROOT / "blocks.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("block lot type x y angle_rad fit_x fit_y roof_m court adjacent ring".split())
        out.writerows(rows)
    return dict(
        count=len(rows),
        blocks=1 + block,
        courts=sum(q[-3] for q in rows),
        types=len(set(q[2] for q in rows)),
    )


def plant(s, k):
    # Irregular, low-poly masses around branched stems. Keep each tree
    # rooted in the recessed court, with the crown above the parapet.
    label = "Garden" + str(k)
    r = np.random.default_rng(750 + k)
    s.bar(label, [0, 0, -0.11], [0.013, 0, 3.75], 0.131, cedar * 0.52, FLAT, 7, 0.083)
    for i in range(7):
        a = i * 2.39 + k
        q = V([cos(a) * 1.12, sin(a) * 0.936, 3.91 + 0.21 * i])
        s.bar(label, [0, 0, 1.61 + 0.26 * i], q, 0.081, cedar * 0.51, FLAT, 6, 0.05)
        theta, lat = np.meshgrid(lin(0, 2 * pi, 7), lin(-1.55, 1.55, 5))
        f = 1 + 0.205 * sin(4 * theta + lat * 6 + i) + 0.152 * sin(3 * theta - lat * 3 + 0.531 * k)
        g = xyz(cos(theta) * cos(lat) * 1.391, sin(theta) * cos(lat) * 1.33, sin(lat) * 1.52)
        c = V([0.093, 0.143, 0.036]) * (0.63 + 0.31 * sin(lat) + 0.23 * r.random(theta.shape))[..., None]
        s.grid(label, FLAT, q + g * f[..., None], theta, lat, c)
