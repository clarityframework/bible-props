"""Two cameras on each GLB. Uses scene zero (the regular group)."""

from build import *
import view
from PIL import Image


def load(k):
    return json.loads((ROOT / "layouts" / (k + ".json")).read_text())


def cameras(k):
    z = {
        "supper": 0.59,
        "homecup": 0.903,
        "family": 0.943,
        "altar": 1.101,
        "porch": 1.363,
        "vows": 1.267,
        "stream": 0.94,
        "niche": 0.985,
        "linen": 0.945,
        "cloister": 0.903,
        "cemetery": 1.0,
        "pulpit": 1.847,
        "refectory": 1.02,
        "roll": 1.19,
        "gather": 1.14,
        "prayer": 1.15,
    }.get(k, 1.057)
    high = [[-0.28, -6.748, 3.218], [0, -0.214, z], 65]
    low = [[2.927, -3.184, 1.94], [0, 0, z], 55]
    if k in ["supper", "homecup", "family", "feast"]:
        high = [[0, -6.285, 3.417], [0, 0.419, z - 0.105], 75]
    if k in ("supper", "homecup", "family"):
        low = [[-1.916, -2.761, 1.798], [0.014, 0.499, z], 59]
    if k in ("stream", "basin", "octagon", "font"):
        low = [[-1.86, -2.098, 1.763], [0.056, 0.024, z], 72]
    if k in MOURN:
        low = [[0.826, -1.987, 1.678], [0, 0.015, z], 68]
    if k in ["cloister", "cemetery"]:
        low = [[0.463, -1.938, 1.526], [0, 0.029, z + 0.027], 65]
    if k == "feast":
        low = [[-0.32, -2.322, 1.47], [0, 0.861, 1.212], 58]
    if k in ("vows", "porch"):
        high = [[-0.201, -5.387, 2.411], [0, 0.18, 1.44], 63]
    if k in ("porch", "vows"):
        low = [[-0.416, -2.519, 1.676], [0, 1.081, 1.282], 53]
    if k in ("pulpit", "pews", "roll", "refectory", "office"):
        low = [[-0.92, -2.146, z + 0.913], [0, 0.191, z], 52]
    if k in ("prayer", "gather"):
        low = [[-0.288, -3.381, 1.343], [0, 0.031, 1.164], 61]
    if k == "office":
        low = [[-0.718, -2.619, 1.514], [0, 0.164, 1.221], 61]
    if k == "refectory":
        low = [[-0.812, -2.264, 1.764], [0, 0.203, 1.193], 54]
    if k == "homecup":
        low = [[1.389, -0.913, 1.644], [0.134, 0.517, 0.976], 77]
    if k == "octagon":
        high = [[0.63, -7.111, 4.173], [0, -0.055, 1.854], 72]
    if k in ("altar", "todaycup", "plain"):
        low = [[1.147, -1.874, 1.76], [0, 0.046, 1.21], 68]
    if k == "plain":
        low = [[0.22, -2.194, 1.556], [-0.557, 0.091, 1.034], 78]
    if k == "altar":
        low = [[1.658, -1.738, 1.746], [0.125, 0.047, 1.184], 65]
    if k == "todaycup":
        low = [[0.731, -1.719, 1.713], [0, 0.23, 1.243], 62]
    if k in ("basin", "octagon", "stream"):
        x = 0.26 if k == "stream" else -0.537
        high[1] = [x, 0, 1.02 if k != "octagon" else 1.313]
        low[1] = [x, 0, 1.011]
        if k == "octagon":
            low[0] = [-2.24, -2.313, 1.627]
    if k == "supper":
        high[1] = [0, 0, 0.48]
        low[1] = [-0.177, 0, 0.448]
    if k == "homecup":
        low[1] = [-0.225, 0.015, 0.84]
    if k == "plain":
        low[1] = [-0.25, 0, 1.027]
    if k == "feast":
        high[1] = [0, 0, 0.88]
        low[1] = [-0.49, 1.267, 1.293]
        low[2] = 64
    if k == "family":
        low[1] = [0, 0.335, 0.844]
        low[0] = [-1.236, -1.816, 1.689]
        low[2] = 72
    if k == "roll":
        low[1] = [0, 0, 1.064]
    if k == "pulpit":
        low[1] = [0, 0, 1.768]
    if k == "prayer":
        low = [[0.25, -2.544, 0.674], [-1.16, -1.36, 0.626], 80]
    if k == "pews":
        low = [[0.201, -2.52, 1.028], [-1.181, -1.568, 0.784], 75]
    if k == "roll":
        low[0] = [-0.62, -2.229, 1.862]
    if k == "cloister":
        low[1] = [0, 0.051, 0.988]
    if k == "cemetery":
        low[1] = [0, 0.051, 1.134]
    return high, low


def draw(key, mode, w, aa, ao):
    view.setshot((key,))
    view.lib.gallery(int(key not in OUTDOOR))
    for i, (eye, at, fov) in enumerate(cameras(key)):
        view.shots[key] = ((key,), eye, at, fov, mode)
        yield i, view.picture(key, w=w, aa=aa, ao=ao)


if __name__ == "__main__":
    test = "--draft" in sys.argv
    folder = ROOT / "work" / ("small" if test else "pictures")
    folder.mkdir(exist_ok=True)
    for key in [e for e in sys.argv[1:] if not e.startswith("-")] or CATALOG:
        data = load(key)
        for i, arr in draw(key, data["mode"], *((480, 1, 5) if test else (1152, 3, 12))):
            Image.fromarray(arr).save(
                folder / (key + str(i) + ".jpg"), quality=92, optimize=True, subsampling=0
            )
        print(key, flush=True)
