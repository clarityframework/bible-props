"""Selected settings and assembled meshes for each place. +Y is the local facing direction."""

from read import *
import sys

sys.path.insert(0, "src")
from math3d import *


def scene(n):
    plan = get(n)
    return plan, [part for item in plan["objects"] for part in expand(item)]


def size(parts):
    return np.ptp(np.vstack([v[:, :3] for v, f, m in parts]), 0)


def triangles(o):
    return np.vstack([v[f, :3].astype(float) for v, f, t in expand(o)])


def below(mesh, x, y, limit):
    # Downward ray with a height cap, in the vertical direction.
    a, b, c = mesh.transpose(1, 0, 2)
    b = b - a
    c = c - a

    def cross(p, q):
        return p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]

    den = cross(b, c)
    den = np.where(abs(den) < 1e-11, np.nan, den)
    p = V([x, y, 0]) - a
    u = cross(p, c) / den
    v = cross(b, p) / den
    z = a[:, 2] + u * b[:, 2] + v * c[:, 2]
    ok = (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (z <= limit)
    if not ok.any():
        raise ValueError("no surface under this point")
    return z[ok].max()


def floor_mesh(plan):
    return np.vstack([triangles(a) for a in plan["objects"] if not a["asset"].startswith("body_")])


def ground(n, x, y):
    return below(floor_mesh(get(n)), x, y, 0.14)


def card(n):
    take, parts = scene(n)
    row = layouts()["scenes"][n - 1]
    c = take["camera"]
    o = take["objects"]
    tags = [x for x in o if x["role"] == "主役"]
    w = list(dict.fromkeys([s for t in tags for s in (t["kind"], t["asset"])]))
    if n == 12:
        w = ["静かな空", "空", "sky"]
    d = dict(
        name=f"closing{n:02}",
        kind="place",
        ja=row["name"],
        words=w,
        module="parts.py",
        call=f"scene({n})",
        size_m=size(parts).astype(float).round(7),
        views=[dict(eye=c["eye"], look=c["look"], lens=c["lens_mm"], says=row["intent"])],
        light=dict(sun=take["light"]["to_light"]),
        never=["遺構の寸法の推定", "人物の正面の接写", "移動中の接触判定"],
        **{"from": "SOURCES.md と inputs.csv。構図と自作コードは MIT。"},
    )
    seats = [
        [*a["base_m"][:2], a["base_m"][2] + a["size_m"][2], a["yaw_deg"]] for a in o if a["role"] == "着席点"
    ]
    marks = [[*a["mark_m"][:2], a["yaw_deg"]] for a in o if "mark_m" in a and a["asset"] != "body_sit"]
    if seats:
        d["seat"] = seats
    if marks:
        d["stand"] = marks
    if seats or marks:
        d["ground"] = f"ground({n}, x, y) -> z"
    return d


if __name__ == "__main__":
    for n in range(1, 13):
        d = card(n)
        save(d["name"] + ".part.json", d)
