"""Building axes run across the facade, into the hall and upwards.
Keep quantities in the design unit until the final transform to metres.
"""

from contextlib import contextmanager
from math import sin, cos, pi, tau, sqrt
import numpy as np
from mesh import V, X, Y, Z, rx, ry, rz, unit, mix
from stone import Site
from landforms import World, ramp


class Court(Site):
    def __init__(self, name, cubit, seed):
        super().__init__(name, seed, 0.215, 0.85, 0)
        self.cubit = cubit
        self.lights = []
        self.shots = {}
        self.counts = {}
        self.pending = []

    def replace(self, first, action, *args):
        """Remember a removable group without changing the random stream."""
        old = self.parts[first:]
        for part in old:
            if hasattr(part, "job"):
                raise ValueError("duplicate replacement")
            part.job = action
        self.pending.append((action, args, old))

    @contextmanager
    def group(self, section):
        old = self.node
        self.node = section
        yield
        self.node = old

    def count(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def B(self, x, y, z, w, d, h, m="sandstone", e=0.025, R=None):
        # z denotes the underside of a standing block.
        self.block(V([x, y, z + h * 0.5]), (w, d, h), m, e, R)

    def post(self, x, y, z, h, r, m, n=12, r2=None):
        self.rod([x, y, z], [x, y, z + h], r, m, n, r2)

    def at(self, key, eye, look, fov, lamp=0):
        self.shots[key] = (V(eye) * self.cubit, V(look) * self.cubit, fov, lamp)

    def fire(self, c, h=0.173):
        self.oval(c + Z * h * 0.38, [h * 0.24, h * 0.24, h * 0.43], "lamp", n=7, b=5)
        self.rod(c + Z * h * 0.46, c + Z * h, h * 0.203, "lamp", 6, 0.002)
        self.lights.append(V(c) * self.cubit + Z * h * 0.74 * self.cubit)

    def ground(self, name, flatx, flaty, extent, level=-0.004):
        # The region is sampled in its own metric space. Keep a flat
        # bearing surface beneath the built area and blend out at its edge.
        w = World(name, seed=self.seed)
        t = np.linspace(-1, 1, 75)
        xx, yy = np.meshgrid(t, t)
        x = xx * extent
        y = yy * extent
        mask = ramp(1.0, 1.88, np.maximum(abs(x) / flatx, abs(y) / flaty))
        h = w.h(xx * 2490, yy * 2510, False)
        amp = {
            "sinai": 0.00026,
            "nile": 0.00046,
            "judean_desert": 0.00070,
            "babylon": 0.0019,
        }[name]
        z = level + mask * extent * (amp * h - 0.018 + 0.006 * w.n(x, y, 4.8))
        with self.group("terrain"):
            self.panel(np.dstack((x, y, z)), "dune" if name != "nile" else "soil")

    def finish(self, mark):
        for p in self.parts:
            p.p *= self.cubit
        self.figure(*(V(mark) * self.cubit))
        return self

    def surface(self, x, y):
        """Walking surface within 20 cm of the yard level at the marked stands."""
        from view import pack, probes

        d, _ = probes(pack(self), [([x, y, 0.21], -Z)])
        if abs(d[0] - 0.21) > 0.2:
            raise ValueError("outside yard")
        return float(0.21 - float(d[0]))

    def figure(self, x, y, z):
        """Plain 1.70 m measuring figure, including the head covering."""
        with self.group("scale-1700mm"):
            c = V([x, y, z])
            self.spin(
                c,
                Z,
                [
                    (0.071, 0.132),
                    (0.124, 0.169),
                    (0.815, 0.144),
                    (0.977, 0.124),
                    (1.286, 0.188),
                    (1.398, 0.164),
                    (1.433, 0.072),
                ],
                "figure",
                18,
            )
            self.spin(c, Z, [(0.937, 0.133), (0.988, 0.133)], "scarlet", 18)
            self.post(x, y, z + 1.404, 0.109, 0.058, "skin")
            self.oval(c + [0, 0, 1.557], (0.094, 0.096, 0.127), "skin", n=12, b=8)
            self.oval(c + [0, 0, 1.628], (0.112, 0.115, 0.072), "linen", n=14, b=8)
            for s in (-1, 1):
                a = c + [s * 0.162, 0, 1.33]
                b = c + [s * 0.217, -0.054, 1.071]
                d = c + [s * 0.209, -0.187, 0.899]
                self.rod(a, b, 0.071, "figure", 9, 0.049)
                self.rod(b, d, 0.046, "skin", 8, 0.028)
                self.oval(d, (0.033, 0.035, 0.073), "skin", n=8, b=5)
                self.oval(
                    c + [s * 0.077, -0.046, 0.048],
                    (0.064, 0.135, 0.048),
                    "char",
                    n=10,
                    b=6,
                )
                self.post(x + s * 0.077, y, z + 0.045, 0.149, 0.05, "skin")

    def courses(self, x, y, z, w, d, h, m="baked", bw=1.4, bh=0.44, edge=0.012):
        along = w > d
        length = max(w, d)
        thick = min(w, d)
        n = max(1, round(h / bh))
        dy = h / n
        for j in range(n):
            seg = max(1, round(length / bw))
            marks = np.arange(seg + 1) / seg
            if j % 2:
                marks = np.r_[0, (np.arange(seg) + 0.5) / seg, 1]
            for a, b in zip(marks, marks[1:]):
                c = length * ((a + b) / 2 - 0.5)
                l = (b - a) * length
                self.B(
                    x + (c if along else 0),
                    y + (0 if along else c),
                    z + j * dy,
                    l - 0.006 if along else thick,
                    thick if along else l - 0.006,
                    dy - 0.005,
                    m,
                    edge,
                )

    def paving(self, x, y, z, w, d, m="chalk", length=2.3):
        nx = max(1, round(w / length))
        ny = max(1, round(d / (length * 0.73)))
        for i in range(nx):
            for j in range(ny):
                self.B(
                    x + w * ((i + 0.5) / nx - 0.5),
                    y + d * ((j + 0.5) / ny - 0.5),
                    z - 0.118,
                    w / nx - 0.009,
                    d / ny - 0.009,
                    0.118,
                    m,
                    0.009,
                )

    def palm(self, x, y, z, h):
        c = V([x, y, z])
        self.rod(c, c + Z * h, h * 0.031, "oak", 9, h * 0.022)
        for j in range(13):
            a = j * 2.39996
            l = h * self.rng.uniform(0.289, 0.472)
            v = V([cos(a), sin(a), 0])
            u = np.cross(v, Z)
            t = np.linspace(0, 1, 7)
            arch = sin(j * 0.97) * 0.43
            spine = (
                c
                + Z * h
                + np.outer(t, v * l)
                + np.outer((0.22 * np.sin(t * pi) + arch * t) * l, Z)
            )
            side = np.outer(0.079 * l * np.sin(pi * t) ** 0.55, u)
            self.panel(
                [spine - side, spine + Z * 0.087, spine + side],
                ("olive", "green", "rush")[j % 3],
            )

    def wall(self, x, y, z, w, h, entry, clear, thick, m):
        for sign in (-1, 1):
            self.B(
                x + sign * (w + entry) * 0.25,
                y,
                z,
                (w - entry) * 0.5,
                thick,
                h,
                m,
                0.032,
            )
        self.B(x, y, z + clear, entry, thick, h - clear, m, 0.02)

    def archway(self, x, y, z, rise, r, depth, m, n=21):
        for i in range(n):
            a, b = (pi * i + 0.003) / n, (pi * (i + 1) - 0.003) / n
            for k in (-1, 1):
                yy = y + k * depth * 0.5
                self.quad(
                    [x + r * cos(a), yy, z + rise + r * sin(a)],
                    [x + r * cos(b), yy, z + rise + r * sin(b)],
                    [x + r * cos(b), yy, z + rise + r + 0.012],
                    [x + r * cos(a), yy, z + rise + r + 0.012],
                    m,
                )
            self.quad(
                [x + r * cos(a), y - depth * 0.5, z + rise + r * sin(a)],
                [x + r * cos(a), y + depth * 0.5, z + rise + r * sin(a)],
                [x + r * cos(b), y + depth * 0.5, z + rise + r * sin(b)],
                [x + r * cos(b), y - depth * 0.5, z + rise + r * sin(b)],
                m,
            )
