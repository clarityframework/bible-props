"""Typeset a single contact sheet. No web resources, no scaling of the 60 frames."""

from base64 import b64encode
from html import escape
from zipfile import ZipFile, ZIP_STORED
from shutil import copyfile, which
from PIL import Image
from playwright.sync_api import sync_playwright
from read import *


def plate(row):
    n = row["number"]
    key = row["selected"]
    text = f"""<section><header><span class="number">{n:02}</span><h2>{escape(row["name"])}</h2><b>採用　{key}</b><p>{escape(row["reason"])}</p></header><div>"""
    for o in row["options"]:
        k = o["variant"]
        uri = b64encode(Path(f"work/plates/{n:02}{k}.jpg").read_bytes()).decode()
        c = o["camera"]
        text += f"""<figure class="{"pick" if k == key else ""}"><img src="data:image/jpeg;base64,{uri}"><figcaption><em>{k}</em>{c["eye_height_m"]:.2f} m　　{c["lens_mm"]} mm　　{o["light"]["type"]}</figcaption></figure>"""
    return text + "</div></section>"


css = """
*{margin:0;box-sizing:border-box}body{padding:40px 36px;color:#252527;background:#f4f0e7;font:25px/1 'Noto Sans CJK JP',sans-serif}
main,header,figcaption,div{display:flex;align-items:center}main{justify-content:space-between;border-bottom:3px solid #1d4140;padding:10px 0 27px}
main h1{font:700 56px/1.2 'Noto Serif CJK JP',serif;letter-spacing:.1em}
main span{font-size:28px;letter-spacing:.11em;color:#3b4b4b}
header{height:85px}section+section{margin-top:13px;border-top:2px solid #c3beb3}
header h2{font-weight:600;font-size:35px;min-width:630px}
header p{font-size:28px}
header b{background:#12645e;color:#fff;border-radius:5px;font-size:25px;padding:10px 20px;margin-right:30px}
.number{font-size:36px;color:#14615d;font-weight:600;width:82px}
div{gap:14px}figure{width:640px;background:#e5e1d8}img{display:block;width:640px;height:360px}
figcaption{gap:24px;padding:0 18px;height:53px;color:#313d41;font-size:23px}
em{font:700 28px/1 sans-serif}figure.pick{outline:6px solid #12645e;outline-offset:0}figure.pick figcaption{color:white;background:#12645e}
"""
if __name__ == "__main__":
    dest = Path("preview")
    dest.mkdir(exist_ok=True)
    files = [dest / "sheet.jpg"]
    content = (
        '<!doctype html><html lang="ja"><meta charset="utf-8"><style>'
        + css
        + "</style><main><h1>残された物</h1><span>構図の比較　／　12場面 × 5案　　　視点の高さ ・ レンズ ・ 光源</span></main>"
    )
    for row in layouts()["scenes"]:
        content += plate(row)
        n = row["number"]
        key = row["selected"]
        a = Path(f"work/large/{n:02}{key}.jpg")
        assert Image.open(a).size == (1280, 720)
        files.append(dest / a.name)
        copyfile(a, files[-1])
    with sync_playwright() as w:
        b = w.chromium.launch(executable_path=which("chromium"), headless=True)
        page = b.new_page(viewport=dict(width=3328, height=950))
        page.set_content(content)
        page.evaluate("document.fonts.ready")
        assert page.evaluate(
            "document.body.scrollWidth===innerWidth && document.images.length===60 && Array.from(document.images).every(i=>i.complete&&i.naturalWidth===640&&i.naturalHeight===360)"
        )
        page.screenshot(path=files[0], full_page=True, type="jpeg", quality=96)
        rects = page.evaluate(
            "Array.from(document.images).map(t=>{const a=t.getBoundingClientRect();return [Math.round(a.x),Math.round(a.y)]})"
        )
        tpl = Path("src/desk.html.in").read_text()
        html = tpl.replace("__GROUPS__", json.dumps(layouts()["scenes"], ensure_ascii=False, indent=1)).replace(
            "__RECTS__", json.dumps(rects, indent=1)
        )
        Path("gallery.html").write_text(html)
        b.close()
    z = dest / "evidence.zip"
    with ZipFile(z, "w", ZIP_STORED) as out:
        for p in files:
            out.write(p, p.name)
    with ZipFile(z) as out:
        assert (
            len(out.namelist()) == 13
            and out.testzip() is None
            and all(out.read(p.name) == p.read_bytes() for p in files)
        )
    assert z.stat().st_size <= 25_000_000
    print(z.stat().st_size, Image.open(files[0]).size)
