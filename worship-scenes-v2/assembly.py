"""Read one furnished setting with its ordered actions, markers and sight lines."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shoot import *
from view import ptr


def hit(p, dir):
    o = V(p, "f")
    d = unit(V(dir)).astype("f")
    q = np.zeros(1, "f")
    idx = view.lib.first(ptr(o), ptr(d), ptr(q))
    return ("sky" if idx < 0 else view.labels[idx]), float(q[0])


def floor_for(k, x, y):
    # Reference height on the platform and the three steps. Furniture is excluded.
    if k == "pulpit":
        if abs(x) <= 1.1145 and -0.402 <= y <= 1.54:
            return 0.634
        if 0.002 < y < 1.138:
            for i in range(3):
                if abs(x - 1.267 - i * 0.35) <= 0.172:
                    return (3 - i) * 0.158
    return 0.0


def make(key="stream"):
    data = load(key)
    view.setshot((key,))
    data.update(
        files=[ROOT / "models" / (f + ".glb") for f in (key,"people-"+key)],
        ground=lambda x, y: floor_for(key, x, y),
        size_m=view.extents[key],
        cameras=cameras(key),
    )
    data["stand"] = [
        a["base"][:2] + [a["yaw_deg"]] for a in data["people"] if a["default"] and a["pose"] == "stand"
    ]
    if key == "supper":
        data["stand"] = [[0.0, -1.572, 90.0]]
    data["seat"] = [a["point"] for a in data["seats"] if int(a["person"][1:]) <= data["normal"]]
    return data


def ground(x, y):
    return floor_for(view.active[0][0], x, y)


if __name__ == "__main__":
    for k in CATALOG:
        print(k, end=" ")
        data = make(k)
        for eye, at, fov in data["cameras"]:
            n, d = hit(eye, V(at) - eye)
            print(n, round(d, 2), end=" | ")
        print()
