import zipfile
from pathlib import Path
import csv
import json

root = Path(__file__).resolve().parent
out = root / "work" / "review"
archive = root / "preview" / "visions.zip"
shots = list(csv.DictReader((root / "views.csv").open()))
films = list(csv.DictReader((root / "motion.csv").open()))
assert len(shots) == 48 and len({r["image"][:-5] for r in shots}) == 24
assert len(films) == 4 and all(
    int(r["frames"]) == 144 and int(r["jumps"]) == int(r["flashes"]) == 0 and int(r["cycles_in_1s"]) < 3
    for r in films
)
with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=8) as z:
    for name in [
        "文と形.md",
        "直し方.md",
        "README.md",
        "motion.csv",
        "frames.csv",
        "views.csv",
        "placements.csv",
        "samples.csv",
        "wings.csv",
        "occlusion.csv",
        "feathers.csv",
        "bones.json",
    ]:
        z.write(root / name, name)
    z.write(root / "blind.html", "index.html")
    for row in shots:
        z.write(out / row["image"], row["image"])
    for row in films:
        name = row["scene"] + ".mp4"
        z.write(out / name, name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    print(len(z.namelist()), "files", archive.stat().st_size, "bytes")
assert archive.stat().st_size <= 25_000_000
