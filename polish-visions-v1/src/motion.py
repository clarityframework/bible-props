"""Coordinates are in metres and the sample clock is 24 fps."""

from form import *


def step(u):
    v = np.clip(u, 0, 1)
    return v * v * (3 - 2 * v)


def track(name, t):
    if name in ("Door east", "Door west"):
        d = 1 if name.endswith("east") else -1
        a = -d * (0.023 + 1.25 * step((t - 0.24 - 0.15 * d) / 4.39))
        return ("rotation", [0, sin(a / 2), 0, cos(a / 2)])
    if name in ("Outer fire", "Near flame"):
        h = 0.082 * (1 - cos(t * 2 * pi / 1.632))
        return ("translation", gl([0.027 * sin(t * 4.42), 0, h]))
    if name == "Mantle cloak":
        return ("translation", None)


def curves(node, k):
    if k not in ("doors", "wheels"):
        return None
    name = node["name"].rsplit(".", 1)[0]
    if not track(name, 0):
        return None
    mode = track(name, 0)[0]
    t = np.arange(121) / 24
    if name == "Mantle cloak":
        q = np.sin(t * 1.873) * 0.008
        v = V(node["translation"]) + xyz(q * 0.72, q * 0.27, -q * 0.5)
    else:
        v = V([track(name, f)[1] for f in t])
    return mode, v


def animate(doc, acc, joints, k):
    for name, p in joints.items():
        doc["scenes"][0]["nodes"].append(len(doc["nodes"]))
        doc["nodes"].append(dict(name=name, translation=gl(p).tolist()))
    a = dict(name="Reveal", channels=[], samplers=[])
    for i, n in enumerate(doc["nodes"]):
        curve = curves(n, k)
        if curve is None:
            continue
        mode, v = curve
        if not a["channels"]:
            times = acc(np.arange(121) / 24, pos=True, motion=True)
        a["channels"].append(dict(sampler=len(a["samplers"]), target=dict(node=i, path=mode)))
        a["samplers"].append(dict(input=times, output=acc(v, motion=True), interpolation="LINEAR"))
    if a["channels"]:
        doc["animations"] = [a]
