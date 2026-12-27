"""Build a local comparison and check that no camera moved between versions."""

import json
import random
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

from geometry import DATA, ROOT
from render import titles


def snapshot(number):
    d = ROOT / f"round{number}"
    cameras = {}
    for key in titles:
        a = json.loads((DATA / (key + ".json")).read_text())
        cameras[key] = a["camera"]
        with Image.open(d / (key + ".jpg")) as pic:
            assert pic.size == (1280, 720)
    if number > 1:
        assert cameras == json.loads((ROOT / "round1/cameras.json").read_text())
    (d / "cameras.json").write_text(json.dumps(cameras, indent=2) + "\n")


def pack(directory):
    path = ROOT / "preview" / "gathering.zip"
    path.parent.mkdir(exist_ok=True)
    rng = random.SystemRandom()
    keys = list(titles)
    rng.shuffle(keys)
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        answer = "画面の番号、照合名、A の版、B の版（大きい数字が後）\n"
        page = """<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>群像の比較</title><style>
body{background:#141716;color:#eee;font:17px/1.65 sans-serif;margin:4vw;max-width:2300px}section{display:flex;gap:1.5vw}h2{border-top:1px solid #697070}figure{margin:0;flex:1}img{width:100%}a{color:#ffd389}@media(max-width:800px){section{display:block}}</style>
<h1>三つの場面</h1><p>同じ視点の絵を二枚ずつ並べました。押すと原寸で開きます。いつ、どんな場所で、何が見えますか。自然に見える方を A、B、差なしで選び、決め手を一言記録してください。</p>"""
        for i, key in enumerate(keys, 1):
            pair = [1, 3]
            rng.shuffle(pair)
            answer += f"{i} {key} {pair[0]} {pair[1]}\n"
            page += f"<h2>{i}</h2><section>"
            for version, letter in zip(pair, "AB", strict=True):
                dest = f"pairs/{i}{letter}.jpg"
                z.write(ROOT / f"round{version}" / (key + ".jpg"), dest)
                page += f'<figure><figcaption>{letter}</figcaption><a href="{dest}"><img src="{dest}" alt="{letter}"></a></figure>'
            page += "</section>"
        z.writestr(
            "index.html",
            page + '<p><a href="key.txt">選んだ後に照合する</a></p></html>',
        )
        z.writestr("key.txt", answer)
        for name in ("apart", "lamps"):
            z.write(directory / (name + ".mp4"), name + ".mp4")
        for n in [1, 2, 3]:
            for f in ("比較.md", "compare.jpg", "cameras.json"):
                z.write(ROOT / f"round{n}" / f, f"round{n}/" + f)
        for key in keys:
            z.write(DATA / (key + ".json"), "models/" + key + ".json")
            z.write(ROOT / (key + ".part.json"), key + ".part.json")
        for f in (
            "README.md",
            "直し方.md",
            "SOURCES.md",
            "使った部品.csv",
            "検査.md",
            "LICENSE",
        ):
            if f == "README.md":
                z.writestr(
                    f,
                    (ROOT / f)
                    .read_text()
                    .replace("preview/gathering.zip", "index.html"),
                )
            else:
                z.write(ROOT / f, f)
    with ZipFile(path) as z:
        assert z.testzip() is None and path.stat().st_size <= 25000000
        print(path.name, len(z.namelist()), path.stat().st_size)


if __name__ == "__main__":
    import sys

    pack(Path(sys.argv[1]))
