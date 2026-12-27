"""Blind assessment and album. All measurements use the distributed JPEGs."""

import csv, io, json, random, zipfile
from pathlib import Path
from PIL import Image
from build import INFO, ROOT, np
from views import SHOTS, NEAR, TEXT, BODY

folder = ROOT / "out" / "final"
preview = ROOT / "preview"
preview.mkdir(exist_ok=True)
p = preview / "modern-places-v1.zip"
broad = [k for k in SHOTS if k not in NEAR + BODY]
assert len(NEAR) == 6 and len(BODY) == 5
churches = ("stone", "timber", "brick", "concrete")
for name in INFO:
    assert sum(SHOTS[k][0] == name for k in broad) == (4 if name in churches else 2)
names = list(SHOTS)
keys = names.copy()
random.Random(8598).shuffle(keys)
assign = {key: f"{i + 1:02d}" for i, key in enumerate(keys)}


def encoded(quality):
    data = {}
    for name in names:
        im = Image.open(folder / (name + ".jpg"))
        assert im.size == (1440, 810)
        with io.BytesIO() as b:
            im.save(b, format="JPEG", quality=quality, optimize=True, subsampling=2)
            data[name] = b.getvalue()
    return data


def tab(data):
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(data)
    return out.getvalue()


for q in [94, 93, 92, 91, 90, 89, 88]:
    imgs = encoded(q)
    if sum(map(len, imgs.values())) < 24_860_000:
        break
else:
    raise ValueError("Album exceeds byte budget")
print("JPEG quality", q)
checks = [
    [
        "id",
        "preset",
        "hour",
        "dark16_percent",
        "dark24_percent",
        "face_pixels",
        "face_median",
        "hand_pixels",
        "hand_median",
    ]
]
album = []
for name in broad + BODY + NEAR:
    loc, _, _, lens, h = SHOTS[name]
    tag = "夜の明るさ" if name in BODY else "近景" if name in NEAR else "全体"
    label = INFO[loc][0] + "　" + TEXT[name]
    album.append(
        [
            assign[name],
            label,
            tag,
            dict(night="夜", day="日中", dusk="夕方")[h],
            lens,
            name in broad,
        ]
    )
    y = np.array(Image.open(io.BytesIO(imgs[name])).convert("L"))
    props = [round(float(100 * np.mean(y < t)), 4) for t in [16, 24]]
    if h == "night":
        assert max(props) <= 20, (name, props)
    masks = []
    if name in BODY:
        assert h == "night"
        ids = np.array(Image.open(folder / (name + ".png")))
        for j in [11, 12]:
            pixels = y[ids == j]
            assert (
                len(pixels) > 1000
                and np.median(pixels) > 32
                and np.mean(pixels < 16) < 0.2
            ), (name, j, len(pixels), np.median(pixels))
            masks += [len(pixels), np.median(pixels)]
    checks.append([assign[name], name, h, *props, *[*(masks or [""] * 4)]])
html = (
    (ROOT / "src" / "gallery.html")
    .read_text()
    .replace("__DATA__", json.dumps(album, ensure_ascii=False))
)
csvtext = tab(checks)
(ROOT / "lighting.csv").write_text(csvtext)
with zipfile.ZipFile(p, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as out:
    for k, buf in imgs.items():
        out.writestr("images/" + assign[k] + ".jpg", buf)
    out.writestr("index.html", html)
    out.writestr("lighting.csv", csvtext)
    out.writestr(
        "README.txt",
        "展開後に index.html を開くと全体50枚の匿名採点。全画像では夜の確認用5枚と近景6枚も見られます。結果は送信も保存もされません。lighting.csv の明るさは0〜255。顔と手の列は試験人形がある画像のみ。\n",
    )
with zipfile.ZipFile(p) as z:
    assert z.testzip() is None and len(z.namelist()) == len(SHOTS) + 3
    assert all(z.read("images/" + assign[k] + ".jpg") == b for k, b in imgs.items())
assert p.stat().st_size <= 25_000_000
print(len(names), p.stat().st_size)
for row in checks[1:]:
    if row[2] == "night":
        print(*row)
