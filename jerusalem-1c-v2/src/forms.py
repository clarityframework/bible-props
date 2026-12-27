"""Author in metres, X to the east, Y to the north, Z up."""

from form import *
from math import atan2

X, Y, Z = np.eye(3)
q = 0.50
CUT, LEDGE, SOIL, FLAX, FLAT, LEAF, WICK, DARK, GOLD, WOOD, CLAY, BRONZE, SHADE, CLOTH, RED = range(15)
stone = V([0.79, 0.72, 0.612])
marble = V([0.982, 0.973, 0.94])
gold = V([0.984, 0.625, 0.188])
cedar = V([0.24, 0.102, 0.042])
roof = V([0.44, 0.218, 0.117])
ochre = V([0.712, 0.36, 0.101])
void = V([0.041, 0.023, 0.016])
verd = V([0.13, 0.178, 0.061])
dark = V([0.142, 0.112, 0.087])
red = V([0.349, 0.039, 0.018])
# Unit box with seam-split normals, ordered so its faces are front-facing outside.
D = np.array([[X, Y, Z], [X, -Y, -Z], [Y, Z, X], [-Y, Z, -X], [-X, Z, Y], [X, Z, -Y]])
cc = np.array([[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]])
B = (cc @ D).reshape(-1, 3) * 0.5
N = np.repeat(D[:, 2, :], 4, axis=0)
F = (np.arange(6)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3)


class Model(Scene):
    def __init__(self, seed=28):
        super().__init__(seed)
        self.batch = defaultdict(list)

    def brick(self, label, o, dim, c=stone, k=FLAT, ang=0, axes=None):
        self.batch[label, k].append((o, dim, np.broadcast_to(c, (3,)), yaw(ang) if axes is None else axes))

    def flush(self):
        for (name, k), batch in self.batch.items():
            o, d, c, a = map(np.asarray, zip(*batch))
            assert d.min() > 0
            local = B * d[:, None, :]
            p = local @ a + o[:, None, :]
            n = N @ a
            uv = (
                np.sum(local[:, :, None, :] * np.repeat(D[:, :2, :], 4, axis=0)[None, :, :, :], axis=3)
                / SPAN[k]
            )
            uv += self.r.uniform(0, 3, (len(c), 1, 2))
            col = c[:, None, :] * np.ones((1, 24, 1))
            v = np.concatenate([p, n, uv, col], axis=2).reshape(-1, 11)
            f = F + 24 * np.arange(len(c))[:, None, None]
            self.add(name, k, (v, f.reshape(-1, 3)))
        self.batch.clear()

    def items(self):
        self.flush()
        yield from super().items()

    def ball(self, label, o, radii, c=stone, n=14, k=FLAT):
        super().ball(label, k, o, radii, c, n=n)

    def profile(self, name, o, rz, c, k=FLAT, n=16, flute=0, offset=0):
        r, z = V(rz).T
        a, h = np.meshgrid(lin(0, 2 * pi, n) + offset, z)
        radius = r[:, None] * (1 + flute * cos(16 * a))
        self.grid(
            name,
            k,
            xyz(radius * cos(a), radius * sin(a), h) + o,
            a * r.max(),
            np.broadcast_to(np.arange(len(z))[:, None], a.shape) * 0.082,
            c,
        )

    def bar(self, name, start, end, r, c, k=FLAT, n=8, r2=None):
        e = unit(V(end) - start)
        u = unit(np.cross(e, Y if abs(e[2]) > 0.7 else Z))
        a, z = np.meshgrid(lin(0, 2 * pi, n), [0.0, 1.0])
        p = V(start) + z[..., None] * (V(end) - start)
        radius = r if r2 is None else (r + (r2 - r) * z)[..., None]
        p = p + (cos(a)[..., None] * u + sin(a)[..., None] * np.cross(e, u)) * radius
        self.grid(name, k, p, a * r, z * np.linalg.norm(V(end) - start), c)

    def band(self, name, o, r, z, t, c, k=GOLD, n=12):
        self.profile(
            name, o, [(r * 0.96, z), (r, z + 0.08 * t), (r, z + 0.92 * t), (r * 0.96, z + t)], c, k, n
        )

    def row(self, name, anchor, along, num, spacing, ang=0):
        for i in range(num):
            self.at(name, V(anchor) + along * spacing * i, ang)

    def arch(self, label, o, dx, rad, thick, depth, c=stone, k=FLAT, n=13):
        dy = np.cross(Z, dx)
        for j in range(n):
            a = (j + 0.5) * pi / n
            u = cos(a) * dx + sin(a) * Z
            self.brick(
                label,
                V(o) + u * (rad + thick * 0.5),
                [pi * (rad + thick * 0.46) / n, depth, thick],
                c * self.r.uniform(0.84, 1),
                k,
                axes=V([np.cross(dy, u), dy, u]),
            )

    def mat(self, kind=0):
        return [stone, marble, roof][kind] * self.r.uniform(0.68, 1.0)

    def pave(self, o, w, d, label="Flagstones", edge=1.56):
        x, y, z = o
        rx = round(w / (edge * 1.429))
        ry = round(d / edge)
        for j in range(ry):
            l = -w / 2
            for i in range(rx):
                r = -w / 2 + (i + 1 + self.r.uniform(-0.22, 0.22)) * w / rx if i < rx - 1 else w / 2
                self.brick(
                    label,
                    [
                        x + (l + r) / 2,
                        y - d / 2 + (j + 0.5) * d / ry,
                        z - 0.044 + self.r.uniform(-0.002, 0.002),
                    ],
                    [r - l - 0.011, d / ry - 0.011, 0.088],
                    self.mat(),
                    CUT,
                )
                l = r
        self.brick(label, [x, y, z - 0.106], [w, d, 0.14], dark)

    def ashlar(self, name, p, u, w, h, depth=0.21, kind=CUT):
        e = np.cross(u, Z)
        R = V([u, -e, Z])
        c = self.mat(1)
        self.brick(name, V(p) - e * depth / 2, [w - 0.012, depth, h - 0.011], c * 0.876, kind, axes=R)
        m = self.r.uniform(0.069, 0.107)
        self.brick(name, V(p) + e * 0.0105, [w - m * 2, 0.024, h - m * 2], c, kind, axes=R)


def figure(s, name="Scale_170", c=V([0.312, 0.143, 0.057]), small=False):
    n = 7 if small else 12
    s.profile(
        name,
        [0, 0, 0],
        [(0.17, 0.064), (0.205, 0.165), (0.139, 0.93), (0.182, 1.285), (0.158, 1.382), (0.064, 1.433)],
        c,
        CLOTH,
        n,
        0.058,
    )
    s.ball(name, [-0.009, 0, 1.55], [0.105, 0.106, 0.150], V([0.294, 0.134, 0.069]), n=n)
    s.profile(
        name,
        [-0.009, 0, 1.546],
        [(0.111, 0.025), (0.112, 0.083), (0.082, 0.136), (0.019, 0.154)],
        c * 0.6,
        FLAT,
        n,
    )
    if small:
        s.band(name, [0, 0, 0], 0.155, 0.912, 0.083, c * 0.49, CLOTH, n)
        for a in [-1, 1]:
            s.bar(name, [0, a * 0.123, 1.32], [-0.11, a * 0.193, 0.936], 0.078, c * 0.8, CLOTH, 5, 0.061)
            s.ball(name, [-0.127, a * 0.193, 0.891], [0.053, 0.051, 0.087], cedar, n=5)
    if not small:
        s.band(name, [0, 0, 0], 0.156, 0.921, 0.071, cedar, WOOD, 16)
        for a in [-1, 1]:
            s.bar(name, [0, a * 0.123, 1.338], [-0.043, a * 0.211, 1.111], 0.071, c * 0.91, CLOTH)
            s.bar(name, [-0.043, a * 0.211, 1.111], [-0.221, a * 0.119, 1.025], 0.061, c * 0.86, CLOTH)
            s.ball(name, [-0.224, a * 0.113, 1.013], [0.057, 0.044, 0.041], cedar, n=8)
            s.ball(name, [-0.027, a * 0.091, 0.052], [0.127, 0.064, 0.052], dark, n=8)


def column(s, label, height=12.5, r=0.70, rich=False, leaves=False):
    h = height
    if rich:
        c = marble
        s.brick(label, [0, 0, 0.14], [2.88 * r, 2.88 * r, 0.28], stone, CUT)
        s.profile(
            label,
            [0, 0, 0],
            [
                (r * 1.41, 0.26),
                (r * 1.41, 0.318),
                (r * 1.29, 0.411),
                (r * 1.22, 0.441),
                (r * 1.12, 0.51),
                (r * 1.21, 0.573),
                (r * 1.23, 0.632),
                (r * 1.08, 0.71),
                (r, 0.793),
                (r * 0.974, h * 0.44),
                (r * 0.831, h - 1.436),
                (r * 0.92, h - 1.35),
                (r * 0.921, h - 1.275),
                (r * 0.868, h - 1.211),
                (r * 1.02, h - 0.681),
                (r * 1.384, h - 0.29),
            ],
            c,
            CUT,
            28,
        )
        s.brick(label, [0, 0, h - 0.149], [r * 2.91, r * 2.91, 0.30], c, CUT)
        if leaves:
            # Two staggered rings, central rib and curled tips of acanthus.
            for tier in (0, 1):
                w, t = np.meshgrid(lin(-1, 1, 12), lin(0, 1, 14))
                for j in range(8):
                    a = (j + 0.5 * tier) * pi / 4
                    u = V([cos(a), sin(a), 0])
                    v = np.cross(Z, u)
                    start = h - 1.19 + 0.315 * tier
                    htt = 0.537 + 0.038 * tier
                    lobe = 0.911 + 0.113 * sin(t * 27 + 1) * sin(pi * t)
                    ridge = 0.025 * np.exp(-w * w * 23) + 0.008 * cos(w * 11 + 3 * t)
                    reach = 0.166 + 0.023 * tier + 0.049 * t + 0.157 * t**3 + ridge
                    spread = w * (0.023 + 0.072 * sin(pi * t) ** 0.6) * lobe
                    rise = start + htt * t - 0.137 * t**8 - 0.052 * w * w + 0.017 * sin(t * 27) * abs(w)
                    pts = reach[..., None] * u + spread[..., None] * v + rise[..., None] * Z
                    s.grid(label, CUT, pts, w * 0.13, t * 0.54, stone * (0.87 + 0.13 * t[..., None]))
            # Keep subsequent placements aligned with the original 28 UV offsets.
            s.r.random(2 * (28 - 16))
            return
        for tier in range(2):
            for j in range(12):
                a = pi * (j + 0.5 * tier) / 6
                u = V([cos(a), sin(a), 0])
                v = np.cross(Z, u)
                z = h - 1.236 + tier * 0.329
                arm = r * (0.877 + 0.127 * tier)
                w, t = np.meshgrid(lin(-1, 1, 4), lin(0, 1, 5))
                p = (arm + 0.201 * t**3 + 0.047 * (1 - abs(w)))[..., None] * u + v * (
                    0.133 * w * (0.97 - t * t * 0.55)
                )[..., None]
                p += Z * (z + 0.57 * t - 0.087 * abs(w) - 0.06 * t**4)[..., None]
                s.grid(label, CUT, p, w, t, marble * (0.843 + 0.14 * t[..., None]))
        for j in range(4):
            v = V([cos(j * pi / 2 + 0.7854), sin(j * pi / 2 + 0.7854), 0])
            s.ball(label, v * r * 1.41 + Z * (h - 0.406), [0.19, 0.19, 0.146], stone, n=8)
    else:
        s.profile(
            label,
            [0, 0, 0],
            [
                (r * 1.32, 0),
                (r * 1.31, 0.49),
                (r, 0.69),
                (r * 0.81, h - 1.39),
                (r * 1.4, h - 0.369),
                (r * 1.4, h),
            ],
            marble,
            FLAT,
            9,
        )
        s.brick(label, [0, 0, h - 0.14], [2.87 * r, 2.87 * r, 0.28], stone)
