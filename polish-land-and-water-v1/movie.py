from draw import *
import subprocess as sp

W, H, FPS, N, DURATION = 1024, 576, 24, 120, 5
OUT = ROOT / "work"
films = ["galilee", "jordan"]


def movie(k):
    s = Room(k, 3)
    prepare(s, W, 2, 6)
    ini = time.perf_counter()
    with sp.Popen(
        [
            "ffmpeg",
            "-loglevel",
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
            "-preset",
            "fast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(OUT / (k + ".mp4")),
        ],
        stdin=sp.PIPE,
    ) as ff:
        for j in range(N):
            frame = paint(s, W, j / FPS, 3)
            ff.stdin.write(frame.tobytes())
            if j % 24 == 0:
                print(k, j, round(time.perf_counter() - ini, 2), flush=True)
    assert ff.returncode == 0


if __name__ == "__main__":
    for k in sys.argv[1:] or films:
        movie(k)
