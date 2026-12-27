"""Make a press sheet, a timed local viewing test and an offline archive."""

from pathlib import Path
import os, json, zipfile, shutil
from PIL import Image, ImageDraw, ImageFont
from collections import defaultdict

ROOT = Path("preview")


def font(n, title=False):
    family = "Serif" if title else "Sans"
    choice = os.environ.get(
        "FONT_" + family.upper(), "/usr/share/fonts/opentype/noto/Noto" + family + "CJK-Bold.ttc"
    )
    return ImageFont.truetype(choice, n, index=0)


def sheet(table):
    paper = "#eee9de"
    ink = "#112d33"
    light = "#f6f2e7"
    muted = "#40616a"
    gold = "#e5bb70"
    mark = "#a34320"
    w, h = 640, 1138
    gap = 22
    mx = 66
    stride = h + 132
    W, H = mx * 2 + 5 * w + gap * 4, 208 + len(table) * stride + 48
    im = Image.new("RGB", (W, H), paper)
    p = ImageDraw.Draw(im)

    def t(x, y, s, font, color=ink):
        p.text((x, y), s, font=font, fill=color, anchor="lm")

    p.rectangle((0, 0, W, 174), fill=ink)
    t(mx, 78, "縦の構図", font(65, True), light)
    t(mx + 427, 83, "高さと奥行きの習作　／　十二景", font(31, True), gold)
    t(mx, 139, "V E R T I C A L     •     C O M P O S I T I O N    S T U D I E S", font(18), light)
    t(W - 884, 81, "12  ×  5      ／      60  VIEWS", font(37), light)
    t(W - 884, 135, "朱の枠が採用案　　下段に目の高さ・焦点距離・光の方位", font(23), gold)
    for r, (num, shots) in enumerate(table.items()):
        y = 208 + r * stride
        pick = next(d for d in shots if d["selected"])
        t(mx, y + 21, num, font(32), mark)
        t(mx + 84, y + 21, pick["name"], font(34, True))
        t(mx + 684, y + 21, "採用  " + pick["code"], font(26), mark)
        t(mx + 852, y + 21, pick["reason"], font(26))
        for j, d in enumerate(shots):
            x = mx + (w + gap) * j
            key = d["code"]
            c = d["camera"]
            L = d["light"]
            a = y + 66
            pic = Image.open("work/mini/" + key + ".jpg")
            assert pic.size == (w, h)
            if d["selected"]:
                p.rectangle((x - 6, a - 6, x + w + 5, a + h + 5), fill=mark)
            im.paste(pic, (x, a))
            t(x, a + h + 28, key, font(24), mark if d["selected"] else muted)
            t(
                x + 84,
                a + h + 29,
                f"{c['height_class']}  {c['height_over_datum_m']:.2f} m    /    {c['lens_mm']} mm    /    光 {L['side_deg']:+.0f}°",
                font(20),
                muted,
            )
        p.line((mx, y + stride - 12, W - mx, y + stride - 12), fill="#bab8ab", width=2)
    t(
        mx,
        H - 35,
        "VERTICAL   /   01—12      •      Z UP     /     20.25 mm      •      方位は画面奥が 0°、右が正",
        font(19),
        muted,
    )
    im.save(ROOT / "sheet.jpg", quality=87, subsampling=1, optimize=True)


def main():
    ROOT.mkdir(exist_ok=True)
    selected = []
    table = defaultdict(list)
    for d in json.loads(Path("layouts.json").read_text(encoding="utf8"))["layouts"]:
        table[d["scene"]].append(d)
        if d["selected"]:
            k = d["code"]
            shutil.copyfile("work/chosen/" + k + ".jpg", ROOT / (k + ".jpg"))
            assert Image.open(ROOT / (k + ".jpg")).size == (1280, 2276)
            selected.append([k, d["subject"]])
    sheet(table)
    html = (
        Path("test.html")
        .read_text(encoding="utf8")
        .replace("RECORDS", json.dumps(selected, ensure_ascii=False))
    )
    (ROOT / "one-second.html").write_text(html, encoding="utf8")
    archive = ROOT / "layouts-vertical-v1.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for f in [
            ROOT / "sheet.jpg",
            *[ROOT / (k + ".jpg") for k, _ in selected],
            ROOT / "one-second.html",
        ]:
            z.write(f, f.name)
        for f in [
            "LICENSE",
            "kit/NOTICE.txt",
            "構図の資料.md",
            "資料.md",
            "検査.md",
            "弱い所.md",
            "checks/views.csv",
            "checks/physical.csv",
            "layouts.json",
        ]:
            z.write(f)
    assert archive.stat().st_size <= 25000000
    print(archive, archive.stat().st_size)


if __name__ == "__main__":
    main()
