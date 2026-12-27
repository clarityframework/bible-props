"""Measure decoded or raw frames at native resolution. No filtering of the source."""

import json, sys
from pathlib import Path
import numpy as np


def analyse(path):
    path = Path(path)
    data = np.memmap(path, np.uint8, "r").reshape((-1, 720, 1280, 3))
    assert len(data) == 120
    totals = []
    pop = []
    flashes = []
    jerk = []
    rgb_jumps = []
    red_area = []
    changes = []
    last = prev = lastRGB = None
    for i, frame in enumerate(data):
        r, g, b = np.moveaxis(np.float32(frame), -1, 0)
        y = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255
        totals.append(float(y.mean()))
        if i:
            d = np.abs(y - last)
            changes.append(float(d.mean()))
            rgb_jumps.append(float(np.mean(abs(frame.astype("f") - lastRGB))) / 255)
            flashes.append(float((d >= 0.1).mean()))
            red_area.append(
                float(
                    (
                        ((r > g * 2.7) & (r > b * 2.7))
                        & (np.abs(r - lastRGB[:, :, 0]) > 24)
                    ).mean()
                )
            )
        if i >= 2:
            # Isolated bright or dark return, plus area-average curvature of the signal.
            fade = (last - prev) * (last - y)
            pop.append(
                float(
                    (
                        (fade > 0) & (np.minimum(abs(last - y), abs(last - prev)) > 0.1)
                    ).mean()
                )
            )
            jerk.append(float(np.mean(abs(last - (prev + y) * 0.5))))
        prev, last = last, y
        lastRGB = frame.astype("f")
    flash = np.array(flashes)
    report = dict(
        frames=len(data),
        fps=24,
        mean_range=[min(totals), max(totals)],
        max_Y_step=max(abs(np.diff(totals))),
        max_area_above_10pct=max(flashes),
        max_saturated_red_area=max(red_area),
        max_one_frame_return_area=max(pop),
        max_mae_to_neighbors=max(jerk),
        peak_rgb_change=max(rgb_jumps),
        flashes=int(np.sum(flash >= 0.25)),
        red_flashes=int(np.sum(np.array(red_area) >= 0.25)),
        returns=int(np.sum(np.array(pop) >= 0.02)),
        jumps=int(np.sum(np.array(jerk) > 0.022) + np.sum(np.array(rgb_jumps) > 0.06)),
    )
    print(path.name, report, flush=True)
    assert max(report[k] for k in ["flashes", "red_flashes", "returns", "jumps"]) == 0
    assert report["max_Y_step"] < 0.045
    path.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    for x in sys.argv[1:]:
        analyse(x)
