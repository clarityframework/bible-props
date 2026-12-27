from shoot import *
from verify import write
from zipfile import ZipFile, ZIP_DEFLATED
import json


def pack():
    rows = []
    entries = {}
    for key, mode, fn in plan():
        part, label, eye, look, angle, _ = SHOTS[key]
        img = OUT / fn
        with Image.open(img) as image:
            assert image.size == (1280, 720)
            bright = np.array(image.convert("L"))
            lo, mid, hi = np.percentile(bright, [1, 50, 99])
            assert hi - lo > 18
        dt = float((OUT / (fn + ".sec")).read_text())
        assert 0 < dt < 20
        rows.append([fn, part, label, MODES[mode], *eye, *look, angle, int(lo), int(mid), int(hi), dt])
        suffix = " " + key[-1] if key in broad and key != "plan" else ""
        entries.setdefault(
            key, dict(label=label + suffix, key=key, eye=np.round(eye, 2).tolist(), fov=angle, choices=[])
        )["choices"].append((DESC[mode], fn))
    assert len(rows) == 69 and len(set(row[0] for row in rows)) == 69
    assert len(entries) == 45
    assert len([k for k in entries if k.startswith("night")]) == 4
    assert len([k for k in entries if k.startswith("near")]) == 6
    assert all(len(entries[k]["choices"]) == 5 for k in broad if k != "plan")
    write(
        "views",
        "file part caption light x y z target_x target_y target_z fov_horizontal p01 p50 p99 frame_s",
        rows,
    )
    display = [entries[k] for k in broad] + [entry for k, entry in entries.items() if k not in broad]
    html = (ROOT / "gallery.html").read_text().replace("/*DATA*/[]", json.dumps(display, ensure_ascii=False))
    dest = ROOT / "preview" / "city.zip"
    with ZipFile(dest, "w", compression=ZIP_DEFLATED) as z:
        z.writestr("index.html", html)
        for row in rows:
            z.write(OUT / row[0], "pictures/" + row[0])
        for pattern in ("*.csv", "*.part.json", "*.md"):
            for f in sorted(ROOT.glob(pattern)):
                z.write(f, f.name)
    with ZipFile(dest) as z:
        assert not z.testzip()
    print(len(rows), dest.stat().st_size, max(row[-1] for row in rows))
    assert dest.stat().st_size <= 25_000_000


if __name__ == "__main__":
    pack()
