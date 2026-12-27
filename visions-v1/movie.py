"""Render all 144 frames independently from their 3-D geometry."""

from render import *
import subprocess as sp

OUT = ROOT / "work" / "review"
W, H = 896, 504
films = ["visit", "court", "deep", "doors"]


def make_movie(key, crf=18, reuse=False):
    OUT.mkdir(exist_ok=True, parents=True)
    path = ROOT / "work" / (key + ".rgb")
    if not reuse:
        world = World(key)
        with path.open("wb") as f:
            for i in range(N):
                t = i / FPS
                world.render(t, *camera(key, t), w=W, aa=3).tofile(f)
                if i % 24 == 23:
                    print(key, i + 1, flush=True)
    assert path.stat().st_size == W * H * 3 * N
    result = OUT / (key + ".mp4")
    sp.run(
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
            str(path),
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "slow",
            "-crf",
            str(crf),
            "-movflags",
            "+faststart",
            str(result),
        ],
        check=True,
    )
    print(result.name, result.stat().st_size, flush=True)


if __name__ == "__main__":
    for k in sys.argv[1:] or films:
        make_movie(k)
