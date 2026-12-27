from movie import *
import zipfile

zpath = ROOT / "preview/banks.zip"
with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as z:
    for k in keys:
        for i, group in [(1, "first"), (3, "third")]:
            z.write(f"round{i}/{k}.jpg", f"{group}/{k}.jpg")
    for k in films:
        z.write(OUT / (k + ".mp4"), k + ".mp4")
    for name in ["index.html", "LICENSE", "rights/air.txt", "rights/lake.txt"]:
        z.write(name)
with zipfile.ZipFile(zpath) as z:
    assert len(z.namelist()) == 12 and z.testzip() is None
print(zpath.stat().st_size)
assert zpath.stat().st_size <= 25000000
