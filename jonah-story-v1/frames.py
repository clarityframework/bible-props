"""Measure consecutive decoded frames. Only local MP4 files are read."""

import sys
from pathlib import Path

import cv2
import numpy as np


def inspect(path):
    if not path.is_file() or path.suffix != ".mp4":
        raise ValueError(path)
    cap = cv2.VideoCapture(str(path.resolve()))
    assert cap.isOpened() and cap.get(cv2.CAP_PROP_FPS) == 24
    means = []
    events = []
    red = []
    prev = None
    rr = None
    sign = None
    direction = None
    peak = 0
    while True:
        ok, im = cap.read()
        if not ok:
            break
        assert im.shape == (720, 1280, 3)
        rgb = im[:, :, ::-1].astype("f") / 255
        Y = rgb @ np.array([0.2126, 0.7152, 0.0722], "f")
        R = rgb[:, :, 0] - np.maximum(rgb[:, :, 1], rgb[:, :, 2])
        means.append(float(Y.mean()))
        if prev is not None:
            a = Y - prev
            peak = max(peak, float(np.mean(np.abs(a))))
            now = np.where((abs(a) > 0.1) & (np.minimum(Y, prev) < 0.8), np.sign(a), 0)
            rnow = np.where(abs(R - rr) > 0.17, np.sign(R - rr), 0)
            if sign is not None:
                events.append(float(np.mean(now * sign < 0)))
                red.append(float(np.mean(rnow * direction < 0)))
            sign = now
            direction = rnow
        prev = Y
        rr = R
    cap.release()
    assert (
        len(means) == 120
        and max(red) < 0.01
        and max(events) < 0.01
        and np.max(np.abs(np.diff(means))) < 0.015
    )
    print(
        path.stem,
        len(means),
        "first,last",
        means[0],
        means[-1],
        "mean shift",
        max(abs(np.diff(means))),
        "MAD",
        peak,
        "opposed pixels",
        max(events),
        "red",
        max(red),
    )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Pass local clips")
    for f in sys.argv[1:]:
        inspect(Path(f))
