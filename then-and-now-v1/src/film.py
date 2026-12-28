"""Produce three seven-second clips and analyse both sides of the codec."""

from match import *
import subprocess as sp
import sys
from measure import analyse
import json

COUNT = 168


def frames(i, root):
    for folder in ("work", "preview", "checks"):
        (root / folder).mkdir(exist_ok=True)
    scene = Match(i)
    name = names[i]
    w = 960
    raw = root / "work" / f"take-{name}.rgb"
    out = root / "preview" / (name + ".mp4")
    with raw.open("wb") as fh:
        for j in range(COUNT):
            im = scene.render(j / (COUNT - 1), w, 3, 2)
            if j % 12 == 0 or j == COUNT - 1:
                print(name, j, flush=True)
                im.save(root / "work" / f"{name}{j}.jpg", quality=94, subsampling=0)
            fh.write(im.tobytes())
    ff = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    sp.run(
        ff
        + [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "960x540",
            "-r",
            "24",
            "-i",
            str(raw),
            "-an",
            "-vcodec",
            "libx264",
            "-threads",
            "3",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "19",
            "-preset",
            "medium",
            "-movflags",
            "+faststart",
            "-map_metadata",
            "-1",
            str(out),
        ],
        check=True,
    )
    analyse(raw)
    (root / "checks" / (name + "-raw.json")).write_bytes(
        raw.with_suffix(".json").read_bytes()
    )
    raw = root / "work" / "decoded.rgb"
    sp.run(
        ff + ["-i", str(out), "-f", "rawvideo", "-pix_fmt", "rgb24", str(raw)],
        check=True,
    )
    analyse(raw)
    (root / "checks" / (name + "-mp4.json")).write_bytes(
        raw.with_suffix(".json").read_bytes()
    )


if __name__ == "__main__":
    for i in sys.argv[1] if len(sys.argv) > 1 else "146":
        frames(int(i) - 1, ROOT)
