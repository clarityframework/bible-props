from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from surfaces import root


def pack():
    out = root / "preview/masonry.zip"
    out.parent.mkdir(exist_ok=True)
    with ZipFile(out, "w") as z:

        def put(f, name=None):
            z.writestr(ZipInfo(name or f.name), f.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=6)

        for name in ["index.html", "資料.md", "shapes.csv", "cards.csv", "meshes.csv", "LICENSE"]:
            put(root / name)
        for f in sorted((root / "refs").glob("*.jpg")):
            put(f, "refs/" + f.name)
        for i in range(8):
            for j in range(3):
                name = f"{i}-{j}.jpg"
                put(root / "work/gallery" / name, "images/" + name)
    with ZipFile(out) as z:
        assert z.testzip() is None
    assert out.stat().st_size <= 25000000
    print(out.stat().st_size)


if __name__ == "__main__":
    pack()
