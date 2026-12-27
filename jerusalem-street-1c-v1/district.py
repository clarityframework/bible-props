"""Building axes run across the facade, into the hall and upwards.
Keep quantities in the design unit until the final transform to metres.
"""

from contextlib import contextmanager
from math import sin, cos, pi, tau, sqrt
import numpy as np
from mesh import V, X, Y, Z, rx, ry, rz, unit, mix
from stone import Site


class District(Site):
    def __init__(self, name, seed):
        super().__init__(name, seed, 0.215, 0.85, 0)
        self.cubit = 1.0
        self.lights = []
        self.shots = {}
        self.counts = {}
        self.parcels = []
        self.slots = []
        self.stops = []
        self.wicks = []
        self.routes = {}
        self.age = 0.52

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
