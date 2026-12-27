"""CPU wall clock from procedural export through the first full frame."""

import time

start = time.perf_counter()
from verify import *
from build import BUILD, one
from PIL import Image

for name in BUILD:
    one(name)
exported = time.perf_counter()
a = make()
assembled = time.perf_counter()
_, _, eye, at, angle, mode = SHOTS["east1"]
view.shots["east1"] = (FILES, eye, at, angle, mode)
image = view.picture("east1", w=1280, aa=3, ao=8)
Image.fromarray(image).save(ROOT / "work" / "timed.jpg", quality=92, subsampling=0, optimize=True)
end = time.perf_counter()
row = [round(x, 5) for x in (exported - start, assembled - exported, end - assembled, end - start)]
print(row, flush=True)
assert row[-1] < 20
write("timing", "export_s assembly_s first_picture_s total_s", [row])
