"""Write exactly the same stills as the round folders."""

from pathlib import Path
from zipfile import ZipFile, ZIP_STORED

p = Path("preview/twenty.zip")
with ZipFile(p, "w", compression=ZIP_STORED) as z:
    z.write("src/album.html", "index.html")
    for name, source in [("first", 1), ("third", 3)]:
        for i in range(1, 21):
            z.write(f"round{source}/{i:02}.jpg", f"{name}/{i:02}.jpg")
    for n in [3, 11, 18]:
        z.write(f"work/{n:02}.mp4", f"{n:02}.mp4")
with ZipFile(p) as z:
    assert len(z.namelist()) == 44 and z.testzip() is None
print(p, p.stat().st_size)
assert p.stat().st_size <= 25_000_000
