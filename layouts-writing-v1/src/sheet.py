"""Full 640x360 frames, separate captions. No font files in the archive."""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import os, sys, json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import reader

OUT = ROOT / "preview"
fontdir = Path(os.environ.get("NOTO", "/usr/share/fonts/opentype/noto"))


def sheet(rows):
    bg = "#0b1019"
    white = "#eee6d2"
    sub = "#adbbcc"
    hi = "#ffbd62"
    step = 482
    W = 3408
    H = 12 * step + 238
    page = Image.new("RGB", (W, H), bg)
    pen = ImageDraw.Draw(page)

    def text(x, y, t, size=23, tint=white, title=False, anchor="lm"):
        fn = fontdir / ("NotoSerifCJK-Bold.ttc" if title else "NotoSansCJK-Regular.ttc")
        ft = ImageFont.truetype(str(fn), size, index=0)
        pen.text((x, y), t, font=ft, fill=tint, anchor=anchor)

    text(71, 86, "書 く 手", 65, hi, True)
    text(411, 89, "写す、読む、伝える", 43, white, True)
    text(
        3342,
        82,
        "12 場面   /   60 案　　　　金の枠が選定案　　　高さは地面からの距離、焦点距離は横幅 36 mm の画面に換算",
        25,
        sub,
        anchor="rm",
    )
    pen.line((72, 152, W - 72, 152), "#58606a", 2)
    for i in range(12):
        group = rows[i * 5 : i * 5 + 5]
        pick = next(s for s in group if s["chosen"])
        y = 166 + step * i
        text(72, y + 39, "%02d" % (i + 1), 28, hi)
        text(147, y + 39, pick["ja"], 35, white, True)
        text(871, y + 40, "◆  " + pick["id"].upper(), 27, hi)
        text(1033, y + 40, pick["why"], 26, white)
        for j, l in enumerate(group):
            x = 72 + 656 * j
            v = y + 80
            image = Image.open(ROOT / "work" / "tiles" / (l["id"] + ".jpg"))
            assert image.size == (640, 360)
            page.paste(image, (x, v))
            chosen = l["chosen"]
            color = hi if chosen else sub
            if chosen:
                pen.rectangle((x - 5, v - 5, x + 644, v + 364), outline=hi, width=4)
            text(x + 1, v + 387, l["id"].upper(), 21, color)
            c = l["camera"]
            text(
                x + 87,
                v + 386,
                f"{c['height_band']}   {c['height_m']:.3f} m        {c['lens_mm']} mm",
                20,
                color,
            )
            text(x + 635, v + 386, l["light"]["direction"], 20, color, anchor="rm")
    text(71, H - 26, "THE WRITING ROOMS    /    01 – 12", 16, sub)
    page.save(OUT / "sheet.jpg", quality=95, subsampling=0, optimize=True)


def quiz(selected):
    answer = [
        "筆を止めた書き手の手",
        "書き取る列の読み手",
        "荷に入れる封をした手紙",
        "床下から引き上げる本",
        "縁が焦げた紙",
        "本を読む人",
        "小さな灯に照らされた二冊",
        "読む人の声を聞く子",
        "石を刻む手",
        "並べて干した刷り紙",
        "蓋を上げた壺",
        "一つ残った机",
    ]
    js = json.dumps(
        [[s["id"] + ".jpg", a] for s, a in zip(selected, answer, strict=True)],
        ensure_ascii=False,
    )
    (OUT / "one-second.html").write_text(
        """<!doctype html>
<html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>一秒の観察</title>
<style>body{background:#10151e;color:#f4eee5;font:17px/1.7 system-ui;margin:8vh auto;max-width:46rem;text-align:center}#frame{width:320px;height:180px;margin:2rem auto;background:#070a0e;display:grid;place-items:center}button,input{font:inherit;padding:.5rem .9rem;background:#fcdb9c;border:0;border-radius:.25rem}input{background:white;max-width:55vw}li{text-align:left;margin-bottom:1.1em}p{padding:0 1em}</style>
<h1>一秒の観察</h1><div id="frame">＋</div>
<p id="label">画像が消えた後、最初に目に入ったものを短く書いてください。全部で12枚です。答えは外に送りません。</p>
<form id="test"><input id="answer" aria-label="最初に見えたもの" maxlength="150" autocomplete="off" hidden> <button id="next" disabled>準備中</button></form><ol id="report"></ol>
<script>
const trials=TRIALS, el=t=>document.getElementById(t), next=el('next'),box=el('answer'),frame=el('frame'),label=el('label');
let i=0,live=false,showing=false,timer;
for(let a=trials.length-1;a>0;a--){let b=Math.floor(Math.random()*(a+1));[trials[a],trials[b]]=[trials[b],trials[a]]}
Promise.all(trials.map(async row=>{const im=new Image(320,180);im.src=row[0];await im.decode();row.push(im)})).then(()=>{next.disabled=false;next.textContent='始める'}).catch(()=>{label.textContent='先にZIPを展開し、12枚と同じ所から開いてください。'});
function finish(){el('test').hidden=true;frame.hidden=true;label.textContent='終了です。左があなたの答え、右が意図した主役です。同じ意味の答えも数えます。';for(const [file,goal,img,reply] of trials){let item=document.createElement('li');item.textContent=file.slice(0,3)+'　'+reply+'　／　'+goal;el('report').append(item)}}
function reset(){showing=false;frame.textContent='＋';box.hidden=true;box.value='';next.textContent='次を表示';next.disabled=false;label.textContent=(i+1)+' / 12'}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&showing){clearTimeout(timer);reset();label.textContent='画面が隠れました。この回は集計から外してください。'}});
el('test').onsubmit=e=>{e.preventDefault();if(next.disabled)return;
if(!box.hidden){if(!box.value.trim())return;trials[i].push(box.value.trim());if(++i===trials.length){finish();return}reset();return}
next.disabled=true;label.textContent=(i+1)+' / 12';showing=true;
requestAnimationFrame(()=>{if(!showing)return;frame.replaceChildren(trials[i][2]);
timer=setTimeout(()=>{showing=false;frame.textContent='＋';box.hidden=false;box.focus();next.disabled=false;next.textContent='記録';label.textContent='最初に見えたものは？　分からないときは「不明」。'},1000)});
};
</script></html>""".replace("TRIALS", js)
    )


def package():
    rows = reader.records()
    picks = [s for s in rows if s["chosen"]]
    sheet(rows)
    quiz(picks)
    members = ["sheet.jpg", "one-second.html"] + [s["id"] + ".jpg" for s in picks]
    target = OUT / "layouts-writing-v1.zip"
    with ZipFile(target, "w", ZIP_DEFLATED) as z:
        for f in members:
            p = OUT / f
            if f[0].isdigit():
                assert Image.open(p).size == (1280, 720)
            z.writestr(f, p.read_bytes())
    with ZipFile(target) as z:
        assert z.testzip() is None
        assert all(z.read(f) == (OUT / f).read_bytes() for f in members)
    print(target.name, target.stat().st_size)
    assert target.stat().st_size <= 25000000


if __name__ == "__main__":
    package()
