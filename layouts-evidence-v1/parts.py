"""Return a scale model for each selected frame. These are tabletop and excavation props."""

import sys

sys.path.insert(0, "src")
from math3d import *
from read import *


def still_life(n):
    plan = get(n)
    return plan, [part for o in plan["objects"] for part in expand(o)]


def size(mesh):
    p = np.vstack([v[:, :3] for v, f, t in mesh])
    return np.ptp(p, axis=0)


def card(n):
    plan, parts = still_life(n)
    g = layouts()["scenes"][n - 1]
    c = plan["camera"]
    subset = [o for o in plan["objects"] if o["role"] == "主役"]
    return dict(
        name=f"evidence{n:02}",
        kind="prop",
        ja=g["name"],
        words=list(dict.fromkeys([s for o in subset for s in (o["kind"], o["asset"])])),
        module="parts.py",
        call=f"still_life({n})",
        size_m=size(parts).astype("d").round(7),
        views=[dict(eye=c["eye"], look=c["look"], lens=c["lens_mm"], says=g["intent"])],
        light=dict(sun=plan["light"]["to_light"]),
        never=["人を立たせる床", "実在の文書の転記", "年代の特定"],
        **{"from": "SOURCES.md と inputs.csv。構図と自作コードは MIT。"},
    )


if __name__ == "__main__":
    for n in range(1, 13):
        d = card(n)
        save(d["name"] + ".part.json", d)
