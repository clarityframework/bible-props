"""Check model dimensions and the declared support and sight lines on the exported scene."""

import argparse
import json
import time

import numpy as np
from scipy.spatial import cKDTree

from mesh import Form, support, yaw
from parts import ROOT, load_glb, unit
from play import stage
from preview import draw

# Support points are open floor positions. Occupied stools are not seats for new characters.
specs = {
    "road": (
        "道と里程標",
        "stone road milestone 路上 旅人",
        "day",
        [0, 2.97, 0],
        0.0,
        "via/pavement",
    ),
    "quay": (
        "荷を積む夕方の港",
        "harbour cargo 港 荷積み",
        "dusk",
        [11.46, 3.01, 0],
        1.409,
        "dock/paving",
    ),
    "storm": (
        "荒天の商船",
        "storm sea 帆船 嵐",
        "day",
        [6.912, 2.809, 0],
        1.84,
        "ship/deck",
    ),
    "shore": (
        "雨の岸辺の火",
        "rain shore fire たき火 岸",
        "dusk",
        [0.03, -1.25, 0],
        0.23,
        "gravel/gravel",
    ),
    "forum": (
        "広場の話し手と聞き手",
        "forum orator 広場 聴衆",
        "day",
        [-3, -6, 91],
        0.002,
        "square/Flagstones",
    ),
    "room": (
        "窓辺の口述筆記",
        "scribe writing 窓 机 口述",
        "day",
        [0.26, -1.309, 123],
        0.0,
        "lodging/Paved floor",
    ),
}


def ground(x, y, name="road"):
    sc = stage(name)
    *_, level, node = specs[name]
    return support(sc.parts[name].split(node), x, y, level - 0.042, level + 0.042)


def card(name, sc):
    ja, words, hour, point, _, _ = specs[name]
    lo, hi = np.stack([p.bounds for p in sc.parts.values()]).transpose(1, 0, 2)
    return {
        "name": name,
        "kind": "place",
        "ja": ja,
        "words": words.split(),
        "module": "play.py",
        "call": f"stage('{name}')",
        "world": "bible",
        "hours": [hour],
        "size_m": (hi.max(0) - lo.min(0)).tolist(),
        "stand": [point],
        "ground": f"cards.ground(x,y,'{name}')",
        "views": [
            {
                "eye": sc.eye.tolist(),
                "look": sc.look.tolist(),
                "lens": sc.row["lens"],
                "hour": hour,
                "says": ja,
            }
        ],
        "light": {"sun": sc.row["sun"], "lamps": sc.lamps},
        "never": ["遺構の実測復元、顔や筆跡の接写、別時代の証拠"],
        "from": "Local generated geometry, same project releases and procedural additions. See SOURCES.md and LICENSE.",
    }


def check_sight(sc, name):
    p = sc.parts[name]
    d = sc.look - sc.eye
    L = np.linalg.norm(d)
    d = unit(d)
    v = p.pos[p.f[:, :3]]
    a, b, c = v.transpose(1, 0, 2)
    e = b - a
    f = c - a
    g = np.cross(d, f)
    w = (e * g).sum(1)
    w[abs(w) < 1.0e-10] = np.nan
    r = sc.eye - a
    h = np.cross(r, e)
    u = (r * g).sum(1) / w
    v = (h * d).sum(1) / w
    z = (f * h).sum(1) / w
    ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (z > 0)
    if not ok.any():
        return "sky"
    j = np.nanargmin(np.where(ok, z, np.nan))
    key = p.names(j)
    if z[j] < 0.79 * L and any(
        q in key.lower()
        for q in [
            "wall",
            "door",
            "ceiling",
            "floor",
            "jamb",
            "temple",
            "gallery",
            "window",
            "shutter",
            "shed",
            "pediment",
            "curia",
            "pier",
            "mast",
            "post",
        ]
    ):
        raise ValueError((key, z[j], L))
    if z[j] < 0.4:
        raise ValueError("blocked camera")
    return key + " " + str(round(float(z[j] / L), 2))


def dry_fit(sc, name):
    *_, point, level, node = specs[name]
    x, y, h = point
    # 1.70m proxy on both soles at the declared yaw.
    model = Form()
    model.oval([0, 0, 1.59], [0.09, 0.10, 0.11003], [0.1, 0.1, 0.1])
    model.oval([0, 0, 1.145], [0.22, 0.15, 0.414], [0.1, 0.1, 0.1])
    for i in (-1, 1):
        model.rod([i * 0.096, 0, 0.068], [i * 0.096, 0, 0.986], 0.068, [0.1, 0.1, 0.1])
        model.plank([i * 0.096, 0.033, 0.034], [0.091, 0.241, 0.068], [0.1, 0.1, 0.1])
    proxy = model.part("reference").place((x, y, level, h))
    assert abs(np.ptp(proxy.pos[:, 2]) - 1.7) < 0.001
    dist = []
    p = sc.parts[name]
    deck = p.split(node)
    for i in (-1, 1):
        q = np.array([x, y, level]) + yaw(h) @ [i * 0.096, 0.033, 0]
        top = support(deck, *q[:2], level - 0.042, level + 0.042)
        dist.append(abs(q[2] - top))
        # Check for another object immediately above the foot.
        try:
            ceiling = support(p, *q[:2], level + 0.014, level + 1.70)
        except ValueError:
            pass
        else:
            raise ValueError((name, "occupied", q, ceiling))
    for who, side, ref, z in sc.feet:
        x0, y0, z0 = ref
        landing = deck
        if name == "quay" and who == "p01":
            landing = p.split("ship/deck")

        top = support(landing, x0, y0, z - 0.071, z + 0.061)
        if name == "quay" and who == "p00":
            assert abs(z - 1.409) < 0.001
        shoe = p.region(who + "_sandal/sandal")
        near = shoe[np.linalg.norm(shoe[:, :2] - [x0, y0], axis=1) < 0.087]
        dist.append(abs(near[:, 2].min() - top))
        assert abs(top - z0) < 0.01
    assert max(dist) < 0.01, dist
    return float(max(dist) * 1000)


def measure_contacts(name, p):
    def near(who, a, b):
        tree = cKDTree(p.region(who + "_skin/skin"))
        return float(tree.query(np.linspace(a, b, 101))[0].min()) * 1000

    if name == "room":
        q = p.region("reed/reed")
        i = np.argmin(q[:, 2])
        t = q[i]
        bottom = p.region("p00_tunic/tunic")[:, 2].min()
        seat = p.region("stool/elm")[:, 2].max()
        assert abs(bottom - seat) < 0.001
        d = near("p00", [-1.135, 0.164, 0.796], [-1.109, 0.025, 0.922])
        assert d < 6 and abs(t[2] - 0.796) < 0.004
        print(
            "reed mm to nearest finger vertex",
            round(d, 3),
            "seat mm",
            abs(float(bottom - seat)) * 1000,
        )
    if name == "quay":
        pts = np.vstack(
            [
                np.linspace(a, b, 301)
                for a, b in [
                    ([2.415, 2.156, 2.306], [2.31, 1.51, 2.688]),
                    ([2.669, 2.034, 2.31], [2.87, 2.016, 1.413]),
                    ([2.415, 2.156, 2.306], [2.669, 2.034, 2.31]),
                ]
            ]
        )
        m = cKDTree(p.region("p00_skin/skin")).query(pts)[0] * 1000
        d = [m[pts[:, 0] < 2.56].min(), m[pts[:, 0] > 2.56].min()]
        assert max(d) < 11
        print("line mm to nearest finger vertex", np.round(d, 3))


def run(name, write=False):
    t = time.perf_counter()
    sc = stage(name)
    path = ROOT / (name + ".part.json")
    if write:
        path.write_text(json.dumps(card(name, sc), indent=2, ensure_ascii=False) + "\n")
    q = json.loads(path.read_text())
    assert q == card(name, sc)
    assert q["module"] == "play.py" and q["call"] == f"stage('{name}')"
    # Re-open from the card's validated name and render, independently of the construction script.
    t = time.perf_counter()
    sc = stage(q["name"])
    opened = time.perf_counter() - t
    image, _ = draw(sc, 1280, 1, 1)
    end = time.perf_counter() - t
    assert end < 60 and np.std(np.array(image)) > 12
    print(
        name,
        round(opened, 3),
        round(end, 3),
        len(sc.people),
        check_sight(sc, name),
        flush=True,
    )
    print("support mm", round(dry_fit(sc, name), 4), flush=True)
    measure_contacts(name, sc.parts[name])
    if sc.motion:
        p = load_glb(ROOT / "models" / (name + ".glb"), name)
        for k in sc.motion:
            assert np.max(np.abs(sc.parts[k].pos - p.split(k).pos)) < 0.0001
        for i in range(121):
            sc.at(i)
            for k in sc.motion:
                assert np.isfinite(sc.parts[k].pos).all()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("names", nargs="*")
    args = parser.parse_args()
    for n in args.names or specs:
        run(n, args.write)
