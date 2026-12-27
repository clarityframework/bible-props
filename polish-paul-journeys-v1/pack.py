"""Package recorded comparisons. No remote sources, scripting or external media."""

import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

order = [
    ("road", "B"),
    ("room", "B"),
    ("forum", "B"),
    ("quay", "B"),
    ("shore", "A"),
    ("storm", "A"),
]


def pack(f):
    path = Path(__file__).parent / "preview" / "six-scenes.zip"
    path.parent.mkdir(exist_ok=True)
    index = """<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>六つの比較</title>
<style>body{max-width:1800px;margin:auto;padding:2vw;background:#171818;color:#eee;font:17px/1.7 sans-serif}section{display:flex;gap:1em}figure{margin:0;flex:1}img{width:100%}h2{border-top:1px solid #555}a{color:#eed285}@media(max-width:750px){section{display:block}}</style>
<h1>六つの比較</h1><p>それぞれ、いつごろ、どこで、何をしているように見えますか。A、B、差なしのいずれかと、そう感じた理由を先にメモしてください。絵を押すと原寸で開きます。</p>"""
    key = "番号  ファイル名  仕上げ版の側（反対側は初回）\n"
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        for i, (name, side) in enumerate(order, 1):
            key += f"{i:02}  {name}  {side}\n"
            index += f"<h2>{i:02}</h2><section>"
            progress = Image.new("RGB", (1280, 720))
            for j, folder in enumerate(["one", "two", "third", "final"]):
                src = f / folder / (name + ".jpg")
                with Image.open(src) as im:
                    assert im.size == (1280, 720)
                    progress.paste(im.resize((640, 360)), (j % 2 * 640, j // 2 * 360))
            buf = BytesIO()
            progress.save(buf, format="JPEG", quality=96, subsampling=0)
            z.writestr("progress/" + name + ".jpg", buf.getvalue())
            for letter in "AB":
                dest = f"pairs/{i:02}{letter}.jpg"
                z.write(
                    f / ("final" if side == letter else "one") / (name + ".jpg"), dest
                )
                index += f'<figure><figcaption>{letter}</figcaption><a href="{dest}"><img src="{dest}" alt="{letter}"></a></figure>'
            index += "</section>\n"
        z.writestr("index.html", index + '<p><a href="key.txt">照合表</a></p></html>')
        z.writestr("key.txt", key)
        for film in ["shore.mp4", "forum.mp4"]:
            z.write(f / "movie" / film, film)
        for file in [
            "README.md",
            "SOURCES.md",
            "検査.md",
            "比較.md",
            "直し方.md",
            "LICENSE",
        ]:
            z.write(path.parent.parent / file, file)
    with ZipFile(path) as z:
        assert z.testzip() is None
        print(len(z.namelist()), path.stat().st_size)
    assert path.stat().st_size <= 25_000_000


if __name__ == "__main__":
    pack(Path(sys.argv[1]))
