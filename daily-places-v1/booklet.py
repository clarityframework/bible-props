"""Offline blind comparison, reproducible 1920 px JPEG bundle under 25 decimal MB."""

from pathlib import Path
import io
import argparse
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image
from build import NIGHT, CLOSE, KEYS, PERIODS

TITLE = dict(
    market="市場",
    inn="宿と中庭",
    meal="食事の部屋",
    house="手紙を聞く家",
    villa="中庭と書斎",
    roof="屋上",
    joiner="大工",
    tent="天幕づくり",
    potter="焼き物",
)
ERA = dict(judea="1世紀のユダヤ", roman="1〜3世紀のローマ都市", east="7世紀の東ローマ")


def html():
    page = """<!doctype html><html lang=ja><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>町の暮らし</title><style>
body{margin:auto;max-width:1152px;background:#f4f0e7;padding:4%;font:16px/1.65 system-ui;color:#402c20}
article{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(325px,100%),1fr));gap:1rem}
img{width:100%;display:block}figure{margin:0;background:#fff}
figcaption{padding:6px 14px}a{color:inherit}select,button{font-size:1rem;margin:8px;padding:6px 10px}
button{background:#574029;border:0;color:white;border-radius:6px}details{margin-block:18px}
summary{cursor:pointer;font-weight:bold;font-size:1.25rem}h1{font-weight:500}
</style><h1>町の暮らし</h1><p>4枚を見て、場所を選んでください。画像を選ぶと横1920で開きます。結果を外に送りません。</p>
<form><article id=blind></article><button>答え合わせ</button> <output></output></form>
<script>
let keys=[1,2,3,4],names=['市場','食事の部屋','宿と中庭','金持ちの家'],correct=[2,3,0,1];
for(let j=3;j;j--){let k=Math.floor(Math.random()*(1+j));[keys[j],keys[k]]=[keys[k],keys[j]]}
let deck=document.querySelector('article')
for(let k of keys){
let el=document.createElement('figure')
el.innerHTML='<a href="'+k+'.jpg"><img alt="場所" src="'+k+'.jpg"></a><select required><option value="">選択</option>'+names.map((n,i)=>'<option value="'+i+'">'+n+'</option>').join('')+'</select> <span></span>'
deck.appendChild(el)}
document.querySelector('form').onsubmit=e=>{e.preventDefault();let n=0
Array.from(deck.children).forEach((el,j)=>{let a=correct[keys[j]-1],right=String(a)===el.querySelector('select').value
if(right)n++;el.querySelector('span').textContent=(right?' ○ ':' × ')+names[a]})
document.querySelector('output').textContent=n+' / 4'}
</script><noscript>連番の4枚を開いて見比べてください。</noscript>"""

    def group(title, images):
        return (
            "<details><summary>"
            + title
            + "</summary><article>"
            + "".join(
                f'<figure><a href="{key}"><img src="{key}" loading="lazy" alt="{name}"></a><figcaption>{name}</figcaption></figure>'
                for key, name in images
            )
            + "</article></details>"
        )

    for period in PERIODS:
        page += group(
            ERA[period], [(f"{period}/{k}-{j}.jpg", TITLE[k] + str(j)) for k in KEYS for j in [1, 2]]
        )
    page += group("油灯だけの夜", [(f"east/night-{k}.jpg", TITLE[k]) for k in NIGHT])
    page += group(
        "接写",
        [
            (f"east/detail-{i + 1}.jpg", k)
            for i, k in enumerate(["籠と果物", "天秤", "荷車", "食卓", "金貨の箱", "木づち"])
        ],
    )
    page += group(
        "視線の検査",
        [(f"group/{k}.jpg", TITLE[k]) for k in ["market", "inn", "joiner", "tent", "potter"]],
    )
    return page + "</html>"


def package(src):
    target = Path("preview/daily-places-v1.zip")
    target.parent.mkdir(exist_ok=True)
    paths = sorted(src.glob("*/*.jpg"))
    assert len(paths) == len(PERIODS) * len(KEYS) * 2 + len(CLOSE) + len(NIGHT)
    links = ["inn", "villa", "market", "meal"]
    for q in [86, 83, 81, 79, 77, 75, 72]:
        with ZipFile(target, "w", ZIP_DEFLATED, compresslevel=5) as z:
            z.writestr("index.html", html())
            for p in paths:
                stream = io.BytesIO()
                with Image.open(p) as img:
                    assert img.size == (1920, 1080)
                    img.save(stream, "JPEG", quality=q, optimize=True)
                z.writestr(p.relative_to(src).as_posix(), stream.getvalue())
                for i, key in enumerate(links):
                    if p.parent.name == "east" and p.stem == key + "-1":
                        z.writestr(f"{i + 1}.jpg", stream.getvalue())
            for path in Path("reports/east").glob("*.jpg"):
                z.write(path, "group/" + path.name)
            for name in [
                "README.md",
                "直し方.md",
                "弱い所.md",
                "SOURCES.md",
                "reports/checks.csv",
                "reports/period.csv",
                "検査.md",
            ]:
                z.write(name)
        print(q, target.stat().st_size, flush=True)
        if target.stat().st_size <= 25_000_000:
            return
    raise ValueError("ZIP size")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    package(p.parse_args().source)
