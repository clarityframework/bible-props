"""Build the offline, matched-camera comparison and a shuffled review set."""

import io, sys, json, csv, hashlib
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from details import SHOTS
from visit import TITLES, VIEW_WORDS

ALIASES = {
    "gallery/romanesque_outside.jpg": "gallery/u4.jpg",
    "gallery/gothic_outside.jpg": "gallery/h8.jpg",
    "gallery/romanesque_inside.jpg": "gallery/k6.jpg",
    "gallery/gothic_inside.jpg": "light/p3.jpg",
}
NAMES = dict(
    VIEW_WORDS,
    well="井戸",
    gear="車軸",
    written="祭壇の上の窓",
    basket="かぶ・キャベツ・豆",
    round="1100年頃の写本",
    broken="1250年頃の写本",
    altar="寝台と祭壇",
    rubble="野石の角",
    cut="門の敷居",
    joint="石の目地",
    staves="樽の底",
    roof="棟の煙出し",
)
ORDER = "market cloister scriptorium refectory dormitory school farm merchant ward parish lane bridge romanesque gothic construction".split()
BLIND = "market_produce basket cloister_herbs abbey round broken ward_inside farm_outside school_outside merchant_outside bridge_gate romanesque_outside romanesque_inside gothic_inside gothic_outside".split()
PRIORITY = "market_produce basket cloister_herbs round broken abbey garth ward_inside altar cut rubble joint staves".split()


def pairs(folder):
    rows = []
    with ZipFile(Path(folder, "preview", "medieval-v1.zip")) as archive:
        for k in ORDER:
            info = json.loads(Path("out", k + ".json").read_text())
            for p in info["images"]:
                key = Path(p).stem
                tag = key.split("_")[1]
                h = 1 if key.endswith("winter") else 2 if key.endswith("night") else 0
                if key == "scriptorium_outside":
                    continue
                rows.append(
                    (
                        k,
                        key,
                        tag,
                        info["when"],
                        info["cameras"][tag],
                        h,
                        archive.read(ALIASES.get(p, p)),
                        Path("out", p).read_bytes(),
                    )
                )
            for name, key, year, *shot in SHOTS:
                if name != k:
                    continue
                tag = "outside" if key == "east" else key
                if key == "east":
                    assert shot == info["cameras"]["outside"]
                rows.append(
                    (
                        k,
                        key,
                        tag,
                        year or info["when"],
                        shot,
                        0,
                        *(Path("work", side, key + ".jpg").read_bytes() for side in ("prior", "latest")),
                    )
                )
    assert len(rows) == len(set(r[1] for r in rows)) == 56
    rows.sort(key=lambda r: PRIORITY.index(r[1]) if r[1] in PRIORITY else 999)
    return rows


def encode(task):
    name, jpg, width, quality = task
    cache = Path(
        "work/encoded", str(width) + "-" + str(quality) + "-" + hashlib.sha256(jpg).hexdigest() + ".webp"
    )
    if not cache.exists():
        with Image.open(io.BytesIO(jpg)) as im:
            assert im.size == (1920, 1080)
            if width != 1920:
                im = im.resize((width, width * 9 // 16), Image.Resampling.LANCZOS)
            img = io.BytesIO()
            im.save(img, "WEBP", quality=quality, method=4)
            cache.write_bytes(img.getvalue())
    with Image.open(cache) as im:
        im.load()
        assert im.size == (width, width * 9 // 16)
        assert im.convert("L").getextrema()[1] > 75, name
    return name, cache.read_bytes()


def collect(folder, level):
    Path("work/encoded").mkdir(exist_ok=True, parents=True)
    photos = []
    views = []
    blind = []
    with open("reports/views.csv", "w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("id key stage year x y z tx ty tz hfov profile hour width".split())
        for i, (k, key, tag, year, (eye, aim, angle, profile), h, a, b) in enumerate(pairs(folder)):
            code = f"{i + 1:02}"
            title = TITLES[k][0] + "　" + NAMES[tag] + ["", "　冬の朝", "　夜"][h]
            views.append(dict(id=code, title=title, hours=[h]))
            keepsize = key in PRIORITY or tag in ("folio", "glass", "capitals")
            width = 1920 if keepsize or level >= 85 else 1600 if level >= 78 else 1440
            q = (92 if tag in ("round", "broken") else min(level + 5, 90)) if keepsize else level
            writer.writerow([code, key, k, year, *eye, *aim, angle, profile, h, width])
            for side, src in (("before", a), ("after", b)):
                path = side + "/" + code + "-" + str(h) + ".webp"
                photos.append((path, src, width, q))
            if key in BLIND:
                blind.append([path, title])
    assert len(blind) == len(BLIND)
    with ProcessPoolExecutor(3) as pool:
        files = dict(pool.map(encode, photos))
    for fn, target, marker, rows in (
        ("compare.html", "index.html", "__VIEWS__", views),
        ("test.html", "test.html", "__BLIND__", blind),
    ):
        content = Path(fn).read_text()
        assert content.count(marker) == 1
        files[target] = content.replace(marker, json.dumps(rows, ensure_ascii=False)).encode()
    return files


def gallery(folder):
    for q in (85, 82, 78, 76, 72, 68):
        files = collect(folder, q)
        size = sum(map(len, files.values()))
        print(q, size, flush=True)
        if size < 24_800_000:
            break
    for p in [
        *sorted(Path(".").glob("*.md")),
        *sorted(Path("reports").glob("*.csv")),
        Path("reports/light.json"),
        Path("genesis.txt"),
    ]:
        files[str(p)] = p.read_bytes()
    packed = io.BytesIO()
    with ZipFile(packed, "w", compression=ZIP_DEFLATED, compresslevel=7) as z:
        for name, b in files.items():
            z.writestr(name, b)
    data = packed.getvalue()
    assert len(data) <= 25_000_000
    with ZipFile(io.BytesIO(data)) as z:
        assert z.testzip() is None and len([p for p in z.namelist() if p.endswith(".webp")]) == 112
    Path("preview").mkdir(exist_ok=True)
    Path("preview/medieval-v2.zip").write_bytes(data)
    print(len(data), "bytes")


if __name__ == "__main__":
    gallery(sys.argv[1])
