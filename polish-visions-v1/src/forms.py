"""Author in metres, X to the east, Y to the north, Z up."""

from form import *
from math import atan2

X, Y, Z = np.eye(3)
q = 0.50
(
    CUT,
    LEDGE,
    SOIL,
    FLAX,
    FLAT,
    LEAF,
    WICK,
    DARK,
    GOLD,
    WOOD,
    CLAY,
    BRONZE,
    SHADE,
    CLOTH,
    RED,
) = range(15)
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
        self.batch[label, k].append(
            (o, dim, np.broadcast_to(c, (3,)), yaw(ang) if axes is None else axes)
        )

    def flush(self):
        for (name, k), batch in self.batch.items():
            o, d, c, a = map(np.asarray, zip(*batch))
            assert d.min() > 0
            local = B * d[:, None, :]
            p = local @ a + o[:, None, :]
            n = N @ a
            uv = (
                np.sum(
                    local[:, :, None, :]
                    * np.repeat(D[:, :2, :], 4, axis=0)[None, :, :, :],
                    axis=3,
                )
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
        rz=[(0.00007,rz[0][1]),*rz,(0.00007,rz[-1][1])]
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
        p=np.concatenate([V(start)+.00004*(p[0:1]-V(start)),p,V(end)+.00004*(p[-1:]-V(end))]);a=np.vstack([a[:1],a,a[1:]]);z=np.vstack([z[:1],z,z[1:]])
        self.grid(name, k, p, a * r, z * np.linalg.norm(V(end) - start), c)

    def band(self, name, o, r, z, t, c, k=GOLD, n=12):
        self.profile(
            name,
            o,
            [(r * 0.96, z), (r, z + 0.08 * t), (r, z + 0.92 * t), (r * 0.96, z + t)],
            c,
            k,
            n,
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
                r = (
                    -w / 2 + (i + 1 + self.r.uniform(-0.22, 0.22)) * w / rx
                    if i < rx - 1
                    else w / 2
                )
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
        self.brick(
            name,
            V(p) - e * depth / 2,
            [w - 0.012, depth, h - 0.011],
            c * 0.876,
            kind,
            axes=R,
        )
        m = self.r.uniform(0.069, 0.107)
        self.brick(
            name, V(p) + e * 0.0105, [w - m * 2, 0.024, h - m * 2], c, kind, axes=R
        )
