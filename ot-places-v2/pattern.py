"""Draw original curves for glazes and woven dyes. Coordinates are local to the motif."""

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import CubicSpline
from mesh import V


def curve(points, closed=True):
    p = V(points, float).reshape(-1, 2)
    if closed:
        p = np.vstack([p, p[0]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** 0.5)]
    if len(d) < 3:
        return p
    return CubicSpline(d, p, bc_type="periodic" if closed else "natural")(
        np.linspace(0, d[-1], len(p) * 7)
    )


class Pattern:
    def __init__(self, bg, w=1000, h=770):
        self.w = w
        self.h = h
        self.img = Image.new("RGB", (w, h), bg)
        self.pen = ImageDraw.Draw(self.img)
        self.z = np.zeros((h, w), "f")
        self.groove = Image.new("L", (w, h))
        self.cut = ImageDraw.Draw(self.groove)

    def line(self, m, l, *points, smooth=True, engrave=False):
        p = curve(points, False) if smooth else V(points).reshape(-1, 2)
        q = list(map(tuple, p))
        self.pen.line(q, m, width=l, joint="curve")
        if engrave:
            self.cut.line(q, 255, width=l, joint="curve")

    def dot(self, m, x, y, a, b, outline=None, l=2):
        self.pen.ellipse((x - a, y - b, x + a, y + b), fill=m, outline=outline, width=l)

    def area(self, m, *points, depth=0, r=30, edge=None, l=3, smooth=True):
        p = curve(points) if smooth else V(points).reshape(-1, 2)
        q = list(map(tuple, p))
        self.pen.polygon(q, m)
        if edge:
            self.pen.line(q + [q[0]], edge, width=l, joint="curve")
            self.cut.line(q + [q[0]], 255, width=l)
        if not depth:
            return
        x0, y0 = np.maximum(0, np.floor(np.min(p, axis=0)).astype(int) - 2)
        x1, y1 = np.minimum(
            (self.w, self.h), np.ceil(np.max(p, axis=0)).astype(int) + 3
        )
        sub = Image.new("L", (x1 - x0, y1 - y0))
        ImageDraw.Draw(sub).polygon(list(map(tuple, p - [x0, y0])), 255)
        v = np.minimum(1, distance_transform_edt(np.asarray(sub) > 0) / r)
        layer = self.z[y0:y1, x0:x1]
        np.maximum(layer, depth * np.sqrt(v * (2 - v)), out=layer)
