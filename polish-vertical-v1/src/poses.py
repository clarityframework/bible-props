import sys
import numpy as np
from assemble import build, parts
from mesh import collect

for k in ["wool", "linen", "black_monk_down"]:
    m = build(k)
    items = {}
    for key, g in parts.items():
        if key.startswith("Body."):
            p, n, uv, c, f = collect([t for ts in g.values() for t in ts])
            items[key] = np.c_[p, n, c]
            items[key + "_f"] = f
    np.savez(sys.argv[1] + "/" + k + ".npz", **items)

    # Measured centre lines from pattern.limb, pattern.legs and pose.stance.
    landmarks = {"Hips": m.p[0]}

    def norm(v):
        return v / np.linalg.norm(v)

    for side, i, prefix in [(-1, 57, "Right"), (1, 61, "Left")]:
        a, b, c = m.hands[side]
        d = norm(c - b)
        x = norm(np.cross(d, [1, 0, 0]))
        y = norm(np.cross(d, x))
        landmarks.update(
            {
                prefix + "Arm": a,
                prefix + "Elbow": b,
                prefix + "Hand": c,
                prefix + "Hip": m.p[0] + [side * 0.084, 0, 0],
                prefix + "Knee": m.p[i],
                prefix + "Ankle": m.p[i + 1],
            }
        )
        for j, name in enumerate(["Pinky", "Ring", "Middle", "Index"]):
            start = c + d * 0.069 + (j - 1.5) * 0.017 * x
            end = start + d * (0.068 - abs(j - 1.3) * 0.012) + y * 0.011 * side
            middle = 0.46 * start + 0.54 * end - y * 0.006 * side
            for h, pt in enumerate([start, middle, end]):
                landmarks[prefix + name + str(h + 1)] = pt
    np.savez(sys.argv[1] + "/" + k + "-frame.npz", **{key: q * m.scale for key, q in landmarks.items()})
