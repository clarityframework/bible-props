"""Offline part manifests. Read-only self-test by default."""

from pathlib import Path
import ast, json, sys, struct
import numpy as np
import rooms
from mesh import X, Y, Z, rz, V, unit
from catalog import VIEWS
from view import pack, trace
from audit import write

PARTS = {
    "upper": (
        "広間と外階段",
        "食卓 寝台 灯 洗い場 階段 夜道 upper stair wash couches",
        ["upper", "street", "basin", "place"],
        rooms.upper_ground,
    ),
    "waiting": (
        "柱のある控えの間",
        "柱 長椅子 幕 待合室 待つ column bench waiting hall",
        ["hall"],
        rooms.waiting_ground,
    ),
    "stone_room": (
        "下の石室",
        "石の間 石組 小窓 アーチ 地階 stone arch lower chamber",
        ["lower"],
        rooms.stone_ground,
    ),
    "shutter": (
        "閂のある小部屋",
        "扉 戸 閂 閉める 夜明け door bar small room",
        ["door", "bolt"],
        rooms.shutter_ground,
    ),
    "service": (
        "食卓の器",
        "種なしパン 杯 油皿 菜 水さし wine cup unleavened bread herbs jug lamp",
        ["cup", "loaf", "pour", "leaf", "lamp"],
        None,
    ),
}
CAPTIONS = dict(
    upper="低い食卓と寝台",
    street="踊り場から石畳まで",
    basin="たらいと布",
    place="長辺端の一席",
    hall="柱と両脇の腰掛け",
    lower="石の梁間と格子",
    door="閂と筵",
    bolt="木の横木",
    cup="取手と酒面",
    loaf="薄焼きパン",
    pour="水さしの胴",
    leaf="菜と深皿",
    lamp="灯芯と油皿",
)


def card(key, s):
    ja, words, names, fn = PARTS[key]
    pts = np.concatenate([p.p for p in s.parts])
    views = []
    for name in names:
        asset, eye, look, fov = VIEWS[name]
        views.append(
            dict(
                eye=list(eye),
                look=list(look),
                lens=18 / np.tan(np.deg2rad(fov / 2)),
                hour="night",
                says=CAPTIONS[name],
            )
        )
    d = dict(
        name=key,
        kind="place" if fn else "prop",
        ja=ja,
        words=words.split(),
        module="rooms.py",
        call=key + "(seed=16)",
        world="bible",
        hours=["dusk", "night"],
        size_m=np.ptp(pts, axis=0).tolist(),
        views=views,
        light=dict(lamps=[list(p) for p in s.lights]),
        never=["特定の遺跡の実測復元には使わない"],
    )
    d["from"] = (
        "Original procedural model, asset " + asset + ".glb. See SOURCES.md for rights."
    )
    if fn:
        d["ground"] = fn.__name__ + "(x,y) -> z"
        d["stand"] = [list(t) for t in s.stand]
        if s.seat:
            d["seat"] = [list(t) for t in s.seat]
    return d


def test_asset(asset, s):
    with (Path("assets") / (asset + ".glb")).open("rb") as fp:
        h = fp.read(20)
        data = json.loads(fp.read(struct.unpack_from("<I", h, 12)[0]))
    nodes = [v for v in data["nodes"] if "extensions" in v]
    assert len(nodes) == len(s.lights)
    for v, l in zip(nodes, s.lights):
        assert np.allclose(v["translation"], [l[0], l[2], -l[1]], atol=1e-6)
    assert not any(n["name"].startswith("scale-") for n in data["nodes"])


def test_card(path):
    d = json.loads(path.read_text(encoding="utf-8"))
    key = d["name"]
    assert key in PARTS and d["module"] == "rooms.py"
    q = ast.parse(d["call"], mode="eval").body
    assert (
        isinstance(q, ast.Call)
        and isinstance(q.func, ast.Name)
        and q.func.id == key
        and not q.args
    )
    s = getattr(rooms, key)(**{k.arg: ast.literal_eval(k.value) for k in q.keywords})
    assert d == card(key, s)
    fn = PARTS[key][3]
    main = PARTS[key][2][0]
    asset = VIEWS[main][0]
    test_asset(asset, s)
    geo = pack(s)
    tasks = []

    def add(key, i, start, end, goal=None):
        tasks.append((key, i, start, end, goal))

    for view in d["views"]:
        a, b = V(view["eye"]), V(view["look"])
        add("view", view["says"], a, b + unit(b - a) * 12)
    for mode in ("stand", "seat"):
        for i, item in enumerate(d.get(mode, [])):
            x, y = item[:2]
            R = rz(np.deg2rad(item[-1]))
            c = V([x, y, fn(x, y)])
            seated = mode == "seat"
            if seated:
                contact = V([x, y, item[2]])
                add("seat_top", i, contact + Z * 0.17, contact - Z * 0.07, 0.17)
            else:
                assert abs(c[2] - s.levels[i]) < 1e-6
            # A 1.70 m articulated clearance gauge. Hip height .88, leg links .44 each.
            hip = c + Z * 0.88
            if seated:
                hip = contact
                c = c + 0.44 * R[:, 1]
            for side in (-1, 1):
                heel = c + side * 0.089 * R[:, 0]
                knee = heel + Z * 0.44
                thigh = hip + side * 0.089 * R[:, 0]
                add(mode + "_foot", i, heel + Z * 0.072, heel - Z * 0.072, 0.072)
                add("shin", i, heel + Z * 0.058, knee)
                add("thigh", i, knee, thigh + Z * (0.065 if seated else 0.0))
            for lateral in (-0.18, 0, 0.18):
                spine = hip + lateral * R[:, 0]
                add("torso", i, spine + Z * 0.069, spine + Z * 0.82)
    if key == "upper":
        for j in range(17):
            p = V([0.86 + (j + 0.5) * rooms.STAIR, -6.5, 0])
            p[2] = fn(*p[:2])
            add("step", j, p + Z * 0.07, p - Z * 0.07, 0.07)
        add(
            "passage",
            1,
            V([0, -5.31, rooms.DECK + 1.3]),
            V([0, -6.66, rooms.DECK + 1.3]),
        )
    if key == "stone_room":
        add("passage", 2, V([-1.917, -2.64, 1.28]), V([-1.917, -4.57, 1.28]))
    rows = []
    for (test, idx, a, b, expected), (dist, tri) in zip(
        tasks, trace(geo, [(a, b) for _, _, a, b, _ in tasks])
    ):
        err = ""
        if test == "view":
            # A view must clear its near field. Reject a central ray blocked by a wall before its target.
            j = int(tri)
            tags = np.repeat([p.node for p in s.parts], [len(p.f) for p in s.parts])
            tag = tags[j] if j >= 0 else "sky"
            diff = np.linalg.norm(b - a) - 12
            assert dist > min(0.40, diff * 0.42) and not (
                tag.startswith("walls-") and dist < diff - 0.035
            ), (key, test, idx, dist, tag)
            if key == "service":
                assert j >= 0 and tag != "serving-board", (key, idx, tag)
        elif expected is None:
            assert tri < 0, (key, test, idx, dist)
        else:
            err = abs(float(dist) - expected)
            assert tri >= 0 and err <= 0.01, (key, test, idx, dist, err)
        rows.append([key, test, idx, dist, err])
    return rows


if __name__ == "__main__":
    rows = []
    for key in PARTS:
        path = Path(key + ".part.json")
        if "--write" in sys.argv:
            s = getattr(rooms, key)()
            path.write_text(
                json.dumps(card(key, s), ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        group = test_card(path)
        print(key, len(group), max([r[-1] for r in group if r[-1] != ""] or [0]))
        rows.extend(group)
    if "--write" in sys.argv:
        write("support.csv", "part test station ray_m error_m", rows)
