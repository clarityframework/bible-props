"""Pack registered renders as an offline gallery. No processing except WebP encoding."""

from compare import ROOT, SHOTS, FRAMES, HOURS, schedule
from verify import write
from pathlib import Path
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import json
import sys

CACHE = ROOT / "work" / "web"
SIDES = ("before", "after")
DOCS = [
    "資料.md",
    "弱い所.md",
    "views.csv",
    "district.csv",
    "changes.csv",
    "geometry.csv",
    "baseline.csv",
    "support.csv",
    "coverage.csv",
    "route.csv",
    "animal_stand.csv",
    "standing.csv",
    "focus.csv",
    "measure.csv",
    "walk.csv",
    "timing.csv",
    "audit.csv",
]


def frames():
    for name in FRAMES:
        for h in schedule(name):
            for side in SIDES:
                yield Path(side) / f"{name}-{h}.webp"


def compress(job):
    rel, q = job
    src = (ROOT / "work" / rel).with_suffix(".png")
    target = CACHE / rel
    if target.exists() and target.stat().st_mtime_ns > src.stat().st_mtime_ns and q == 91:
        return target.stat().st_size
    with Image.open(src) as im:
        assert im.size == (1440, 810) and im.mode == "RGB"
        im.save(target, quality=q, method=5)
    return target.stat().st_size


def encode(q):
    for d in SIDES:
        (CACHE / d).mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(4) as pool:
        sizes = list(pool.map(compress, [(f, q) for f in frames()]))
    print(len(sizes), sum(sizes), "bytes at Q", q, flush=True)


def pack():
    path = ROOT / "preview" / "jerusalem-1c-v2.zip"
    rows = []
    views = []
    for name, title in FRAMES.items():
        _, _, eye, look, angle, _ = SHOTS[name]
        views.append(dict(id=name, title=title, hours=schedule(name)))
        for h in schedule(name):
            rows.append(
                [name, title, HOURS[h], *eye, *look, angle, *[f"{s}/{name}-{h}.webp" for s in SIDES]]
            )
    write("views", "view title hour eye_x eye_y eye_z look_x look_y look_z fov_deg before after", rows)
    content = (
        (ROOT / "gallery.html").read_text().replace("__VIEWS__", json.dumps(views, ensure_ascii=False))
    )
    with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("index.html", content.encode("utf8"))
        for d in DOCS:
            z.write(ROOT / d, d)
        for rel in frames():
            z.write(CACHE / rel, rel.as_posix(), compress_type=ZIP_STORED)
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == 2 * len(rows) + len(DOCS) + 1
        for f in frames():
            with z.open(f.as_posix()) as fp:
                with Image.open(fp) as im:
                    im.load()
                    assert im.size == (1440, 810)
    print(path, path.stat().st_size, "bytes", len(rows), "pairs")
    assert path.stat().st_size <= 25_000_000


if __name__ == "__main__":
    encode(int(sys.argv[1]) if len(sys.argv) > 1 else 91)
    if "--images" not in sys.argv:
        pack()
