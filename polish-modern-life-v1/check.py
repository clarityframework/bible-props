"""Use public cards and the geometry actually decoded by the renderer."""

import ast, hashlib
import stage
from stage import *
from timebase import split, keys
from person import X, Y, Z, D
from mesh import spin


def call(a):
    assert a["module"] == "stage.py"
    expr = ast.parse(a["call"], mode="eval").body
    assert expr.func.id == "make" and not expr.keywords and len(expr.args) == 1
    return stage.make(ast.literal_eval(expr.args[0]))


def save_rows(name, fields, rows):
    with (ROOT / f"checks/{name}.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


def proxy(h):
    # 1.70 m in extension, constant lengths of calf and thigh.
    z = 0.09
    calf = 0.433
    thigh = 0.438
    y = 0 if h is None else h + 0.089
    full = z + calf + thigh
    hip = full if h is None else y
    reach = np.sqrt(max(0, thigh**2 - (hip - z - calf) ** 2))
    top = hip + 1.70 - full
    skeleton = []
    feet = []
    for d in D:
        base = X * d * 0.096
        knee = base + reach * Y + Z * (z + calf)
        pelvis = base + Z * hip
        heel = base + Y * reach + Z * z
        skeleton.extend(
            [
                heel,
                knee,
                pelvis,
                Z * top,
                base * 1.91 + Z * (hip + 0.499),
                base * 1.91 + Z * (hip + 0.061) + Y * 0.143,
            ]
        )
        feet.extend(
            [
                base + X * u + Y * (v + reach)
                for u in [-0.051, 0, 0.051]
                for v in [-0.064, -0.013, 0.064, 0.129, 0.175]
            ]
        )
        assert abs(np.linalg.norm(knee - pelvis) - thigh) < 1e-6
    return V(feet), V(skeleton), top


def place(k, q, seated):
    x, y, *rest = q
    a = rest[-1]
    floor = ground(x, y)
    center = V([x, y, floor])
    seat = rest[0] if seated else None
    soles, rig, top = proxy(seat - floor if seated else None)
    R = spin(np.radians(a + 180))  # anchors face -Y at yaw zero
    body = center + rig @ R.T
    contact = center + soles @ R.T
    gap = abs(cast(contact + 0.085 * Z, -Z)[0] - 0.085).max()
    h = seat + 0.021 if seated else floor + 0.038
    around = V(
        [[0.143 * cos(t), 0.143 * sin(t), h] for t in np.linspace(0, 2 * pi, 13)] + [[0, 0, h]]
    ) + [x, y, 0]
    free = cast(around, Z)[0].min() + h
    assert gap < 0.01 and free >= body[:, 2].max(), (k, q, floor, gap, free)
    assert cast(contact + 0.019 * Z, Z)[0].min() > 0.473, (k, q)
    sup = 0
    if seated:
        t, n = cast(
            V([[x + i, y + j, seat + 0.075] for i in [-0.078, 0.078] for j in [-0.059, 0.059]]), -Z
        )
        sup = abs(t - 0.075).max()
        assert sup < 0.006, (k, q, n, sup)
    return [
        k,
        "seat" if seated else "stand",
        x,
        y,
        seat,
        a,
        round(floor, 6),
        round(1000 * gap, 4),
        round(sup * 1000, 4),
    ]


def check_scene(k):
    a = json.loads((ROOT / f"weekday-{k}.part.json").read_text())
    s = call(a)
    assert a == card(k, s)
    b = json.loads((ROOT / f"placements/{k}.json").read_text())
    assert b["objects"] == s["objects"] and b["environment"] == illumination(s)
    for tag in ("stand", "seat"):
        for anchor in a.get(tag, []):
            locations.append(place(k, anchor, tag == "seat"))
    for v in a["views"]:
        ray = V(v["look"]) - v["eye"]
        traversal = 0
        hit = ""
        for _ in range(24):
            t, n = cast(V(v["eye"]) + unit(ray) * traversal, ray)
            hit, mat = n[0]
            traversal += t[0]
            if mat not in ("Glass", "Condensate", "Dew", "Rain"):
                break
            traversal += 0.001
        assert hit not in (
            "Room",
            "Floor",
            "Ceiling",
            "Side panel",
            "Window channel",
            "EastPartition",
            "KitchenWall",
            "End",
            "Window post",
            "Garage wall",
            "sky",
        ) or traversal > np.linalg.norm(ray), (k, hit, traversal)
        assert traversal > 0.38, (k, hit, traversal)
        focus.append([k, hit, round(traversal, 5), round(float(np.linalg.norm(ray)), 5)])
    f = s["glb"]
    assert s["load_s"] < 60 and f.stat().st_size <= 30000000
    raw, _ = split(f)
    assert all(n["name"] for n in raw["nodes"])
    joints = {
        n["name"]: V(n["translation"])[[0, 2, 1]] * [1, -1, 1] for n in raw["nodes"] if "mesh" not in n
    }
    assert len(joints) >= 40
    assert "Hips" in joints
    if k in DYNAMIC:
        tracks = keys(k)
        assert max(abs(np.diff(v, 2, axis=0)).max() for v in tracks.values()) < 0.001
        assert all(n not in tracks for n in joints if "Toe" in n or "Foot" in n)
    table.append(
        [
            k,
            len(s["objects"]),
            len(stage.live.f),
            f.stat().st_size,
            len(s["stand"]),
            len(s["seat"]),
            round(s["load_s"], 4),
            hashlib.sha256(f.read_bytes()).hexdigest(),
        ]
    )
    print(table[-1][:-1], flush=True)


if __name__ == "__main__":
    assert abs(proxy(None)[2] - 1.7) < 1e-6 and not sys.flags.optimize
    locations = []
    table = []
    focus = []
    for k in LABELS:
        check_scene(k)
    for n, data, fields in [
        ("contact", locations, "set mode x y seat_z yaw floor gap_mm support_mm"),
        ("sets", table, "set nodes triangles bytes stand seat load_s sha256"),
        ("camera", focus, "set first_opaque range_m aim_m"),
    ]:
        save_rows(n, fields, data)
    print(len(locations), max(q[7] for q in locations))
