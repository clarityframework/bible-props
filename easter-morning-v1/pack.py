from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parent
files = sorted((root / "work" / "gallery").glob("*.jpg"))
assert len(files) == 25
files += [root / "work" / "gallery" / (name + ".mp4") for name in ["jamb", "linen"]]
files += [
    root / name
    for name in [
        "index.html",
        "README.md",
        "資料.md",
        "直し方.md",
        "motion.csv",
        "beam.csv",
        "walk.csv",
        "soles.csv",
        "views.csv",
        "frames.csv",
    ]
]
(root / "preview").mkdir(exist_ok=True)
p = root / "preview" / "morning.zip"
with ZipFile(p, "w", ZIP_DEFLATED) as z:
    for f in files:
        z.write(f, f.name)
with ZipFile(p) as z:
    assert z.testzip() is None
print(p.name, p.stat().st_size)
assert p.stat().st_size <= 25000000
