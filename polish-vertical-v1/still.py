import sys, time
from pathlib import Path
from PIL import Image
from stage import keys, make


def render(rev, width, samples, out, names):
    Path(out).mkdir(exist_ok=True)
    for name in names:
        t = time.monotonic()
        st = make(name)
        img = st.frame(119, width, samples, rev)
        Image.fromarray(img).save(Path(out) / (name + ".jpg"), quality=96, subsampling=0)
        print(name, st.seconds, round(time.monotonic() - t, 2), flush=True)


if __name__ == "__main__":
    render(*map(int, sys.argv[1:4]), sys.argv[4], sys.argv[5:] or keys)
