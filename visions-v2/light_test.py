"""Check light transport with actual source-to-receiver samples."""

from render import *


def check(key, light, points, solid=False):
    obj = make(key)
    src = V(light[:3])
    hit = []
    clear = []
    for p in points:
        seg = src - p
        name, distance = obj.probe(p, seg, solid)
        if distance < np.linalg.norm(seg) - 0.068:
            hit.append(name)
        else:
            clear.append(name)
    print(key, "blocked", len(hit), "open", len(clear), "by", set(hit))
    return hit, clear


def probes():
    rows = []
    for k in ("visit", "doors"):
        obj = World(k)
        if k == "visit":
            sources = lamps(k, 3.0)[0][-2]
            points = V(
                [[x, y, 0.015] for x in lin(-4.6, 4.6, 40) for y in lin(-6, 1, 36)]
            )
            hit, clear = check(k, sources, points)
            assert hit.count("Epiphany") > 20 and len(clear) > 20
            rows.append([k, 3, len(hit), len(clear)])
            hit, clear = check(k, sources, points, True)
            assert hit.count("Epiphany") > 20 and len(clear) > 20
            rows.append(["visit_solids", 3, len(hit), len(clear)])
        else:
            sources = lamps(k, 5.9)[0][0]
            points = V(
                [[x, -3, z] for x in lin(-5.0, 5.0, 46) for z in lin(3.45, 10.0, 32)]
            )
            results = []
            for t in [0.0, 5.9]:
                obj.set(t)
                visible = blocked = 0
                for p in points:
                    v = sources[:3] - p
                    label, dist = obj.probe(p, v)
                    if dist >= np.linalg.norm(v) - 0.068:
                        visible += 1
                    else:
                        blocked += 1
                results.append(visible)
                rows.append([k, t, blocked, visible])
            assert results[1] - results[0] > 150
    print(rows)
    write("occlusion", "scene second blocked open", rows)


if __name__ == "__main__":
    probes()
