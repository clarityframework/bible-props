"""Compare the fixed-camera optimisation to the complete light transport calculation."""

import parts
import numpy as np


def check(w=416):
    s = parts.load("nave")
    assert len(s.meta["lighting"]) == 121
    for t in (0.0, 1.5833333, 3.5, 119 / 24):
        s.now = t
        direct = np.float32(s.render("nave", w, 3, 6))
        fast = np.float32(s.render("nave", w, 3, 6, cache=True))
        err = abs(direct - fast)
        print(
            t, "mean absolute code difference", err.mean(), "max", err.max(), flush=True
        )
        assert err.mean() < 0.005 and err.max() <= 1


if __name__ == "__main__":
    check()
