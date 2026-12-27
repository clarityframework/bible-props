from render import *
import ast, importlib

gloss = {
    "visit": (
        "室内の光と白衣の使い",
        "出現 退場 逆光 messenger room backlight wing",
        "Epiphany",
    ),
    "court": (
        "光に囲まれた座と火の流れ",
        "王座 七灯 ガラスの海 throne seven lamps river fire glass gold",
        "Light shafts",
    ),
    "deep": ("荒い海と四獣", "獅子 熊 豹 角 storm beasts horns waves", "Wild2"),
    "doors": ("天の戸と降る星", "開く 扉 雲 門 door clouds stars gate", "Heights"),
    "six": ("六翼", "セラフィム 翼 羽 seraphim six wings", "Seraph"),
    "four": (
        "四面と輪",
        "生き物 鷲 牛 獅子 人 輪 creature four faces wheels",
        "Creature",
    ),
}


def extent(obj, t):
    bounds = []
    for name, v, _, _ in obj.data:
        p = v[:, :3]
        tr = track(name, t)
        if tr is not None:
            shift, a, s = tr
            p = p * s @ yaw(a) + shift
        bounds.extend((p.min(0), p.max(0)))
    return np.ptp(bounds, axis=0).round(5).tolist()


def card(k):
    t = at_rest(k)
    e, l, f, g = camera(k, t)
    if k == "visit":
        e, l, f = [0.42, -5.7, 3.347], [0, 1.603, 4.211], 21.0
    if k == "deep":
        l = [4.776, 2.46, 3.561]
    hour = "night" if k in ["visit", "deep"] else "day"
    m = json.loads((ROOT / "data" / (k + ".json")).read_text())
    title, words, target = gloss[k]
    return dict(
        name=k,
        kind="place",
        ja=title,
        words=words.split(),
        module="render.py",
        call=f"make('{k}')",
        world="bible",
        hours=[hour],
        size_m=extent(make(k), t),
        ground=f"ground('{k}',x,y) -> z",
        stand=m["marks"],
        views=[
            dict(
                eye=e,
                look=l,
                lens=round(18 / np.tan(np.deg2rad(f / 2)), 6),
                hour=hour,
                says=title,
            )
        ],
        light=dict(lamps=lamps(k, t)[0][:, :3].tolist()),
        never=["特定の人の肖像", "実在の建物の復元"],
        **{
            "from": "Procedural geometry based on delivery-visions-v1. Same project reuse, no additional third-party licence. 文と形.md"
        },
    )


def check_one(path):
    c = json.loads(path.read_text())
    key = c["name"]
    assert key == path.name.split(".")[0] and c["module"] == "render.py"
    r = importlib.import_module(pathlib_name(c["module"]))
    call = ast.parse(c["call"], mode="eval").body
    assert call.func.id == "make" and not call.keywords
    obj = getattr(r, call.func.id)(*[ast.literal_eval(a) for a in call.args])
    assert obj.key == key and extent(obj, at_rest(key)) == c["size_m"]
    assert c["ground"] == f"ground('{key}',x,y) -> z"
    assert c["light"]["lamps"] == lamps(key, at_rest(key))[0][:, :3].tolist()
    assert len(c["views"]) == 1 and len(c["stand"]) == 1 and not c.get("seat")
    for view in c["views"]:
        e = V(view["eye"])
        d = unit(V(view["look"]) - e)
        right = unit(np.cross(d, Z))
        up = np.cross(right, d)
        span = 18.0 / view["lens"]
        name, dist = obj.probe(e, d)
        assert name == gloss[key][2] and dist > 0.5, (key, name, dist)
        for a in np.linspace(-0.73, 0.73, 7):
            for b in np.linspace(-0.4, 0.4, 5):
                hit, depth = obj.probe(e, d + span * (a * right + b * up))
                assert depth > 0.35 and hit not in ["Room", "Back wall", "Recess"], (
                    key,
                    hit,
                    a,
                    b,
                )
    human = np.concatenate(
        [p[:, :3] for n, p, _, _ in obj.data if n == "Witness_170"]
    ).astype(float)
    height = np.ptp(human[:, 2])
    assert abs(height - 1.7) < 1e-5
    env = World(key, omit_witness=True)
    env.set(at_rest(key))
    errors = []
    for x, y, heading in c["stand"]:
        z = getattr(r, "ground")(key, x, y)
        # Reposition the actual 1.7 m mesh to the card mark using the hood apex as the XY reference.
        h = human[human[:, 2] > human[:, 2].max() - 0.0001].mean(0)
        foot = V([h[0], h[1] + 0.001 * height, human[:, 2].min()])
        assert np.linalg.norm(foot - [x, y, z]) <= 0.01 and heading == 90
        figure = (human - foot) @ yaw(np.deg2rad(heading - 90)) + [x, y, z]
        for sign in (-1, 1):
            side = figure[(figure[:, 0] - x) * sign > 0.02]
            pt = side[side[:, 2].argmin()]
            for a in [-0.029, 0, 0.029]:
                for b in [-0.073, 0, 0.073]:
                    start = pt + [a, b, 0.193]
                    hit, depth = env.probe(start, -Z)
                    gap = abs(depth - 0.193)
                    assert gap <= 0.01, (key, hit, pt, gap)
                    errors.append(gap)
        # Also check the shipped placement, prior to re-seating on the ground.
        errors.append(abs(human[:, 2].min() - z))
    return [
        key,
        len(errors),
        round(height, 6),
        round(max(errors) * 1000, 5),
        name,
        round(dist, 6),
    ]


def pathlib_name(name):
    return Path(name).stem


if __name__ == "__main__":
    if "--make" in sys.argv:
        for k in KEYS:
            (ROOT / (k + ".part.json")).write_text(
                json.dumps(card(k), ensure_ascii=False, indent=2) + "\n"
            )
    checks = [check_one(ROOT / (k + ".part.json")) for k in KEYS]
    for row in checks:
        print(*row)
    write("placements", "scene checks height_m max_gap_mm focus depth_m", checks)
