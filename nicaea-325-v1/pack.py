from lake import *
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
from html import escape
from PIL import Image

labels = {
    "aula": ("長堂", ["朝", "昼", "夕", "長椅子", "金の小椅子", "座席配置", "小屋組"]),
    "shore": ("外", ["街門", "庭", "宮殿", "湖岸", "旅の荷物"]),
    "lodging": ("司教の部屋", ["寝台", "荷ほどき"]),
    "scribe": ("書記の部屋", ["卓", "ろう板", "書き直し", "草稿と清書"]),
}


def pack():
    data = {}
    rows = []
    for k, (group, ls) in labels.items():
        for (n, (caption, _, _, _, h, _)), label in zip(
            json.loads((ROOT / "scenes" / f"{k}.json").read_text())["shots"].items(), ls, strict=True
        ):
            p = f"stills/{k}-{n}-{h}.jpg"
            file = ROOT / "work" / p
            with Image.open(file) as im:
                assert im.size == (1920, 1080)
                im.verify()
            rows.append([group, label, caption, p])
            data[p] = file.read_bytes()
    html = (ROOT / "gallery.html").read_text().replace("%shots%", json.dumps(rows, ensure_ascii=False))
    for year in ["325", "381"]:
        text = escape((ROOT / "greek" / f"{year}.txt").read_text())
        html = html.replace("%" + year + "%", "<p>" + text.strip().replace("\n\n", "</p><p>") + "</p>")
    data["index.html"] = html.encode()
    for match in [
        "compare.html",
        "compare/*.jpg",
        "greek/*.txt",
        "checks/*.csv",
        "資料.md",
        "弱い所.md",
        "服の手引き.md",
        "LICENSE",
    ]:
        assert list(ROOT.glob(match))
        for path in sorted(ROOT.glob(match)):
            data[str(path.relative_to(ROOT))] = path.read_bytes()
    out = ROOT / "preview" / "nicaea-325-v1.zip"
    with ZipFile(out, "w") as z:
        for path, content in data.items():
            z.writestr(ZipInfo(path), content, compress_type=ZIP_DEFLATED, compresslevel=7)
    with ZipFile(out) as z:
        assert z.testzip() is None
    assert out.stat().st_size <= 25_000_000 and len(rows) == 18
    print(out.name, out.stat().st_size)


if __name__ == "__main__":
    pack()
