from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image
import json

ROOT = Path(__file__).resolve().parent
DYNAMIC = {"tomb", "candle"}

LABELS = {
    "tomb": (
        "朝の岩窟墓",
        1,
        "1世紀のエルサレム近郊を想定。丸い閉塞石が動くと、毛織りの衣の人と朝の道が現れる。",
    ),
    "storm": ("高波の向こう", 1, "古代東地中海の岸から、一人が波間の帆船を見守る。静止画。"),
    "candle": (
        "灯を残した小部屋",
        1,
        "16世紀の西欧。修道士が開いた本の脇に立つ。炎と光が動く。比較用の9枚には文字を重ねていない。",
    ),
}


def pack():
    data = {}
    parts = []
    for i, (k, (title, _, desc)) in enumerate(LABELS.items()):
        photographs = []
        for v in [1, 2, 3]:
            path = ROOT / f"round{v}/{k}.jpg"
            with Image.open(path) as im:
                assert im.size == (1080, 1920)
                im.verify()
            label = f"blind/{i * 2 + (v - 1) // 2}.jpg" if v != 2 else f"second/{i}.jpg"
            data[label] = path.read_bytes()
            photographs.append(
                f'<a href="{label}"><img src="{label}" alt="{title}"><small>{v}回目</small></a>'
            )
        video = ""
        if k in DYNAMIC:
            data[k + ".mp4"] = (ROOT / f"work/{k}.mp4").read_bytes()
            video = f'<video controls playsinline preload="none" poster="blind/{i * 2 + 1}.jpg" src="{k}.mp4"></video>'
        parts.append(
            f"<h2>{i + 1:02}　{title}</h2><p>{desc}</p><div>{''.join(photographs)}</div>{video}"
        )
    page = """<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
 <title>縦の三景</title><style>body{background:#101619;color:#f1eadc;font:17px/1.67 system-ui,sans-serif;margin:3.5vw}
 h1,h2{font-family:serif;font-weight:400}h2{margin:2em 0 0;border-top:1px solid #647073;padding-top:.55em}p{margin:.25em 0 1em}
 div{display:grid;grid-template-columns:repeat(3,1fr);gap:.7em}img{width:100%;display:block}a{color:#e7c7a7;text-decoration:none}
 video{display:block;margin:1em auto;width:min(100%,62vh)}@media(max-width:850px){div{grid-template-columns:1fr}}</style>
 <h1>縦の三景</h1><a href="index.html">順序を伏せて比較</a>　<a href="検査.md">検査結果</a>　<a href="弱い所.md">残る課題</a>　<a href="資料.md">資料</a>　<a href="checks/letter.jpg">文字を置いた例</a>
 <p>各画像から原寸を開けます。左から1・2・3回目。墓と小部屋に無音の動画があります。</p>"""
    data["stills.html"] = (
        page
        + "".join(parts)
        + "<h2>各回の記録</h2>"
        + "　".join(f'<a href="round{v}/ちがう所.md">{v}回目</a>' for v in [1, 2, 3])
        + "</html>"
    ).encode()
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
        "checks/letter.jpg",
        "round*/ちがう所.md",
        "licences/*",
        "checks/*.csv",
    ]:
        files = sorted(ROOT.glob(n))
        assert files, n
        for f in files:
            data[f.relative_to(ROOT).as_posix()] = f.read_bytes()
    out = ROOT / "preview" / "polish-vertical-v1.zip"
    with ZipFile(out, "w") as z:
        for name, content in data.items():
            z.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED, compresslevel=7)
    with ZipFile(out) as z:
        assert z.testzip() is None
    assert out.stat().st_size <= 25000000
    print(out.name, out.stat().st_size)


if __name__ == "__main__":
    pack()
