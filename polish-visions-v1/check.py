"""Re-read cards and GLBs. Measure the floor directly at both footwear meshes."""

from cards import *
from motion import curves
import ast, csv, hashlib


def write_table(name, cols, rows):
    with (ROOT / "checks" / (name + ".csv")).open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(cols.split())
        out.writerows(rows)


def from_card(raw):
    assert raw["module"] == "stage.py"
    expr = ast.parse(raw["call"], mode="eval").body
    assert (
        isinstance(expr, ast.Call)
        and expr.func.id == "make"
        and len(expr.args) == 1
        and not expr.keywords
    )
    return make(ast.literal_eval(expr.args[0]))


def support(w, origin, yaw_deg):
    # Reuse the clothed figure for the designated location, including both sandals.
    ref, angle = w.info["person"]
    rot = yaw(np.radians(yaw_deg - angle))
    out = []
    for (n, v, f, k), tf in zip(w.data, w.tf):
        if not n.startswith(
            (
                "Head.",
                "Head hair.",
                "Ankle skin.",
                "Hand.",
                "Sandals.",
                "Sleeve.",
                "Neck.",
                "Mantle cloak.",
                "Long coat.",
                "Scarf.",
            )
        ):
            continue
        vertices = (v[:, :3] @ yaw(tf[3]) + tf[:3] - ref) @ rot + origin
        out.append(vertices)
        if n.startswith("Sandals."):
            shoes = vertices
    z = np.vstack(out)[:, 2]
    assert abs(np.ptp(z) - 1.70) < 0.002, (w.key, np.ptp(z))
    mid = len(shoes) // 2
    assert mid * 2 == len(shoes)
    probes = []
    for foot in [shoes[:mid], shoes[mid:]]:
        a = foot[foot[:, 2] < origin[2] + 0.0085].copy()
        assert len(a) >= 15
        for point in a:
            surf, r = w.probe([*point[:2], origin[2] + 0.024], -Z)
            assert surf.split(".")[0] in ("Valley bed", "Footing", "Promontory", "Smouldering earth"), (
                w.key,
                surf,
            )
            probes.append(abs(r - 0.024))
    gap = max(probes)
    assert gap < 0.01, (w.key, gap)
    for a in np.arange(0, 2 * np.pi, 0.44):
        d = V([0.194 * cos(a), 0.194 * sin(a), 0.031])
        _, r = w.probe(origin + d, Z)
        assert r > 1.68, (w.key, r)
    return [w.key, *origin, yaw_deg, len(probes), round(1000 * gap, 5), round(float(np.ptp(z)), 6)]


def motion_test(w):
    assert len(w.joints) == 47 and bool(w.tracks) == (w.key in DYNAMIC)
    if not w.tracks:
        return
    delta = 0.0
    for j, n in enumerate(w.doc["nodes"]):
        if "mesh" not in n:
            assert j not in w.tracks
            continue
        curve = curves(n, w.key)
        if curve is None:
            assert j not in w.tracks
            continue
        mode, v = w.tracks[j]
        assert curve[0] == mode and v.shape[0] == 121 and np.max(abs(v - curve[1])) < 1e-6
        delta = max(delta, float(np.max(abs(np.diff(v, n=2, axis=0)))))
        if mode == "rotation":
            assert np.max(abs(np.linalg.norm(v, axis=1) - 1)) < 1e-6
    assert delta < 0.006
    for side in ("Right", "Left"):
        p = w.joints[side + "Foot"]
        assert abs(p[2] - 0.089 - w.info["person"][0][2]) < 0.0002
    return [w.key, 121, len(w.tracks), round(delta, 7), 0]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without -O")
    rows = []
    contact = []
    focus = []
    motion = []
    for key in KEYS:
        a = json.loads((ROOT / f"vision-{key}.part.json").read_text())
        w = from_card(a)
        assert card(w) == a and w.key == key
        assert placement(w) == json.loads((ROOT / f"placements/{key}.json").read_text())
        for x, y, a0 in a["stand"]:
            contact.append(support(w, V([x, y, round(ground(x, y), 6)]), a0))
        for vw in a["views"]:
            o = V(vw["eye"])
            ray = vw["look"] - o
            target = np.linalg.norm(ray)
            n, r = w.probe(o, ray)
            assert r > 1 and (
                r > target or n.startswith(("Seat.", "Dorsal.", "Eyes.", "Shape.", "Bronze rim."))
            ), (key, n, r)
            focus.append([key, *o, *vw["look"], vw["lens"], n, round(r, 5), round(float(target), 5)])
        result = motion_test(w)
        if result:
            motion.append(result)
        size = w.file.stat().st_size
        assert size <= 30000000 and w.load_s < 60
        rows.append(
            [
                key,
                size,
                len(w.data),
                sum(len(it[2]) for it in w.data),
                round(w.load_s, 5),
                hashlib.sha256(w.file.read_bytes()).hexdigest(),
            ]
        )
        print(*rows[-1][:-1], contact[-1][-2:], flush=True)
    write_table("sets", "scene bytes nodes triangles seconds sha256", rows)
    write_table("contact", "scene x y z yaw measured_points gap_mm height_m", contact)
    write_table(
        "camera", "scene eye_x eye_y eye_z look_x look_y look_z lens first_hit distance_m aim_m", focus
    )
    write_table("motion", "scene samples channels max_second_difference foot_travel_m", motion)
