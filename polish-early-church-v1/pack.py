import zipfile, subprocess
from atrium import *

dest = ROOT / "results" / "pairs"
dest.mkdir(exist_ok=True)
for name in ids:
    for i in range(1, 4):
        subprocess.run(
            [
                "montage",
                f"results/r{i}/{name}.jpg",
                f"results/r{i + 1}/{name}.jpg",
                "-background",
                "#2a241f",
                "-tile",
                "2x1",
                "-geometry",
                "800x450+2+2",
                "-quality",
                "91",
                str(dest / f"{i}-{name}.jpg"),
            ],
            check=True,
        )
zpath = ROOT / "preview/rome.zip"
with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as z:
    for name in ids:
        for i, label in ((1, "first"), (4, "third")):
            z.write(f"results/r{i}/{name}.jpg", f"{label}/{name}.jpg")
    for name in ("door", "nave"):
        z.write(f"work/{name}.mp4", name + ".mp4")
    z.write("index.html")
    z.write("LICENSE")
with zipfile.ZipFile(zpath) as z:
    assert len(z.namelist()) == 16 and not z.testzip()
print(zpath.stat().st_size)
assert zpath.stat().st_size <= 25000000
