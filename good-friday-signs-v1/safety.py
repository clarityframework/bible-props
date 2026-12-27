"""Numerical screens of the decoded review films. These cannot certify medical safety."""

import csv
from pathlib import Path

import numpy as np

from movie import FPS, SECONDS
from noon import light


def check(name):
    data = np.loadtxt(Path("measured") / (name + ".csv"), delimiter=",", skiprows=1)
    assert data.shape == (SECONDS[name] * FPS, 9)
    assert np.array_equal(data[:, 0], np.arange(len(data))) and np.isfinite(data).all()
    # A single large transition is enough to fail this check, even without a return.
    large, red = data[:, 7:].max(0)
    assert large < 0.10 and red < 0.10
    luma = data[:, 4]
    assert np.max(abs(np.diff(luma))) < 0.1
    # Search for substantial reversals of the frame mean separated by <= 1 second.
    up = np.zeros(len(luma), bool)
    down = up.copy()
    for i in range(1, FPS + 1):
        d = luma[i:] - luma[:-i]
        up[i:] |= d > 0.1
        down[i:] |= d < -0.1
    flashes = sum(
        np.count_nonzero((up[i:] & down[:-i]) | (down[i:] & up[:-i]))
        for i in range(1, FPS + 1)
    )
    assert flashes == 0
    values = {
        "name": name,
        "frames": len(data),
        "peak_transition_pct": round(100 * large, 5),
        "peak_saturated_red_pct": round(100 * red, 5),
        "global_reversals": flashes,
        "peak_step": round(np.max(abs(np.diff(luma))), 7),
    }
    if name == "noon":
        columns = [
            "code",
            "sky_code",
            "floor_code",
            "linear",
            "sky_linear",
            "floor_linear",
        ]
        losses = 100 * (1 - data[FPS:, 1:7] / data[:-FPS, 1:7])
        assert np.max(losses) <= 3.0, losses.max(0)
        for k, v in zip(columns, losses.max(0), strict=True):
            values[k + "_max_drop_pct"] = round(v, 6)
        profile = np.array([light(i / FPS) for i in range(len(data))])
        assert np.all(np.diff(profile) <= 0)
        values["input_drop_pct"] = round(
            100 * np.max(1 - profile[FPS:] / profile[:-FPS]), 6
        )
        assert values["input_drop_pct"] <= 3
    return values


def write():
    stats = [check(k) for k in SECONDS]
    with open("measured/summary.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=list(stats[2]), lineterminator="\n")
        w.writeheader()
        w.writerows(stats)
    for item in stats:
        print(item)


if __name__ == "__main__":
    write()
