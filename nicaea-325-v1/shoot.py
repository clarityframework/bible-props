import sys, json, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from view import lib, ptr, V, ROOT, setshot, paint, Image


def render(key, nums=(), width=864, aa=2, ao=6, out=None):
    info = json.loads((ROOT / "scenes" / (key + ".json")).read_text())
    setshot((key,))
    if out is None:
        out = ROOT / "work"
    for name, (text, eye, look, fov, h, room) in info["shots"].items():
        if nums and name not in nums:
            continue
        cam = V([*eye, *look, fov], "f")
        lib.gallery(int(room))
        lib.prepare(width, width * 9 // 16, ao, aa, int(room), ptr(cam))
        hours = nums.get(name, [h]) if nums else [h]
        for hour in hours:
            im = Image.fromarray(paint(width, hour, aa))
            path = out / f"{key}-{name}-{hour}.jpg"
            im.save(path, quality=94, subsampling=0, optimize=True)
            print(path.name, flush=True)


if __name__ == "__main__":
    for spec in sys.argv[1:]:
        key, *args = spec.split(":")
        render(key, {} if not args else {args[0]: [int(a) for a in args[1:]] or [1]})
