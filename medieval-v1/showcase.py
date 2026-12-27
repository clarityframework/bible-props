"""Create the self-contained gallery. Run after build.py all, review.py and audit.py."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image
import io, os

aliases = {
    "gallery/romanesque_outside.jpg": "gallery/u4.jpg",
    "gallery/gothic_outside.jpg": "gallery/h8.jpg",
    "gallery/romanesque_inside.jpg": "gallery/k6.jpg",
    "gallery/gothic_inside.jpg": "light/p3.jpg",
}


def assemble(folder, level):
    data = io.BytesIO()
    with ZipFile(data, "w", compression=ZIP_DEFLATED, compresslevel=8) as z:
        for f in [
            "compare.html",
            "README.md",
            "SOURCES.md",
            "直し方.md",
            "弱い所.md",
            "検査.md",
            "tests/results.csv",
            "tests/light.json",
        ]:
            z.write(f)
        photos = list(folder.glob("*/*.jpg")) + list(Path("tests").glob("*_scale.jpg"))
        assert len(photos) == 46, len(photos)
        for path in sorted(photos):
            name = str(path.relative_to(folder)) if path.is_relative_to(folder) else "scale/" + path.name
            with Image.open(path) as im:
                assert im.size == (1920, 1080)
                # Keep the complete inspection plates. Reduce JPEG quality of distant exteriors first.
                if level < 92 and (name.endswith("_outside.jpg") or name.startswith("scale/")):
                    temp = io.BytesIO()
                    im.save(temp, quality=level, optimize=True)
                    payload = temp.getvalue()
                else:
                    payload = path.read_bytes()
            assert len(payload) < 1_000_000
            z.writestr(aliases.get(name, name), payload)
    return data.getvalue()


if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    for q in [92, 90, 88, 85, 80]:
        item = assemble(Path("out"), q)
        if len(item) <= 25_000_000:
            break
    assert len(item) <= 25_000_000
    Path("preview").mkdir(exist_ok=True)
    Path("preview/medieval-v1.zip").write_bytes(item)
    print(len(item), q)
