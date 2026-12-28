"""Collect only reviewed media and run length, location and byte checks."""

from export import ROOT, names
import json
from PIL import Image
import zipfile, subprocess


def read(name):
    return json.loads((ROOT / "checks" / f"{name}.json").read_text(encoding="utf-8"))


def pack():
    folder = ROOT / "preview"
    files = [
        folder / "index.html",
        ROOT / "資料.md",
        ROOT / "検査.md",
        ROOT / "LICENSE",
    ]
    for site in names:
        report = read(site)
        assert report["registration"]["max_px"] <= 3
        assert report["registration"]["frames"] == 168
        assert len(report["parts"]) == 2
        for row in report["parts"]:
            assert row["foot_mm"] <= 10 and row["view_min_m"] >= 0.30
            assert (
                (ROOT / "models" / (row["file"] + ".glb")).stat().st_size
                == row["bytes"]
                < 30_000_000
            )
        for suffix in ("then", "now", "evidence"):
            pic = folder / f"{site}-{suffix}.jpg"
            with Image.open(pic) as img:
                assert img.size == (
                    (1440, 1060) if suffix == "evidence" else (1920, 1080)
                )
                img.verify()
            files.append(pic)
    for site in ("south", "pool", "lyon"):
        path = folder / (site + ".mp4")
        for suffix in ("raw", "mp4"):
            d = read(site + "-" + suffix)
            assert d["frames"] == 168 and d["fps"] == 24 and d["max_Y_step"] < 0.045
            assert all(
                d[q] == 0 for q in ["flashes", "red_flashes", "returns", "jumps"]
            )
        info = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-loglevel",
                    "error",
                    "-show_streams",
                    "-of",
                    "json",
                    str(path),
                ]
            )
        )
        (stream,) = info["streams"]
        assert (
            stream["width"],
            stream["height"],
            stream["r_frame_rate"],
            stream["nb_frames"],
        ) == (960, 540, "24/1", "168")
        assert float(stream["duration"]) == 7.0
        files.append(path)
    out = folder / "then-and-now-v1.zip"
    with zipfile.ZipFile(out, "w") as z:
        for p in files:
            entry = zipfile.ZipInfo(p.name, date_time=(2026, 1, 1, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            z.writestr(
                entry,
                p.read_bytes(),
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=6,
            )
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        assert len(files) == len(z.namelist()) == 28
        for p in files:
            assert z.read(p.name) == p.read_bytes()
    assert out.stat().st_size <= 25_000_000
    print(out.name, len(files), out.stat().st_size)


if __name__ == "__main__":
    pack()
