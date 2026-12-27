"""Assemble the stand-alone gallery. Verify every image against its camera metadata."""

from previews import *
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from io import BytesIO
from collections import Counter
import csv
from concurrent.futures import ProcessPoolExecutor


def encode(p):
    a = OUT / p
    im = Image.open(a)
    im.load()
    assert im.size == (1440, 810)
    target = ROOT / "work" / "web" / (p + ".webp")
    if not target.exists() or target.stat().st_mtime_ns <= a.stat().st_mtime_ns:
        im.save(target, method=5, quality=93)
    return target.read_bytes()


def pack():
    output = ROOT / "preview" / "rome-1c-4c-v1.zip"
    (ROOT / "work" / "web").mkdir(exist_ok=True)
    data = []
    sources = []
    rows = []
    for category, place, year, key, h in sequence():
        tag = place + str(year)
        info = json.loads((ROOT / "scenes" / (tag + ".json")).read_text())
        title, eye, look, angle, _, indoor = info["shots"][key]
        f = f"plates/{len(data) + 1:02}.webp"
        sources.append(f"{tag}-{key}-{h}.jpg")
        data.append(dict(group=category, place=place, year=year, caption=title, hour=SHADES[h], url=f))
        rows.append([f, category, place, year, key, SHADES[h], *eye, *look, angle])
    assert len(set(sources)) == 54
    assert Counter(a["group"] for a in data) == dict(scenes=40, detail=6, night=4, smoke=4)
    for k in SETS:
        for y in YEARS:
            assert sum(q["group"] == "scenes" and q["place"] == k and q["year"] == y for q in data) == 2
    with open(ROOT / "pictures.csv", "w", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow("path group set year view hour eye_x eye_y eye_z look_x look_y look_z fov".split())
        wr.writerows(rows)

    def page(template, records):
        return (
            (ROOT / template)
            .read_text()
            .replace("__DATA__", json.dumps(records, ensure_ascii=False))
            .encode()
        )

    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
        with ProcessPoolExecutor(4) as pool:
            for obj, b in zip(data, pool.map(encode, sources)):
                z.writestr(obj["url"], b, compress_type=ZIP_STORED)
        choices = []
        for item in ["forum64-square-1.jpg", "arena312-arena-2.jpg", "hall64-hall-1.jpg"]:
            choices.append([data[sources.index(item)]["url"], 0])
        for i, n in enumerate(["east2", "wall", "court1", "roof", "palace", "courtSky"]):
            f = f"plates/{len(data) + 1 + i:02}.webp"
            z.write(ROOT / "work" / "controls" / (n + ".webp"), f, compress_type=ZIP_STORED)
            choices.append([f, 1 if n in ("court1", "courtSky", "east2") else 2])
        z.writestr("index.html", page("catalog.html", data))
        z.writestr("test.html", page("test.html", choices))
        for doc in [
            "資料.md",
            "弱い所.md",
            "pictures.csv",
            "periods.csv",
            "models.csv",
            "focus.csv",
            "stands.csv",
            "inscriptions.csv",
            "validation.csv",
        ]:
            z.write(ROOT / doc, doc)
    with ZipFile(output) as z:
        assert z.testzip() is None
        files = [p for p in z.namelist() if p.endswith(".webp")]
        assert len(set(files)) == 60
        for p in files:
            with Image.open(BytesIO(z.read(p))) as im:
                im.load()
                assert im.width >= 900 and im.height >= 490
    print("Archive", output.stat().st_size)
    assert output.stat().st_size <= 25_000_000


if __name__ == "__main__":
    pack()
