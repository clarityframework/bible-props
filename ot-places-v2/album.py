"""Create a standalone before / after album with the same cameras and resolution."""

from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image
from shots import PAIRS


def main():
    dest = Path("preview/ot-places-v2.zip")
    dest.parent.mkdir(exist_ok=True)
    for q in (95, 94, 93, 92, 91, 90, 89, 88):
        out = BytesIO()
        with ZipFile(out, "w", compression=ZIP_DEFLATED, compresslevel=5) as z:
            z.write("see.html", "index.html")
            z.write("inscriptions.csv")
            for name, shots in PAIRS.items():
                z.write(name + ".part.json", "views/" + name + ".part.json")
                for shot in shots:
                    for var in ("base", "after"):
                        file = name + "_" + shot + ".jpg"
                        path = Path("work") / var / file
                        im = Image.open(path)
                        if im.size != (1920, 1080):
                            raise ValueError(path)
                        tmp = BytesIO()
                        im.save(tmp, "JPEG", quality=q, optimize=True, subsampling=0)
                        src = path.read_bytes()
                        z.writestr(
                            ("before" if var == "base" else var) + "/" + file,
                            min(src, tmp.getvalue(), key=len),
                        )
        print("quality", q, len(out.getbuffer()), flush=True)
        if len(out.getbuffer()) <= 25_000_000:
            with dest.open("xb") as f:
                f.write(out.getvalue())
            return
    raise ValueError("archive too large")


if __name__ == "__main__":
    main()
