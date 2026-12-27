"""Load one finished set, with the same local axes as its placement table."""

from cycle import *
from render import ptr
from viewdata import LABELS
import csv

live = None


def cast(points, dirs):
    x = np.ascontiguousarray(points, "f").reshape(-1, 3)
    d = np.ascontiguousarray(np.broadcast_to(unit(V(dirs)), x.shape), "f")
    t = np.empty(len(x), "f")
    j = np.empty(len(x), "i")
    live.lib.rangeQuery(len(x), ptr(x), ptr(d), ptr(t), ptr(j))
    result = []
    for i in j:
        result.append(
            ("sky", "") if i < 0 else live.sequence[np.searchsorted(live.ends, i, side="right")]
        )
    return t.astype(float), result


def ground(x, y):
    t, name = cast([x, y, 0.142], -Z)
    if t[0] > 0.289:
        raise ValueError("outside the walkable plane")
    return float(0.142 - t[0])


def make(name="ward"):
    global live
    if name not in LABELS:
        raise ValueError(name)
    a = json.loads((ROOT / f"models/{name}.json").read_text())
    start = time.perf_counter()
    live = Stage(name)
    live.sequence = []
    live.ends = []
    catalog = []
    total = 0
    for node, prims in live.nodes.items():
        coords = []
        for mat, (vertices, faces) in prims.items():
            coords.append(vertices[:, :3])
            total += len(faces)
            live.ends.append(total)
            live.sequence.append((node, mat))
        p = np.concatenate(coords, axis=0).astype(float)
        lo = p.min(0)
        hi = p.max(0)
        catalog.append(
            dict(
                node=node,
                centre_m=((lo + hi) * 0.5).round(6).tolist(),
                size_m=(hi - lo).round(6).tolist(),
                origin_m=[0, 0, 0],
                euler_deg=[0, 0, 0],
                scale=[1, 1, 1],
                materials=list(prims),
            )
        )
    t = time.perf_counter() - start
    return dict(
        **a,
        glb=ROOT / f"models/{name}.glb",
        objects=catalog,
        load_s=t,
        ground=ground,
        size_m=np.ptp(live.v[:, :3].astype(float), axis=0).round(6).tolist(),
    )


def illumination(data):
    sun, key, ambient, sky, power, mode, glow, exposure, fog = HOURS[data["hour"]]
    if data["name"] == "sedan":
        key, ambient, sky, power, glow, exposure, fog = (
            [0.072, 0.13, 0.278],
            [0.026, 0.039, 0.082],
            [0.015, 0.027, 0.061],
            0.58,
            0.82,
            1.038,
            0.002,
        )
    return dict(
        sun=sun.tolist(),
        key=key,
        ambient=ambient,
        sky=sky,
        power=power,
        mode=mode,
        glow=glow,
        exposure=exposure,
        fog=fog,
    )


def card(k, s):
    title, tags, says = LABELS[k]
    a = dict(
        name="weekday-" + k,
        kind="place",
        ja=title,
        words=tags.split(),
        module="stage.py",
        call=f"make('{k}')",
        world="modern",
        hours=[s["hour"]],
        size_m=s["size_m"],
        ground="ground(x,y) -> z",
        stand=s["stand"],
        views=[dict(eye=s["eye"], look=s["look"], lens=s["lens"], hour=s["hour"], says=says)],
        light=dict(sun=illumination(s)["sun"], lamps=[p[:3] for p in s["lamps"]]),
        never=["史跡の復元", "人物がいる席への重ね置き", "建築図面"],
    )
    if s["seat"]:
        a["seat"] = s["seat"]
    a["from"] = f"models/{k}.glb, code-built. MIT for new parts. See 資料.md."
    return a


def export():
    (ROOT / "placements").mkdir(exist_ok=True)
    for k in LABELS:
        a = make(k)
        record = {
            q: a[q]
            for q in (
                "name",
                "metres",
                "up",
                "eye",
                "look",
                "lens",
                "hour",
                "person",
                "lamps",
                "objects",
                "stand",
                "seat",
            )
        }
        record.update(environment=illumination(a), file="models/" + k + ".glb")
        for path, data in [(f"weekday-{k}.part.json", card(k, a)), (f"placements/{k}.json", record)]:
            (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    export()
