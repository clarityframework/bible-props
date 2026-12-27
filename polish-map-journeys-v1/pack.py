from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image
import json

ROOT = Path(__file__).resolve().parent
DYNAMIC = {"sea", "ascent"}

LABELS = {
    "sea": ("ローマへの船旅", 1, "地中海を東から西へ。島に漂着後の航路と陸路を含む。"),
    "ascent": ("湖から丘へ", 1, "ガリラヤ湖畔からエルサレムへ。標高と距離は概算。"),
    "exile": ("バビロンと帰り道", 1, "左下から出る赤が往路。右から戻る青が復路。"),
}


def pack():
    data = {}
    parts = []
    for i, (k, (title, _, desc)) in enumerate(LABELS.items()):
        photographs = []
        for v in [1, 2, 3]:
            path = ROOT / f"round{v}/{k}.jpg"
            with Image.open(path) as im:
                assert im.size == (1280, 720)
                im.verify()
            label = f"blind/{i * 2 + (v - 1) // 2}.jpg" if v != 2 else f"second/{i}.jpg"
            data[label] = path.read_bytes()
            photographs.append(
                f'<a href="{label}"><img src="{label}" alt="{title}"><small>{v}回目</small></a>'
            )
        video = ""
        if k in DYNAMIC:
            data[k + ".mp4"] = (ROOT / f"work/{k}.mp4").read_bytes()
            video = f'<video controls loop playsinline preload="none" poster="blind/{i * 2 + 1}.jpg" src="{k}.mp4"></video>'
        parts.append(
            f"<h2>{i + 1:02}　{title}</h2><p>{desc}</p><div>{''.join(photographs)}</div>{video}"
        )
    page = """<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
 <title>旅の地図　三景</title><style>body{background:#101619;color:#f1eadc;font:17px/1.67 system-ui,sans-serif;margin:3.5vw}
 h1,h2{font-family:serif;font-weight:400}h2{margin:2em 0 0;border-top:1px solid #647073;padding-top:.55em}p{margin:.25em 0 1em}
 div{display:grid;grid-template-columns:repeat(3,1fr);gap:.7em}img{width:100%;display:block}a{color:#e7c7a7;text-decoration:none}
 video{display:block;margin:1em auto;width:min(100%,1280px)}@media(max-width:850px){div{grid-template-columns:1fr}}</style>
 <h1>旅の地図　三景</h1><a href="index.html">順序を伏せて比較</a>　<a href="検査.md">検査結果</a>　<a href="弱い所.md">残る課題</a>　<a href="資料.md">資料</a>
 <p>各画像から原寸を開けます。船旅と上り道に無音の動画があります。</p>"""
    data["stills.html"] = (page + "".join(parts) + "</html>").encode()
    data["index.html"] = (
        (ROOT / "compare.html")
        .read_text()
        .replace("%titles%", json.dumps([q[0] for q in LABELS.values()], ensure_ascii=False))
        .encode()
    )
    for n in [
        "弱い所.md",
        "資料.md",
        "検査.md",
        "使った部品.csv",
        "LICENSE",
        "licences/*.txt",
        "checks/*.csv",
    ]:
        files = sorted(ROOT.glob(n))
        assert files, n
        for f in files:
            data[f.relative_to(ROOT).as_posix()] = f.read_bytes()
    out = ROOT / "preview" / "polish-map-journeys-v1.zip"
    with ZipFile(out, "w") as z:
        for name, content in data.items():
            z.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED, compresslevel=7)
    with ZipFile(out) as z:
        assert z.testzip() is None
    assert out.stat().st_size <= 25000000
    print(out.name, out.stat().st_size)


if __name__ == "__main__":
    pack()
