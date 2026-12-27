"""A portable, offline contact sheet with no runtime dependencies."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import html, re
from check import check,movie_checks,ROOT
sections=[
 ('園と前庭',[('evening','17時30分　西日'),('noon','白い昼'),('sunrise','夜明け　東の光')]),
 ('岩を掘った部屋',[('lamp','油の灯'),('closed','閉塞後'),('morning','棚に届く朝日')]),
 ('動き',[('close','円盤と入口　4秒'),('dawn','朝の光と布　4秒')]),
 ('丘から西へ',[('0900','9時'),('1200','12時　高度64度'),('dim','暗い昼'),('1500','15時'),('1720','17時20分')]),
 ('縮尺と近景',[('scale','身長1.70 m相当　入口1.30 m'),('jamb','01　工具の跡'),('rim','02　円盤の縁と溝'),('weave','03　麻布の折り目'),('flowers','04　春の草と石垣'),('strata','05　石灰岩と小石')])]
page="""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>岩窟墓と丘</title>
<style>
body{margin:0 auto;background:#171817;color:#e7e3d7;max-width:1500px;padding:5vw;font:16px/1.8 system-ui,sans-serif}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(325px,100%),1fr));gap:2em 1em}
figure{margin:0}img,video{width:100%;display:block;aspect-ratio:16/9}
h1,h2{font-family:serif;font-weight:500;letter-spacing:.12em}h1{font-size:clamp(2rem,5vw,4rem);margin:0}
h2{margin:2em 0 .7em;border-bottom:1px solid #635543}
figcaption,small{font-size:.87rem;color:#d1b991;margin-top:.6em}
p,li{max-width:54em;font-size:.95rem;color:#c6c3bd}
</style><small>石灰岩の地形　／　春　北緯 31.8°</small><h1>園の岩窟墓と丘</h1>
<p>静止画を選ぶと原寸で開きます。2本の動画は毎秒24コマ、音声はありません。</p>"""
dir=ROOT/'work/show'
check()
movie_checks(dir)
files=[]
for name,items in sections:
    page+='<section><h2>'+name+'</h2><main>'
    for key,caption in items:
        isvid=key in ['close','dawn']
        path=key+('.mp4' if isvid else '.jpg')
        files.append(path)
        el=(f'<video controls playsinline preload="metadata" src="{path}"></video>' if isvid else
            f'<a href="{path}"><img src="{path}" alt="{caption}"></a>')
        page+='<figure>'+el+'<figcaption>'+caption+'</figcaption></figure>'
    page+='</main></section>'
page+='<h2>見本の範囲</h2><ul>'
for line in (ROOT/'LIMITS.md').read_text().splitlines():
    if line.startswith('- '):page+='<li>'+html.escape(line[2:])+'</li>'
page+='</ul></html>'
out=ROOT/'preview/garden-tomb.zip'
with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
    z.writestr('index.html',page)
    z.write(ROOT/'LIMITS.md','LIMITS.md')
    for file in files:z.write(dir/file,file)
with ZipFile(out) as z:
    assert z.testzip() is None and len(z.namelist())==21
    assert {f for f in re.findall(r'(?:src|href)="([^"]+)"',page)}==set(files)
print(out.name,out.stat().st_size)
assert out.stat().st_size<=25_000_000
