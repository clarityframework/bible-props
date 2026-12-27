"""Recreate a few known frames from the public tables. Use the same build as films.py."""

from pathlib import Path
import numpy as np
import cv2
from stage import make
import sys


def compare(k, indices):
    s = make(k)
    for i in indices:
        frame = s.frame(i, 1080, 4, 3)
        expected = cv2.imread(str(Path("work/film") / k / f"{i:03}.png"))
        assert expected is not None
        error = int(np.max(np.abs(frame.astype("i2") - expected[:, :, ::-1])))
        print(k, i, error, flush=True)
        assert error == 0
    try:
        s.frame(120)
    except ValueError:
        pass
    else:
        raise AssertionError("Frame 120 should fail")
    other = make("storm")
    try:
        s.ids(100)
    except RuntimeError:
        pass
    else:
        raise AssertionError("An older stage must not modify the active scene")


if __name__ == "__main__":
    for key in sys.argv[1:] or ["tomb", "candle"]:
        compare(key, [64, 96, 117] if key == "tomb" else [0, 17])
