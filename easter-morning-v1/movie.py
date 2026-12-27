"""Measure the sweep with a locked camera. Moving shadows are evaluated anew for every frame."""

from shoot import *
import subprocess as sp

OUT = ROOT / "work" / "gallery"
W, H = 768, 432
FPS = 24
DURATION = 19
N = FPS * DURATION
films = ["jamb", "linen"]


def make_movie(key, crf=17):
    init("opening")
    v = frames["opening"][6 + films.index(key)]
    setup(v, W, 26, 2)
    OUT.mkdir(exist_ok=True, parents=True)
    result = OUT / (key + ".mp4")
    begin = time.monotonic()
    log = []
    with sp.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-s",
            f"{W}x{H}",
            "-pix_fmt",
            "rgb24",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "medium",
            "-crf",
            str(crf),
            "-movflags",
            "+faststart",
            str(result),
        ],
        stdin=sp.PIPE,
    ) as proc:
        for j, t in enumerate(lin(0, 1, N - 1)):
            frame = render("opening", "beam", W, t, 4)
            proc.stdin.write(frame)
            if j % 48 == 0:
                print(key, j, round(time.monotonic() - begin, 2), flush=True)
    assert proc.returncode == 0


if __name__ == "__main__":
    for k in sys.argv[1:] or films:
        make_movie(k)
