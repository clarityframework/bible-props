"""Make an offline review sheet and a six-view selection."""

import io
import zipfile

from PIL import Image, ImageDraw

from parts import ROOT, read_table

FEATURES = {"03", "04", "08", "10", "14", "17"}


def number(d, x, y, ids):
    # Seven segment digits, no fonts required.
    segments = [
        (0, 0, 12, 0),
        (12, 0, 12, 11),
        (12, 11, 12, 22),
        (0, 22, 12, 22),
        (0, 11, 0, 22),
        (0, 0, 0, 11),
        (0, 11, 12, 11),
    ]
    masks = [63, 6, 91, 79, 102, 109, 125, 7, 127, 111]
    d.rounded_rectangle((x, y, x + 55, y + 37), radius=7, fill="#152025")
    for j, id in enumerate(ids):
        for k, (a, b, c, e) in enumerate(segments):
            if masks[int(id)] & (1 << k):
                d.line(
                    (x + 10 + 21 * j + a, y + 7 + b, x + 10 + 21 * j + c, y + 7 + e),
                    fill="#ffe0a7",
                    width=3,
                )


def album(work):
    target = ROOT / "preview" / "scene-integration-v1.zip"
    target.parent.mkdir(exist_ok=True)
    info = {r["id"]: r for r in read_table(work / "scenes.csv")}
    table = read_table(ROOT / "scenes.csv")
    if len(info) != 20 or len(table) != 20:
        raise ValueError("20 scenes")
    mono = Image.new("RGB", (2640, 1900), "#142024")
    d = ImageDraw.Draw(mono)
    html = """<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>場所と道具 ｜ 20の組み合わせ</title>
    <style>*{box-sizing:border-box}body{margin:0;background:#142024;color:#f7f1e6;font:16px/1.7 system-ui}main,header,footer{width:min(95%,1680px);margin:2rem auto}h1{font:500 clamp(24px,3vw,42px) serif;margin:0}a,strong{color:#fedca0}a{text-underline-offset:.28em}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(355px,100%),1fr));gap:28px 16px}figure{margin:0}img{display:block;width:100%;aspect-ratio:16/9}small{display:block;font-variant-numeric:tabular-nums;color:#aec1c4}figcaption{padding-top:.45rem}span{float:right;font-size:.82em;color:#ffd18b}footer,header{border-bottom:1px solid #567175;padding-bottom:1rem}</style>
    <header><small>01 — 20　／　空間と寸法</small><h1>場所と道具の組み合わせ</h1><p>灰色の人形は立位で1.70 m。時間は読み込みと組み立ての実測です。<a href="sheet.jpg">一覧を1枚で開く</a></p></header><main>"""
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for i, r in enumerate(table):
            k = r["id"]
            s = info[k]
            path = work / ("detail" if k in FEATURES else "") / (k + ".jpg")
            v = Image.open(path)
            if v.size != (1920, 1080):
                raise ValueError(k)
            thumb = v.resize((640, 360), Image.Resampling.LANCZOS)
            x = i % 4 * 660 + 10
            y = i // 4 * 380 + 10
            mono.paste(thumb, (x, y))
            number(d, x + 8, y + 8, k)
            body = io.BytesIO()
            thumb.save(body, format="JPEG", quality=92, subsampling=0)
            z.writestr("grid/" + k + ".jpg", body.getvalue())
            pic = f'<img alt="{r["title"]}" src="grid/{k}.jpg">'
            flag = ""
            if k in FEATURES:
                z.write(path, "full/" + k + ".jpg")
                pic = f'<a href="full/{k}.jpg">{pic}</a>'
                flag = "<span>1920 px ↗</span>"
            html += f"<figure>{pic}<figcaption>{flag}<strong>{k}</strong>　{r['title']}</figcaption><small>人形 {s['people']}　追加 {s['props']} 点　支持 {s['supports']} か所　{float(s['assemble_s']):.3f} 秒</small></figure>"
        html += '</main><footer>机・椅子・足裏は別々の面で判定。入力部品の内部の接合や、動作中の接触は対象外です。<br><a href="問題.md">接続時の問題</a>　<a href="資料.md">出典</a>　<a href="README.md">使い方と弱点</a></footer></html>'
        z.writestr("index.html", html)
        body = io.BytesIO()
        mono.save(body, format="JPEG", quality=93, subsampling=0)
        z.writestr("sheet.jpg", body.getvalue())
        for doc in (
            "README.md",
            "規約.md",
            "直し方.md",
            "問題.md",
            "資料.md",
            "LICENSE",
            "adapters.csv",
            "scenes.csv",
        ):
            z.write(ROOT / doc, doc)
        for report in (ROOT / "reports").glob("*.csv"):
            z.write(report, "reports/" + report.name)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for name in z.namelist():
            if name.endswith(".jpg"):
                Image.open(io.BytesIO(z.read(name))).verify()
        assert len([n for n in z.namelist() if n.startswith("full/")]) == 6
        assert len([n for n in z.namelist() if n.startswith("grid/")]) == 20
    assert target.stat().st_size <= 25_000_000
    print(target.name, target.stat().st_size)


if __name__ == "__main__":
    album(ROOT / "work")
