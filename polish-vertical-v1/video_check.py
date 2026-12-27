"""Measure both source frames and decoded movies. 8-bit display luma."""

from pathlib import Path
import csv
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent


def frames(name, decode):
    if not decode:
        for i in range(120):
            yield cv2.imread(str(ROOT / f"work/film/{name}/{i:03}.png"))
    else:
        stream = cv2.VideoCapture(str(ROOT / f"work/{name}.mp4"))
        assert stream.isOpened() and stream.get(cv2.CAP_PROP_FPS) == 24.0
        while True:
            ok, frame = stream.read()
            if not ok:
                break
            yield frame
        stream.release()


def audit(k, decode):
    previous = before = None
    flashes = jumps = 0
    d1 = d2 = switched = maximum = 0.0
    for count, bgr in enumerate(frames(k, decode), 1):
        assert bgr is not None and bgr.shape == (1920, 1080, 3)
        y = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.int16)
        if previous is not None:
            delta = y - previous
            maximum = max(maximum, abs(delta.mean()))
            d1 = max(d1, abs(delta).mean())
            if before is not None:
                flips = ((delta > 25) & (before < -25)) | ((delta < -25) & (before > 25))
                fraction = flips.mean()
                switched = max(switched, fraction)
                flashes += int(fraction > 0.05)
                residual = abs(delta - before).mean() / 2
                d2 = max(d2, residual)
                jumps += int(residual > 2)
            before = delta
        previous = y
    assert count == 120 and d1 > 0.001 and flashes == 0 and jumps == 0 and maximum < 3
    return [
        k,
        "mp4" if decode else "png",
        count,
        24,
        round(maximum, 5),
        round(d1, 5),
        round(d2, 5),
        round(switched, 6),
        flashes,
        jumps,
    ]


if __name__ == "__main__":
    rows = [audit(k, mode) for mode in (False, True) for k in ("tomb", "candle")]
    with open(ROOT / "checks/video.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "set source frames fps max_mean_change max_pixel_mae max_return max_reversal_area flashes jumps".split()
        )
        w.writerows(rows)
    for row in rows:
        print(*row)
