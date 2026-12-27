"""Build the self-contained comparison album from the five render folders."""

import sys
import zipfile
from io import BytesIO
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parent
labels = {
    "01a-cell": "小部屋の天板",
    "01b-tower": "書斎の天板",
    "02-wharf": "川岸の荷",
    "03a-letter": "紙の折りと封蝋",
    "03b-seal": "印の柄",
    "04a-book": "紙の層と革の角",
    "04b-shelf": "棚の三段",
    "05a-town": "市の軒先",
    "05b-bank": "川向こうの家",
    "06-board": "講義板・創世記 1章3節",
}


def build(folder):
    zipname = root / "preview" / "reformation-v2.zip"
    pics = []

    def fig(group, name, title):
        p = group + "/" + name + ".jpg"
        pics.append(p)
        return f'<figure><a href="{p}"><img src="{p}" alt="{title}" loading="lazy"></a><figcaption>{title}</figcaption></figure>'

    html = """<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>室内と街路 ｜ 比較帳</title><style>body{background:#221e19;color:#efe4d1;margin:3% auto;max-width:1500px;padding:0 4vw;font:16px/1.65 system-ui}article{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}figure{margin:0 0 1.1rem}img{display:block;width:100%}video{width:100%;max-width:864px}summary,h2{font-size:1.3rem;color:#ebbe80}summary,a{cursor:pointer}h2{border-top:1px solid #66523c;padding-top:1rem}figcaption{padding:.3rem 0}a{color:#ebbe80} @media(max-width:700px){article{display:block}}</style>
    <h1>室内と街路</h1><p>どの年代に見えますか。時代から外れて見える物があれば、場所を控えてください。各画像は選ぶと原寸になります。</p><article>"""
    for i, key in enumerate(["room", "study", "teaching", "market-close"]):
        html += fig("extra", key, "ABCD"[i])
    html += "</article><details><summary>年代と旧版比較を開く</summary><p>16世紀の西・中央ヨーロッパを想定。同じ位置、レンズ、光で比較しています。</p>"
    for key, caption in labels.items():
        html += (
            f"<h2>{key[:2]} ・ {caption}</h2><article>"
            + fig("before", key, "旧版")
            + fig("after", key, "改訂")
            + "</article>"
        )
    html += "<h2>麻布の荷 ｜ 近景</h2>"
    for i, t in enumerate(["布端の下の本", "角から垂れる麻布", "麻ひもの結び目"]):
        html += fig("after", f"cargo-{i + 1}", t)
    html += "<h2>光を変えた場合</h2>"
    for key in ["04a-book", "cargo-3"]:
        html += (
            "<article>"
            + fig("mode0", key, "右からの低い光")
            + fig("mode2", key, "左からの低い光")
            + "</article>"
        )
    html += """<h2>印刷機 ｜ 旧版の8秒</h2><video controls muted preload="metadata" src="pull.mp4"></video><p>同梱の README.md に弱点と使い方、比較.md に形状数と寸法、資料.md に出典があります。</p></details></html>"""
    with zipfile.ZipFile(
        zipname, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as z:
        z.writestr("index.html", html)
        for p in pics:
            z.write(folder / p, p)
        for f in ["README.md", "資料.md", "比較.md", "直し方.md", "preview/pull.mp4"]:
            z.write(root / f, Path(f).name)
    with zipfile.ZipFile(zipname) as z:
        assert z.testzip() is None and len(pics) == 31 and len(z.namelist()) == 37
        for p in pics:
            im = Image.open(BytesIO(z.read(p)))
            assert im.size == (1920, 1080) and z.getinfo(p).file_size < 1000000
            im.verify()
    print(zipname.name, len(pics), zipname.stat().st_size)
    assert zipname.stat().st_size <= 25000000


if __name__ == "__main__":
    build(Path(sys.argv[1]))
