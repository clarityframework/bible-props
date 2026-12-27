"""Perspective camera, temperature presets and a stationary inside-glass water layer."""

import argparse
import csv
import ctypes as ct
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image

from mesh import V, Z, rgb, smooth, unit
from site_model import LIGHTS, WARM, building, car, grounds

VIEWS = {
    "lot": ((-3.64, -6.128, 1.13), (1.34, 4.61, 2.62), 77, 0),
    "backseat": ((0.017, -0.613, 1.094), (0.83, 11.0, 1.35), 84, 0),
    "glass": ((-0.283, 0.034, 1.045), (1.8, 11.22, 1.84), 66, 0),
    "door": ((-4.511, -1.63, 1.11), (-0.13, -0.105, 0.819), 66, 29),
    "above": ((0.318, 0.361, 1.073), (4.65, 22.0, 20.68), 72, 0),
    "tyre": ((-1.82, -2.356, 0.311), (-0.748, -1.317, 0.309), 46, 0),
    "seat": ((-0.11, 0.192, 0.97), (0.403, -0.068, 0.657), 69, 0),
    "pocket": ((-0.409, 0.065, 0.778), (-0.835, 0.34, 0.459), 54, 13),
    "canopy": ((-1.02, 12.16, 1.37), (2.186, 20.66, 1.443), 73, 0),
    "leaves": ((1.97, -0.895, 2.591), (0.02, 0.406, 1.12), 56, 0),
}
HOURS = {"2340": 0, "0500": 1, "0525": 2}


class Stage:
    def __init__(self, parts=None):
        self.parts = parts or [grounds(), building(), car()]
        self.state = None
        p = ct.c_void_p
        i = ct.c_int
        self.lib = ct.CDLL(str(Path(__file__).with_name("libsite.so").resolve()))
        self.lib.render.argtypes = [p, i, p, i, p, p, ct.c_float, i, i, i, p, p]

    def pack(self, door):
        if self.state == door:
            return
        vertices = []
        faces = []
        materials = {}
        offset = 0
        for model in self.parts:
            for piece in model.posed({"Door_L_front": door}):
                m = piece.mat
                p = piece.p
                k = materials.setdefault(m, len(materials))
                vertices.append(np.column_stack((p, piece.n, np.full(len(p), k))))
                faces.append(piece.f + offset)
                offset += len(p)
        self.v = np.ascontiguousarray(np.concatenate(vertices), "f")
        self.f = np.ascontiguousarray(np.concatenate(faces), "i")
        self.m = np.ascontiguousarray(
            [
                [*(V(rgb(m.color)) ** 2.2), m.rough, m.metal, m.mode, m.glow]
                for m in materials
            ],
            "f",
        )
        if (
            self.v.shape[1] != 7
            or self.f.max() >= len(self.v)
            or self.f.min() < 0
            or not np.isfinite(self.v).all()
        ):
            raise ValueError("Bad geometry")
        self.state = door

    def draw(self, shot, hour=0, w=1920, aa=2, door=None):
        eye, target, fov, angle = VIEWS[shot] if isinstance(shot, str) else shot
        self.pack(angle if door is None else door)
        eye = V(eye)
        d = unit(target - eye)
        right = unit(np.cross(d, Z))
        up = np.cross(right, d)
        pitch = 2 * np.tan(np.deg2rad(fov) * 0.5) / w
        h = round(w * 9 / 16)
        cfg = np.ascontiguousarray(
            [eye, d, right * pitch, up * pitch, *LIGHTS, *WARM], "f"
        )
        img = np.zeros((h, w, 3), "uint8")
        fog = np.zeros_like(img, dtype="f")

        def ptr(a):
            return a.ctypes.data

        if self.lib.render(
            ptr(self.v),
            len(self.v),
            ptr(self.f),
            len(self.f),
            ptr(self.m),
            ptr(cfg),
            hour,
            w,
            h,
            aa,
            ptr(img),
            ptr(fog),
        ):
            raise RuntimeError("Renderer initialization failed")
        return img, fog


class Moisture:
    """Glass-space condensation. The image behind the surface stays fixed."""

    def __init__(self, image, mask):
        self.base = image
        self.where = mask[:, :, 2] > 0
        self.clear = image[self.where].astype("f")
        x, y, light = mask[self.where].T
        if not len(x):
            self.front = x
            return
        # Surface-local irregularity at four spatial scales.
        rng = np.random.default_rng(421)

        def field(fx, fy):
            a = (x + 1) * fx
            b = y * fy
            grid = rng.normal(size=(int(b.max() + 3), int(a.max() + 3))).astype("f")
            i = a.astype("i")
            j = b.astype("i")
            u = smooth(0.0, 1.0, a - i).astype("f")
            v = smooth(0.0, 1.0, b - j).astype("f")
            return ((1 - u) * grid[j, i] + u * grid[j, i + 1]) * (1 - v) + (
                (1 - u) * grid[j + 1, i] + u * grid[j + 1, i + 1]
            ) * v

        broad = field(6, 9)
        streak = field(105, 12)
        speck = field(452, 415)
        a = (x + 0.38) * 0.82
        b = (y - 1.014) * 1.56
        front = np.sqrt(a * a + b * b)
        front += 0.067 * broad + 0.016 * field(42, 47) + 0.012 * streak + 0.008 * speck
        self.front = np.maximum(front, 0.0).astype("f")
        # A dry arc left by a partial wipe on the inside.
        band = abs(np.hypot(0.82 * (x + 0.38), y - 1.389) - 0.624 + 0.002 * streak)
        dry = smooth(0.026, 0.049, band)
        self.opacity = np.clip(
            (0.752 + 0.034 * streak + 0.026 * speck + 0.039 * broad)
            * (0.83 + 0.17 * dry),
            0.3,
            0.922,
        )
        # Stationary small beads refract the light. Their coverage follows
        # the advancing front rather than randomising from frame to frame.
        u = (x + 1) * 128
        v = y * 164
        table = rng.random((232, 270, 3), dtype=np.float32)
        j, k = u.astype("i"), v.astype("i")
        q = table[k, j]
        dx = u - j - 0.21 - 0.58 * q[:, 0]
        dy = v - k - 0.21 - 0.58 * q[:, 1]
        r = np.hypot(dx, dy)
        beads = (1 - smooth(0.085, 0.207, r)) * smooth(0.716, 1.0, q[:, 2])
        grain = rng.normal(size=len(x)).astype("f")
        self.opacity = np.clip(
            self.opacity - 0.31 * beads + 0.014 * grain, 0, 0.97
        ).astype("f")
        lum = (
            light * (1 + 0.029 * streak + 0.032 * speck + 0.036 * broad + 0.016 * grain)
            + beads * dy * 3.2
        )
        self.white = (lum[:, None] * V([169, 185, 196], dtype="f")).clip(95, 248)

    def coverage(self, t):
        return smooth(0.0, 0.232, 1.223 * t - self.front)

    def frame(self, t):
        if not 0 <= t <= 1:
            raise ValueError("Fog range is 0 to 1")
        if not t or not len(self.front):
            return self.base
        image = self.base.copy()
        w = (self.coverage(t) * self.opacity)[:, None]
        image[self.where] = np.clip(
            self.clear + (self.white - self.clear) * w + 0.5, 0, 255
        )
        return image


def movie(layer, path):
    h, w, _ = layer.base.shape
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        "24",
        "-i",
        "pipe:0",
        "-an",
        "-vcodec",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "fast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-map_metadata",
        "-1",
        str(path),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as p:
        previous = 0
        for i in range(96):
            t = float(smooth(0, 95, i))
            coverage = layer.coverage(t).mean()
            if not previous <= coverage <= 1:
                raise RuntimeError("Invalid glass coverage")
            p.stdin.write(layer.frame(t).tobytes())
            previous = coverage
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError("Encoding failed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("directory", type=Path)
    ap.add_argument("--view", choices=list(VIEWS))
    ap.add_argument("--hour", choices=list(HOURS), default="2340")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--aa", type=int, default=3)
    ap.add_argument("--fog", type=float)
    ap.add_argument("--open", type=float)
    ap.add_argument("--video", action="store_true")
    args = ap.parse_args()
    if args.width % 32 or args.width < 320 or not 1 <= args.aa <= 8:
        ap.error("Width must be a multiple of 32. Use 1 to 8 samples per axis.")
    if args.open is not None and not 0 <= args.open <= 62:
        ap.error("Opening range is 0 to 62 degrees")
    root = args.directory
    root.mkdir(exist_ok=True, parents=True)
    shots = list(VIEWS)
    times = [(k, h) for k in shots[:5] for h in HOURS] + [
        (k, "2340") for k in shots[5:]
    ]
    if args.view:
        times = [(args.view, args.hour)]
    start = time.perf_counter()
    stage = Stage()
    setup = time.perf_counter() - start
    with open(root / "timing.csv", "x", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["shot", "hour", "width", "samples_per_axis", "seconds"])

        def log(n, t):
            elapsed = round(time.perf_counter() - t, 3)
            writer.writerow([n, hour, args.width, args.aa, elapsed])
            out.flush()
            print(n, hour, elapsed, flush=True)

        hour = ""
        writer.writerow(["assemble", "", args.width, args.aa, round(setup, 3)])
        for shot, hour in times:
            path = root / f"{shot}_{hour}.jpg"
            t = time.perf_counter()
            raw, mask = stage.draw(shot, HOURS[hour], args.width, args.aa, args.open)
            fog = (0.623 if shot == "glass" else 0.0) if args.fog is None else args.fog
            video = shot == "glass" and (args.video or not args.view and hour == "2340")
            layer = Moisture(raw, mask) if video or fog else None
            img = layer.frame(fog) if layer else raw
            with path.open("xb") as f:
                Image.fromarray(img).save(f, format="JPEG", quality=94, subsampling=0)
            log(shot, t)
            if video:
                t = time.perf_counter()
                movie(layer, root / "condensation.mp4")
                log("condensation", t)


if __name__ == "__main__":
    main()
