"""Local review sheets. The reference is a CC0 museum photograph, never part of a model."""

from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from PIL import Image, ImageDraw, ImageFont

from build import ROOT, save

out = ROOT / "preview"
work = ROOT / "work"
frames = work / "pictures"
files = "01a 01b 02a 02b 03a 03b 04a 04b 05a 05b".split()
anonymous = [6, 1, 8, 3, 4, 7, 9, 0, 5, 2]


def panel(image, a, b, c, d):
    with Image.open(image) as im:
        im.thumbnail((c, d), Image.Resampling.LANCZOS)
        paper.paste(im, (a + (c - im.width) // 2, b + (d - im.height) // 2))


def label(x, y, words, size=29, colour="#edebe1"):
    face = ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", size, index=0
    )
    assert d.textlength(words, font=face) + x < 1920
    d.text((x, y), words, fill=colour, font=face, anchor="lm")


def board(h):
    global paper, d
    paper = Image.new("RGB", (1920, h), "#151c1c")
    d = ImageDraw.Draw(paper)


def archive():
    out.mkdir(exist_ok=True)
    board(1410)
    label(64, 72, "石の腰壁と翼の彫り", 52)
    label(1360, 73, "ASSYRIA     /     01  –  03", 31, "#dfb879")
    panel(frames / "04a.jpg", 64, 146, 881, 496)
    panel(frames / "wing.jpg", 982, 146, 881, 496)
    label(64, 693, "01    石の腰壁、焼きれんがのアーチ、白い塗り", 32)
    label(983, 693, "02    自作の浅浮彫。翼の溝は三角形で刻んだ", 32)
    panel(ROOT / "reference" / "32.143.1.jpg", 69, 769, 599, 476)
    label(
        709,
        805,
        "03    Human-headed winged bull    /    The Met    32.143.1    CC0",
        31,
        "#dfb879",
    )
    label(709, 875, "紀元前９世紀の比較例。実物は高さ3.137 m、奥行3.099 m。", 31)
    label(709, 937, "02は高さを合わせ、横から見た４本の脚と羽列に絞った。", 31)
    label(709, 999, "正面からも見せる５本脚の立体とは奥行きが異なる。", 31)
    label(
        709, 1098, "発掘報告    OIP 38    Gate 7    pp. 1–10, figs. 3–5", 31, "#dfb879"
    )
    label(709, 1161, "01の石の台と腰壁、塗りの下のアーチは同報告から。", 31)
    label(709, 1224, "塔の高さ、通路幅、外側の浮彫と奥の庭の関係は作例。", 31)
    label(
        65,
        1336,
        "資料の所在、年代差、文字の読みは SOURCES.md に記載。撮影位置は gate.part.json に収録。",
        29,
    )
    save(paper, out / "comparison.jpg")
    board(2780)
    for i, j in enumerate(anonymous):
        x = 42 + (i % 2) * 932
        y = 31 + i // 2 * 546
        label(x, y + 13, chr(65 + i), 28, "#edc987")
        panel(frames / (files[j] + ".jpg"), x, y + 37, 904, 509)
    save(paper, out / "blind.jpg")
    board(2780)
    seq = [
        "quay0",
        "quay1",
        "hold0",
        "hold1",
        "abyss0",
        "refuge0",
        "gate0",
        "gate1",
        "shade0",
        "scorched0",
    ]
    for j, name in enumerate(seq):
        x = 42 + (j % 2) * 932
        y = 31 + j // 2 * 546
        label(
            x,
            y + 13,
            files[j]
            + "     /    1.70 m   "
            + ("水中の物差し" if j in (4, 5) else "配置の確認"),
            27,
        )
        panel(work / "scale" / (name + ".jpg"), x, y + 37, 904, 509)
    save(paper, out / "scale.jpg")
    key = "\n".join(chr(i + 65) + "　" + files[j] for i, j in enumerate(anonymous))
    (out / "key.txt").write_text(
        "01 港　02 船倉　03 深海と魚の中　04 門と灰の庭　05 葉と小屋\n\n" + key + "\n"
    )
    with ZipFile(out / "views.zip", "w", ZIP_DEFLATED, compresslevel=7) as z:
        for stem in files + ["wing", "sign"]:
            path = frames / (stem + ".jpg")
            with Image.open(path) as im:
                assert im.size == (1920, 1080)
            z.write(path, stem + ".jpg", ZIP_STORED)
        for folder, names in [
            (out, ["comparison.jpg", "scale.jpg", "blind.jpg", "key.txt"]),
            (work, ["descent.mp4"]),
            (ROOT, ["README.md", "SOURCES.md", "検査.md", "直し方.md", "LICENSE"]),
        ]:
            for name in names:
                z.write(folder / name, name)
    zpath = out / "views.zip"
    with ZipFile(zpath) as z:
        assert z.testzip() is None and len(z.namelist()) == 22
    print("archive bytes", zpath.stat().st_size)
    assert zpath.stat().st_size < 25000000


if __name__ == "__main__":
    archive()
