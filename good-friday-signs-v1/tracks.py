"""Reproducible 24 Hz control point tracks. No frame sampling for cloth motion checks."""

import json
from pathlib import Path

import numpy as np

import curtain
import noon
import split
import tremor
from mesh import X, ry
from movie import FPS, SECONDS


def time(name):
    return np.arange(SECONDS[name] * FPS, dtype="d") / FPS


def cloth_points(t, level=2, seed=87):
    front = []
    tips = []
    for side in [-1, 1]:
        p = curtain.cloth(t, level, seed, side)
        paths, _r = curtain.thread_path(p, t, level, seed, side)
        front.append(p)
        tips.append(paths[:, -1])
    return np.stack(front), np.stack(tips)


def room(t, level, seed):
    a, b, c, _w, pan = tremor.motion(t, level)
    pivot = tremor.PIVOT + X * 0.218 * np.sign(b)
    seat = vtx(tremor.chair(seed), 25)
    seat = pivot + (seat - tremor.PIVOT - X * 0.218 * np.sign(b)) @ ry(b).T
    listener = vtx(tremor.listener(seed), 62)
    z = listener[:, 2]
    lean = tremor.smooth(0.146, 1.52, z) * c
    listener += tremor.xyz(lean * z, 0.147 * lean * z, -0.45 * lean * lean * z)
    return {
        "jar": tremor.water(t, level),
        "lamp": tremor.ANCHOR + vtx(tremor.hanging(seed), 28) @ ry(a).T,
        "chair": seat,
        "person": listener,
        "look": tremor.camera(t, level, True)[1],
        "angles": [a, b, c, pan],
    }


def vtx(packed, k):
    return packed[0][::k, :3].astype(float)


def rock(t, level, seed):
    rims = np.stack(
        [split.plate(split.rest(side, seed), t, side, level)[:, 0] for side in (-1, 1)]
    )
    p, r, rot = split.fall(t, level, seed)
    cloud = split.cloud(t, level, seed)
    return {
        "rims": rims,
        "stones": p,
        "radii": r,
        "spin": rot,
        "dust": cloud[::2],
        "dust_shape": cloud[1::2],
    }


def inspect(path):
    # Keep all components, including reversals smaller than a visible pixel.
    assert np.isfinite(path).all()
    delta = np.diff(path, axis=0)
    speed2 = np.einsum("...i,...i->...", delta, delta)
    prev, nxt = delta[:-1], delta[1:]
    reverse = np.einsum("...i,...i->...", prev, nxt) < -0.75 * np.sqrt(
        speed2[1:] * speed2[:-1]
    )
    jumps = np.count_nonzero(reverse & (np.minimum(speed2[1:], speed2[:-1]) > 0.01**2))
    # Alternating velocity over consecutive short steps, in any of the three axes.
    chatter = 0
    for lag in [1, 2]:
        h = path[lag:] - path[:-lag]
        flip = h[lag:] * h[:-lag] < -(0.0005**2)
        chatter += np.count_nonzero(flip[lag:] & flip[:-lag])
    rest = np.max(abs(path[-12:] - path[-1]))
    return {
        "one_frame": int(jumps),
        "tremble": int(chatter),
        "rest_mm": float(rest * 1000),
        "max_step_m": float(np.sqrt(speed2.max())),
        "max_accel_m_s2": float(np.linalg.norm(nxt - prev, axis=-1).max() * FPS**2),
    }


def build(level, seed=87):
    p = Path("points")
    p.mkdir(exist_ok=True)
    rows = [cloth_points(t, level, seed) for t in time("whole")]
    assert all(
        np.array_equal(a, b)
        for pair, t in zip(rows, time("whole"), strict=True)
        for a, b in zip(pair, cloth_points(t, level, seed), strict=True)
    )
    report = {}
    data = {"t": time("whole"), "seed": seed, "level": level}
    for j, k in enumerate(["cloth", "ends"]):
        points = np.stack([r[j] for r in rows]).astype("f")
        report[k] = inspect(points)
        print(level, k, report[k], flush=True)
        if j == 0:
            separation = points[:, 1, :, 0, 0] - points[:, 0, :, 0, 0]
            assert np.min(separation) >= -1e-6
            starts = np.argmax(separation > 0.01, axis=0)
            assert starts[0] < starts[-1] and starts[-1] < len(points) - 1
            report["tear_over_1cm"] = [int(starts[0]), int(starts[-1])]
        # Store first frame and successive deltas, accumulated as signed integer mm.
        mm = np.rint(points * 1000)
        assert np.abs(mm).max() < 32767
        data[k + "_delta_mm"] = np.diff(
            mm, axis=0, prepend=np.zeros_like(mm[:1])
        ).astype("<i2")
        assert (
            np.abs(np.cumsum(data[k + "_delta_mm"], 0) * 0.001 - points).max()
            < 0.000502
        )
    del points, rows
    for name, fn in [("split", rock), ("fixed", room)]:
        data[name + "_t"] = time(name)
        seq = [fn(t, level, seed) for t in time(name)]
        repeat = [fn(t, level, seed) for t in time(name)]
        for k in seq[0]:
            data[k] = np.stack([r[k] for r in seq]).astype("f")
            assert np.isfinite(data[k]).all()
            assert all(
                np.array_equal(a[k], b[k]) for a, b in zip(seq, repeat, strict=True)
            )
    data["noon_t"] = time("noon")
    data["irradiance"] = np.array([noon.light(t, level) for t in time("noon")])
    report["max_loss_pct"] = float(
        100 * np.max(1 - data["irradiance"][FPS:] / data["irradiance"][:-FPS])
    )
    assert report["max_loss_pct"] <= 3 and np.max(np.diff(data["irradiance"])) <= 0
    np.savez_compressed(p / f"level{level}.npz", **data)
    print(report, flush=True)
    for k in ["cloth", "ends"]:
        assert (
            report[k]["one_frame"] == 0
            and report[k]["tremble"] == 0
            and report[k]["rest_mm"] == 0
        )
    return report


if __name__ == "__main__":
    results = [build(l) for l in (1, 2, 3)]
    Path("points/checks.json").write_text(json.dumps(results, indent=2) + "\n")
