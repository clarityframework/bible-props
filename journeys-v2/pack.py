"""Pack a matched comparison without copying third party photography."""

from pathlib import Path
from io import BytesIO
from concurrent.futures import ProcessPoolExecutor
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import csv, json, sys
from PIL import Image
from angles import CAM
from details import EXTRA
from render import schedule
from verify import TITLES

CLOCK = ["morning", "noon", "evening", "moon", "dust"]
FOCUS = {
    "wild": "荒れ野の谷",
    "ridge": "荒れ野の曲がり道",
    "track": "土を踏んだ跡",
    "passage": "岩の峠",
    "crest": "尾根と崖",
    "ledge": "岩棚と崩れた石",
    "assembly": "野営地の全景",
    "rows": "天幕の間の道",
    "repairs": "天幕の繕いと荷",
    "snow": "雪の道",
    "ice": "積雪と枝",
    "spring": "泉と井戸",
    "oasis": "木陰の泉",
    "shallows": "岸辺の浅瀬",
    "well": "枯れ井戸",
    "grave": "道端の墓",
    "altar": "積み石",
    "ferry": "川の渡し",
    "bank": "渡しと対岸",
    "via": "石畳の街道",
    "arc": "松と墓のある街道",
    "stone": "里程標の文字",
    "camp": "家族の野宿",
    "family": "天幕の入口",
    "fire": "火と鍋",
    "cart": "荷車",
    "loads": "荷鞍と水袋",
    "rope": "つなぎ場",
    "post": "宿場と門",
    "inn": "宿の戸口",
    "inspect": "荷の検査",
    "queue": "門前の列",
}
DOCS = [
    "SOURCES.md",
    "弱い所.md",
    "views.csv",
    "feet.csv",
    "lanes.csv",
    "soles.csv",
    "banks.csv",
    "compare.csv",
    "validation.csv",
    "tents.csv",
    "burial.csv",
    "profiles.csv",
    "sights.csv",
]


def encode(job):
    source, quality = job
    d = Path("work") / ("encode" + str(quality))
    d.mkdir(parents=True, exist_ok=True)
    target = d / (
        source.parent.name + "-" + source.stem + "-" + source.resolve().parents[1].name + ".webp"
    )
    if not target.exists() or target.stat().st_mtime_ns < source.stat().st_mtime_ns:
        im = Image.open(source)
        assert im.size == (1920, 1080)
        im.save(target, "WEBP", quality=quality, method=5)
    return target.read_bytes()


def check_sets(root):
    result = {}
    for dirname in root:
        with open(dirname / "index.csv") as fp:
            for row in csv.DictReader(fp):
                key = row["view"], row["phase"]
                assert key not in result
                result[key] = (dirname / row["file"], row["model"])
    return result


def pack(old, new="stills"):
    out = Path("preview/journeys-v2.zip")
    prior = Path(old)
    assert (prior / "angles.py").read_bytes() == Path("angles.py").read_bytes()
    before = check_sets([prior / "stills", Path("work/before")])
    after = check_sets([Path(new), Path("work/after")])
    assert len(before) == len(after) == 40
    assert set(before) == set(after) == set(schedule()) | {(k, d[-1]) for k, d in EXTRA.items()}
    data = []
    rows = []
    unknown = []
    sources = {}
    for j, (key, title) in enumerate(FOCUS.items()):
        place, eye, aim, fov, air = CAM[key] if key in CAM else EXTRA[key][:-1]
        idx = f"{j + 1:02}"
        hours = []
        for phase in CLOCK:
            lookup = key, phase
            if lookup not in before:
                continue
            h = CLOCK.index(phase)
            hours.append(h)
            assert before[lookup][1] == after[lookup][1] == place
            file = idx + "-" + str(h) + ".webp"
            for folder, origin in [("before", before), ("after", after)]:
                sources[folder + "/" + file] = origin[lookup][0]
            rows.append([file, place, key, title, phase, *eye, *aim, fov, air])
        assert len(hours) > 0
        if key == place:
            unknown.append(["after/" + idx + "-" + str(hours[0]) + ".webp", TITLES[place].split()[0]])
        data.append(dict(id=idx, title=title, hours=hours))
    assert len(data) == 32 and len(unknown) == 9 and len(sources) == 80
    with open("views.csv", "w", newline="") as fp:
        wr = csv.writer(fp, lineterminator="\n")
        wr.writerow(
            "file model view name phase eye_x eye_y eye_z look_x look_y look_z fov_deg extinction".split()
        )
        wr.writerows(rows)
    for quality in [85, 82, 79, 76]:
        with ZipFile(out, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
            with ProcessPoolExecutor(3) as proc:
                for name, blob in zip(
                    sources, proc.map(encode, [(s, quality) for s in sources.values()])
                ):
                    z.writestr(name, blob, compress_type=ZIP_STORED)
            z.writestr(
                "index.html",
                Path("gallery.html")
                .read_text()
                .replace("__VIEWS__", json.dumps(data, ensure_ascii=False)),
            )
            z.writestr(
                "test.html",
                Path("test.html")
                .read_text()
                .replace("__BLIND__", json.dumps(unknown, ensure_ascii=False)),
            )
            for file in DOCS:
                z.write(file)
        print(quality, out.stat().st_size, flush=True)
        if out.stat().st_size <= 25_000_000:
            break
    assert out.stat().st_size <= 25_000_000
    with ZipFile(out) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(set(z.namelist())) == 82 + len(DOCS)
        for path in sources:
            with Image.open(BytesIO(z.read(path))) as im:
                im.load()
                assert im.size == (1920, 1080)


if __name__ == "__main__":
    pack(*sys.argv[1:])
