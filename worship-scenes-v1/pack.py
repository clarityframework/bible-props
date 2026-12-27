from shoot import *
import zipfile, xml.etree.ElementTree as ET


def package():
    dest = ROOT / "preview" / "assembly.zip"
    source = ROOT / "work" / "pictures"
    planned = []
    index = (ROOT / "index.in.html").read_text()
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for i, (k, d) in enumerate(CATALOG.items()):
            num = f"{(i * 13 + 7) % 24 + 1:02d}"
            planned.append(dict(**d, num=num))
            for j in (0, 1):
                im = source / (k + str(j) + ".jpg")
                with Image.open(im) as a:
                    assert a.size == (1152, 648)
                    bright = np.array(a.convert("L"))
                    assert np.ptp(np.percentile(bright, [1, 99])) >= 55
                z.write(im, "pictures/" + num + "ab"[j] + ".jpg")
            ET.parse(ROOT / "plans" / (k + ".svg"))
            for path in [f"plans/{k}.svg", f"layouts/{k}.json", f"assembly-{k}.part.json"]:
                z.write(ROOT / path, path)
        z.writestr("index.html", index.replace("/*ITEMS*/[]", json.dumps(planned, ensure_ascii=False)))
        for ext in ("*.csv", "*.psv", "*.md"):
            for p in sorted(ROOT.glob(ext)):
                z.write(p, p.name)
    with zipfile.ZipFile(dest) as z:
        assert not z.testzip()
        assert len(set(n for n in z.namelist() if n.endswith(".jpg"))) == 48
        assert len(set(n for n in z.namelist() if n.endswith(".svg"))) == 24
    print(dest.stat().st_size)
    assert dest.stat().st_size <= 25_000_000


if __name__ == "__main__":
    package()
