"""One scene graph, one camera, two endpoints and a continuous change."""

from places import *
import ctypes as ct
from PIL import Image
from time import perf_counter
from functools import lru_cache


@lru_cache(1)
def engine():
    lib = ct.CDLL(str(ROOT / "src/light.so"))
    ptr = ct.c_void_p
    lib.setup.argtypes = [ct.c_int, ptr] * 2
    lib.setup.restype = None
    lib.picture.argtypes = [ct.c_int] * 4 + [ptr] * 2
    lib.picture.restype = None
    lib.visible.argtypes = [ptr, ptr, ct.c_float]
    lib.visible.restype = ct.c_int
    return lib


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def light(i, t):
    # A single continuous arc with no reversal.
    return unit(spin(-0.126 * t) @ V(views[i][4]))


def camera(i, t, proof=False):
    eye, aim, lens, _, _ = views[i]
    f = unit(V(aim) - eye)
    r = unit(np.cross(f, Z))
    u = np.cross(r, f)
    v = np.float32(
        [
            *eye,
            *f,
            *r,
            *u,
            *light(i, t),
            lens / 36,
            t,
            [0.00084, 0.0017, 0.00091, 0.00153, 0.00019, 0.00081, 0.00056][i],
            0,
            0,
        ]
    )
    v.view("i")[-2:] = [i, int(proof)]
    return v


def projection(i, p, w=1920):
    cam = camera(i, 0)
    rel = V(p) - cam[:3]
    v = rel @ cam[3:12].reshape(3, 3).T
    return [w * 0.5, w * 9 / 32] + V([w, -w]) * cam[15] * v[..., 1:] / v[..., :1]


class Match:
    def __init__(self, i):
        self.i = i
        self.items = list(assemble(i))
        self.mode = np.int32([v[3] for v in self.items])
        self.base = np.float32([v[6] for v in self.items])
        self.pivot = np.float32([v[7] for v in self.items])
        self.random = np.float32([v[8] for v in self.items])
        self.mat = np.int32([v[5] for v in self.items])
        self.p0 = np.vstack([v[0] for v in self.items])
        self.top = np.float32([v[0][:, 2].max() for v in self.items])
        self.vpart = np.repeat(
            np.arange(len(self.items), dtype="i"), [len(v[0]) for v in self.items]
        )
        self.fpart = np.repeat(
            np.arange(len(self.items), dtype="i"), [len(v[1]) for v in self.items]
        )
        self.tri = np.empty((len(self.fpart), 8), "f")
        off = 0
        it = 0
        for v, f, c, a, known, mat, base, centre, q, tag in self.items:
            k = self.tri[it : it + len(f)]
            k.view("i")[:, :3] = f + off
            k[:, 3:6] = c
            k.view("i")[:, 6:] = mat, known
            it += len(f)
            off += len(v)

    def pose(self, t):
        assert 0 <= t <= 1
        q = self.random
        centre = self.pivot
        a = self.mode
        off = np.zeros_like(centre)
        theta = np.zeros(len(a), "f")
        scale = np.ones(len(a), "f")
        live = np.ones(len(a), bool)
        # Blocks progressively turn and drop. Cover and modern construction follow.
        mask = a == DROP
        start = (
            0.062
            + 0.042 * q
            + 0.035 * (1 + np.sin(centre[:, 0] * 0.36))
            + 0.032 * np.clip(1 - centre[:, 2] / 14, 0, 1)
        )
        v = np.clip((t - start) / (0.206 + 0.055 * q), 0, 1)
        height = np.maximum(0.88, self.top + 0.76)
        theta[mask] = ((q - 0.51) * 1.15 * v**1.54)[mask]
        off[mask, 0] = ((q - 0.5) * np.minimum(height, 6.0) * 0.43 * v**1.72)[mask]
        off[mask, 1] = (-0.083 * np.minimum(height, 11.0) * v**1.81)[mask]
        off[mask, 2] = (-height * v**2)[mask]
        if self.i == 0:
            # The colonnade is behind the retaining wall. Dismantle in bays
            # without protruding through the front ashlar courses.
            high = mask & (centre[:, 2] > 16)
            x = centre[:, 0]
            v[high] = np.clip(
                (t - 0.055 - 0.13 * np.clip((x[high] + 19.0) / 48.0, 0.0, 1.0)) / 0.243,
                0.0,
                1.0,
            )
            theta[high] = ((q - 0.5) * 0.26 * v * v)[high]
            off[high, 0] = (0.241 * v**2)[high]
            off[high, 1] = (2.54 * v**1.75)[high]
            off[high, 2] = (-11.03 * v * v)[high]
        if self.i == 3:
            # Individual bays give way from left to right along the terrace.
            high = mask & (centre[:, 1] > 12)
            u = np.clip((centre[:, 0] + 21) / 48, 0.0, 1.0)
            v[high] = np.clip((t - 0.035 - u[high] * 0.278) / 0.124, 0.0, 1.0)
            theta[high] = ((q - 0.35) * 0.14 * v * v)[high]
            off[high, 0] = (0.46 * v * v)[high]
            off[high, 1] = (1.93 * v * v)[high]
            off[high, 2] = (-height * v * v)[high]
        if self.i == 5:
            # Successive wedges cave in. A thin rim falls first within each wedge.
            angle = np.arctan2(
                centre[:, 0] / (21.0 + np.maximum(centre[:, 2], 0) * 1.8),
                centre[:, 1] / (33.8 + np.maximum(centre[:, 2], 0) * 1.8),
            )
            u = np.clip(0.5 + angle / 4.09, 0.0, 1.0)
            v = np.clip((t - 0.035 - u * 0.304 - 0.003 * q) / 0.098, 0.0, 1.0)
            theta[mask] = ((q - 0.5) * 0.063 * v**2)[mask]
            off[mask, 0] = ((q - 0.5) * 0.091 * v * v)[mask]
            off[mask, 1] = (0.35 * v * v)[mask]
            off[mask, 2] = (-height * v * v)[mask]
        live[mask] = v[mask] < 1.0
        mask = a == CHIPS
        # Loose stones detach from a low sill; they settle under gravity with one short rebound.
        v = np.clip((t - 0.225 - 0.076 * q) / 0.126, 0, 1)
        visible = smooth(v / 0.26)
        off[mask, 2] = (
            (1.0 - v * v) * (0.62 + 1.45 * q)
            + 0.078
            * smooth((t - 0.351 - 0.076 * q) / 0.014)
            * (1 - smooth((t - 0.365 - 0.076 * q) / 0.023))
        )[mask]
        off[mask, 0] = ((1 - v) * (0.68 - q))[mask]
        theta[mask] = ((q - 0.5) * 3 * (1 - v))[mask]
        scale[mask] = visible[mask]
        live[mask] = v[mask] > 0.0
        for mode, v in [
            (RETIRE, 1 - smooth((t - 0.152) / 0.289)),
            (SILT, smooth((t - 0.44) / 0.245)),
            (BUILD, smooth((t - 0.566) / 0.271)),
            (GROW, smooth((t - 0.72 - 0.119 * q) / 0.127)),
            (LATER, smooth((t - 0.687) / 0.264)),
        ]:
            mask = a == mode
            if np.ndim(v):
                scale[mask] = v[mask]
            else:
                scale[mask] = v
            live[mask] = scale[mask] > 0.0001
        if self.i in (3, 5):
            # Trunks emerge at the final root. Each crown grows locally on its branch,
            # instead of moving all of the leaf tips upward in lockstep.
            leaves = (a == LATER) & (self.mat == LEAF)
            stems = (a == LATER) & ~leaves
            former = (a == RETIRE) & (self.mat == LEAF)
            scale[former] = 1 - smooth((t - 0.041 - 0.046 * q[former]) / 0.134)
            live[former] = scale[former] > 0.0001
            phase = 0.043 * np.sin(centre[:, 0] * 0.11)
            scale[stems] = smooth((t - 0.654 - phase[stems]) / 0.139)
            scale[leaves] = smooth(
                (t - 0.804 - phase[leaves] - 0.022 * q[leaves]) / 0.112
            )
            live[leaves | stems] = scale[leaves | stems] > 0.0001
            if self.i in (3, 5):
                # Gradually expose masonry courses and window openings at their own heights.
                buildings = (a == BUILD) & (centre[:, 1] > 26)
                roofline = 32 * smooth(
                    (t - 0.527 - 0.074 * (0.5 + 0.5 * np.sin(0.036 * centre[:, 0])))
                    / 0.31
                )
                # Finish the tallest background elements above the eaves.
                if self.i == 5:
                    crest = max(0.0, float(self.top[buildings].max()) - 32.0)
                    roofline += crest * smooth((t - 0.85) / 0.13)
                low = np.maximum(0.0, self.base)
                live[buildings] = (roofline > low)[buildings]
                scale[buildings] = 1.0
        p = self.p0.copy()
        if t != 0 and t != 1:
            idx = self.vpart
            c = centre[idx]
            co = np.cos(theta)[idx]
            si = np.sin(theta)[idx]
            d = p - c
            p[:, 0] = d[:, 0] * co + d[:, 2] * si + c[:, 0]
            p[:, 2] = d[:, 2] * co - d[:, 0] * si + c[:, 2]
            floor = self.base.copy()
            for mode in [BUILD, RETIRE, LATER, SILT]:
                floor[a == mode] = 0
            p[:, 2] = floor[idx] + (p[:, 2] - floor[idx]) * scale[idx]
            p += off[idx]
            if self.i == 3:
                # Bury the starting relief below the old bed. Different ground heights
                # reach the surface at different times, even on the flat apron.
                shift = a[idx] == SILT
                px = p[shift, 0]
                py = p[shift, 1]
                floor_depth = (
                    0.197
                    + 0.084 * np.sin(0.24 * px - 0.35 * py)
                    + 0.04 * np.cos(0.43 * py + 0.58 * px)
                )
                p[shift, 2] -= (1 - smooth((t - 0.44) / 0.245)) * floor_depth
            if self.i == 5:
                # Uneven infill advances in bands across the oval without a full-frame material swap.
                shift = a[idx] == SILT
                x = p[:, 0]
                y = p[:, 1]
                bed = (
                    (a == SILT)
                    & (self.mat == GRASS)
                    & (np.abs(centre[:, 2] - 0.032) < 0.0001)
                )
                cap = bed[idx]
                p[shift, 2] -= (
                    (1 - smooth((t - 0.44) / 0.245))
                    * (0.83 + (0.57 * x + 0.39 * y) / 121)
                )[shift]
                # The oval's upper face approaches the arena at a shallow angle.
                depth = 0.041 + 0.032 * x[cap] / 21 + 0.019 * y[cap] / 34
                depth += 0.083 * (np.hypot(x[cap], y[cap]) < 0.1)
                p[cap, 2] = 0.032 - (1 - smooth((t - 0.467) / 0.219)) * depth
            if self.i in (3, 5):
                leaf_mask = (former | leaves)[idx]
                p[leaf_mask] = (
                    c[leaf_mask]
                    + (self.p0[leaf_mask] - c[leaf_mask]) * scale[idx[leaf_mask], None]
                )
                if self.i == 3:
                    # As the pool drains, move its edge across the submerged pavement
                    # before retiring the residual water below camera level.
                    wet = ((a == RETIRE) & (self.mat == LAKE))[idx]
                    p[wet, 1] = np.minimum(
                        self.p0[wet, 1], 4.0 - 14.8 * smooth((t - 0.192) / 0.245)
                    )
                    p[wet, 2] = self.p0[wet, 2] - 0.391 * smooth((t - 0.054) / 0.377)
                if self.i in (3, 5):
                    cut = buildings[idx]
                    p[cut, 2] = np.minimum(p[cut, 2], roofline[idx[cut]])
            fixed = a[idx] == KEEP
            p[fixed] = self.p0[fixed]
        return p, live

    def set(self, t):
        p, live = self.pose(t)
        f = np.ascontiguousarray(self.tri[live[self.fpart]])
        engine().setup(len(p), p.ctypes.data, len(f), f.ctypes.data)
        self.keep = (p, f)

    def render(self, t, w=640, samples=2, ao=2, proof=False):
        self.set(t)
        cam = camera(self.i, t, proof)
        h = w * 9 // 16
        result = np.empty((h, w, 4), "f")
        engine().picture(w, h, samples, ao, cam.ctypes.data, result.ctypes.data)
        return Image.fromarray((result[:, :, :3] * 255 + 0.5).astype("u1"))


if __name__ == "__main__":
    import sys

    path = ROOT / sys.argv[1]
    path.mkdir(exist_ok=True, parents=True)
    w, s, ao = map(int, sys.argv[2:5])
    for i in (int(n) - 1 for n in sys.argv[5]):
        b = perf_counter()
        pair = Match(i)
        for t in [0, 1]:
            image = pair.render(t, w, s, ao)
            image.save(path / f"{i + 1}{t}.jpg", quality=94, subsampling=0)
        print(names[i], round(perf_counter() - b, 2), flush=True)
