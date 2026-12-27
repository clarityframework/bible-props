import zipfile
from pathlib import Path
import csv
import hashlib

root = Path(__file__).resolve().parent
out = root / "work" / "review"
archive = root / "preview" / "visions-v2.zip"
expected = "78a0ad8a7644ee549b1e52fecab8f6bf13cb16418fa38ff93bd6ff8c5bf8aa88"
reference = root / "work" / "previous.zip"
if reference.is_file():
    assert hashlib.sha256(reference.read_bytes()).hexdigest() == expected
shots = list(csv.DictReader((root / "views.csv").open()))
films = list(csv.DictReader((root / "motion.csv").open()))
assert len(shots) == 48 and len({r["image"][:-5] for r in shots}) == 24
assert len(films) == 4 and all(
    int(r["frames"]) == 144
    and int(r["jumps"]) == int(r["flashes"]) == 0
    and int(r["cycles_in_1s"]) < 3
    for r in films
)
raw = list(csv.DictReader((root / "raw_motion.csv").open()))
assert len(raw) == 4 and sorted(a["scene"] for a in raw) == sorted(
    a["scene"] for a in films
)
assert all(
    int(r["frames"]) == 144
    and int(r["jumps"]) == int(r["flashes"]) == 0
    and int(r["cycles_in_1s"]) < 3
    for r in raw
)
assert len(list(root.glob("*.part.json"))) == 6
with zipfile.ZipFile(
    archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=8
) as z:
    z.write(root / "work" / "before" / "views.csv", "before/views.csv")
    for p in sorted(root.glob("*.part.json")):
        z.write(p, p.name)
    for name in [
        "raw_motion.csv",
        "raw_frames.csv",
        "comparison.csv",
        "elements.csv",
        "baseline.sha256",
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
        z.write(root / "work" / "before" / row["image"], "before/" + row["image"])
    for row in films:
        name = row["scene"] + ".mp4"
        z.write(out / name, name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    print(len(z.namelist()), "files", archive.stat().st_size, "bytes")
assert archive.stat().st_size <= 25_000_000
