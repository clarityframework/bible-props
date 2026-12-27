"""Assemble the table, proof sheet and review archive, without network access."""

import json
import shutil
import sys
import zipfile
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from notes import notes, subtitle, title

root = Path(__file__).resolve().parent
preview = root / "preview"


@lru_cache(None)
def font(px, weight="Regular", kind="Sans"):
    return ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/Noto" + kind + "CJK-" + weight + ".ttc",
        px,
        index=0,
    )


def proof(scenes, frames):
    paper = "#191c1d"
    text = "#f6f1e6"
    rule = "#5b5c55"
    gold = "#f4bb65"
    soft = "#b9bcb9"
    columns = "ABCDE"
    edge = 78
    stride = 660
    width = 2 * edge + 5 * stride - 20
    y = 252
    pitch = 527
    p = Image.new("RGB", (width, y + pitch * len(scenes) + 107), paper)
    d = ImageDraw.Draw(p)

    def label(x, y, s, ft, col=text, anchor="lm", maxw=None):
        if maxw:
            assert d.textlength(s, font=ft) < maxw, (s, maxw)
        d.text((x, y), s, font=ft, fill=col, anchor=anchor)

    label(
        edge,
        57,
        "S T U D I E S    /    B L O C K I N G     &     L I G H T",
        font(24, "Bold"),
        gold,
    )
    label(edge, 147, title, font(83, "Bold", "Serif"), maxw=1800)
    label(width - edge, 77, subtitle, font(39, "Bold"), text, "rm")
    label(
        width - edge,
        156,
        f"{len(scenes):02} 場面     ×     05 案          /          金の枠は選定案          /          目の高さ     ·     焦点距離     ·     光の仰角",
        font(26),
        soft,
        "rm",
    )
    for row in scenes:
        d.line((edge, y - 25, width - edge, y - 25), fill=rule, width=2)
        label(edge, y + 23, row["id"], font(35, "Bold"), gold)
        label(edge + 107, y + 23, row["name"], font(39, "Bold", "Serif"), maxw=741)
        letter = columns[int(row["selection"][-1]) - 1]
        label(edge + 879, y + 23, letter, font(32, "Bold"), gold)
        label(edge + 942, y + 23, row["reason"], font(30), maxw=2322)
        for k, shot in enumerate(row["variants"]):
            x = edge + k * stride
            selected = shot["id"] == row["selection"]
            if selected:
                d.rectangle((x - 6, y + 66, x + 645, y + 437), fill=gold)
            with Image.open(frames / (shot["id"] + ".jpg")) as im:
                assert im.size == (640, 360)
                p.paste(im, (x, y + 72))
            colour = gold if selected else soft
            label(x + 5, y + 462, columns[k], font(24, "Bold"), colour)
            c = shot["camera"]
            l = shot["light"]
            label(
                x + 65,
                y + 462,
                f"{c['eye_m']:.2f} m       /       {c['lens']} mm       /       {l['elevation_deg']:.0f}°",
                font(23),
                colour,
            )
            label(
                x + 638,
                y + 462,
                ("灯 ＋ 月" if shot["id"].startswith("06-") else "炉 ＋ 月")
                if l["power"]
                else "月"
                if l["night"]
                else "日",
                font(20, "Bold"),
                colour,
                "rm",
            )
        y += pitch
    d.line((edge, y - 25, width - edge, y - 25), fill=rule, width=2)
    label(edge, y + 25, "16 ∶ 9      /      36 mm     ×     20.25 mm", font(25), soft)
    label(
        width - edge,
        y + 25,
        "1 単位 ＝ 1 m         上 ＋Z         床 0",
        font(24),
        soft,
        "rm",
    )
    p.save(preview / "sheet.jpg", quality=94, subsampling=0, optimize=True)


def pack(frames, large):
    preview.mkdir(exist_ok=True)
    scenes = list(notes())
    table = json.loads((frames / "scores.json").read_text())
    out = dict(
        schema=1,
        title=title,
        units="m",
        up="+Z",
        front="+Y",
        floor=0,
        sensor_mm=[36, 20.25],
        duration_s=5,
        scenes=scenes,
    )
    for s in scenes:
        s["variants"] = []
        for k in range(5):
            a = table[f"{s['id']}-{k + 1}"]
            a.update(motion_5s=s["motion_5s"], name=s["name"], aim=s["aim"])
            a["light"].update(fill=1.0, colour_space="linear RGB")
            if a["light"]["power"]:
                a["light"]["flame_rgb"] = [1, 0.381, 0.096]
            s["variants"].append(a)
        src = large / (s["selection"] + ".jpg")
        if not src.exists():
            from frame import save

            save(table[s["selection"]], large, 1280, 3)
        with Image.open(src) as im:
            assert im.size == (1280, 720)
        shutil.copyfile(src, preview / (s["id"] + ".jpg"))
    (root / "layouts.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    proof(scenes, frames)
    entries = [
        "# 作品から読み取ったこと",
        "",
        "クリーブランド美術館の所蔵番号で特定。作品名は一部略記。公開の CC0 表示を確認したものを構図の比較だけに使った。画像の同梱や輪郭の転写はしていない。",
        "",
    ]
    for s in scenes:
        entries += ["## " + s["id"] + "　" + s["name"], ""]
        for r in s["references"]:
            entries += [
                "- ["
                + r["title"]
                + " / "
                + r["accession"]
                + "]("
                + r["url"]
                + ")　"
                + r["learned"]
            ]
        entries += [""]
    (root / "鑑賞ノート.md").write_text("\n".join(entries))
    test = [
        dict(
            file=s["id"] + ".jpg",
            role=next(
                o["role"]
                for o in table[s["selection"]]["objects"]
                if o["id"] == table[s["selection"]]["subject"]
            ),
            rect=table[s["selection"]]["visibility"]["subject_box"],
        )
        for s in scenes
    ]
    (preview / "test.html").write_text(
        (root / "review.html")
        .read_text()
        .replace("/*rows*/[]", json.dumps(test, ensure_ascii=False))
    )
    archive = preview / "layouts.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=7) as z:
        for name in ["sheet.jpg", "test.html"] + [s["id"] + ".jpg" for s in scenes]:
            z.write(preview / name, name)
        for name in [
            "LICENSE",
            "SOURCES.md",
            "鑑賞ノート.md",
            "README.md",
            "検査.md",
            "layouts.json",
            "read.py",
        ]:
            z.write(root / name, name)
    assert archive.stat().st_size < 25000000
    print(Image.open(preview / "sheet.jpg").size, archive.stat().st_size)


if __name__ == "__main__":
    pack(*map(Path, sys.argv[1:3]))
