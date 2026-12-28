"""Render both endpoints; label the ancient evidence diagrams outside the image."""

from match import *
from PIL import ImageDraw, ImageFont
from pathlib import Path
import os, sys


def proof(i, b):
    im = b.render(0, 1440, 3, 1, True)
    dst = Image.new("RGB", (1440, 1060), "#121d24")
    dst.paste(im)
    dr = ImageDraw.Draw(dst)

    def label(at, text, sz, color):
        f = ImageFont.truetype(
            os.environ.get(
                "FONT_JP", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
            ),
            sz,
            index=0,
        )
        dr.text(at, text, font=f, fill=color, anchor="lm")

    label((40, 851), f"{i + 1:02}   {ja[i]}    古代", 29, "#fffaf0")
    for x, c, text in [
        (650, "#4ec8c6", "寸法や特徴に資料の根拠がある形"),
        (1121, "#ffab4a", "推定で補った部分"),
    ]:
        dr.rectangle((x, 839, x + 23, 862), fill=c)
        label((x + 37, 850), text, 22, "#f6f3ed")
    label(
        (40, 894),
        [
            "舗装や段の寸法には幅がある。三つの開口の上部と列柱は仮定。",
            "園の位置や同じ木の存続を特定できないため、樹木を含め全て推定色。",
            "湖は記録のある地物。水位、個々の石、舟、船着き場の位置は推定。",
            "幅、段のまとまりと踊り場が手掛かり。水深と奥の列柱、外側の段は仮定。",
            "楕円と連続アーチが手掛かり。裏の通路や柱の意匠を省略。",
            "競技面、曲面と通路の位置を参照。上段の列数と勾配は推定。",
            "客席の分割と段を参照。舞台、装飾、地形と支えの細部は推定。",
        ][i],
        21,
        "#bdcbd1",
    )
    # Blue samples are the modern survey context, separate from reconstruction.
    dr.line([(40, 928), (1400, 928)], fill="#45606d", width=1)
    label((40, 963), "現代の標高資料　｜　遠景の高低差", 23, "#75d6d1")
    label(
        (40, 1000),
        ("15 km" if i == 2 else "340 m") + "先の9方向　基準からの差（m）",
        19,
        "#bdcbd1",
    )
    label((40, 1031), "SRTM  /  U.S. Geological Survey", 16, "#bdcbd1")
    series = profile[i][1]
    lo, hi = min(series), max(series)
    dots = [
        (512 + 105 * j, 998 - round(44 * (h - lo) / (hi - lo)))
        for j, h in enumerate(series)
    ]
    dr.line(dots, fill="#66cfc6", width=3)
    for (x, y), h in zip(dots, series):
        dr.ellipse((x - 5, y - 5, x + 5, y + 5), fill="#8ce5d8")
        dr.text(
            (x, 1027),
            f"{h:+}",
            font=ImageFont.truetype(
                os.environ.get(
                    "FONT_JP", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
                ),
                19,
                index=0,
            ),
            fill="#d8e6e8",
            anchor="mm",
        )
    dst.save(ROOT / "preview" / (names[i] + "-evidence.jpg"), quality=88, subsampling=0)


if __name__ == "__main__":
    for key in sys.argv[1] if len(sys.argv) > 1 else "1234567":
        i = int(key) - 1
        b = Match(i)
        for t, kind in enumerate(["then", "now"]):
            p = ROOT / "preview" / (names[i] + "-" + kind + ".jpg")
            b.render(t, 1920, 5, 4).save(p, quality=89, optimize=True)
            print(p.name, p.stat().st_size, flush=True)
        proof(i, b)
