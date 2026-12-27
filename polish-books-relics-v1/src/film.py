"""Move one lamp for 120 frames. Static components are shared per primary sample."""

import sys
import numpy as np
from render import Stage, grade
from views import lamp
from pathlib import Path


def verify(job, root):
    st = Stage(job, 0, root)
    assert len(st.lights) == 1
    for i in (0, 23, 60, 87, 119):
        st.now = i / 24
        a = st.linear(job, 384, 3, 5, 1 if i == 0 else 2)
        b = st.linear(job, 384, 3, 5, 0)
        diff = float(abs(a - b).max())
        print(job, i, diff, file=sys.stderr)
        assert diff < 0.0001


def run(job):
    st = Stage(job, 0)
    for i in range(120):
        st.now = i / 24
        assert np.allclose(
            lamp(job, st.meta["version"], st.now), st.meta["lamps"][0]["path"][i]
        )
        image = grade(st.linear(job, 1280, 4, 9, 1 if i == 0 else 2))
        sys.stdout.buffer.write(image.tobytes())
        if i % 16 == 0:
            print(job, i, file=sys.stderr, flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        verify(sys.argv[1], Path(sys.argv[2]))
    else:
        run(sys.argv[1])
