from library import *

# Desired pair, eye in source axes (m after Y-up to Z-up), angle of view, aim height
LAYOUT = [
    ("列柱と土壁", (-0.94, -3.22), (0.78, -3.06), (-3.3, -7.4, 1.42), 60, 1.69),
    ("青銅の水盤", (1.3, -7.04), (-0.37, -6.8), (-2.51, -12.1, 1.66), 62, 1.92),
    ("彩色れんがの門", (-0.84, -8.46), (0.87, -8.81), (2.89, -13.44, 1.48), 66, 1.94),
    ("石段の下", (1.22, -31.48), (3.27, -31.12), (5.8, -37, 1.61), 65, 2.34),
    ("岩の入口", (1.35, 0.53), (2.87, -0.18), (6.9, -2.77, 1.39), 61, 1.16),
    ("柱廊", (127.6, -80), (129.58, -79.4), (132.09, -85, 1.71), 61, 1.82),
    ("土器を並べた店", (0.68, 0.46), (-0.44, -1.57), (-0.3, -3.24, 1.29), 88, 1.16),
    ("石敷きの街道", (7.81, -0.6), (6.25, -1.35), (10.47, -6.91, 1.55), 59, 1.96),
    ("貸間", (0.34, 0.48), (-0.62, -0.66), (0.61, -2.94, 1.39), 82, 1.06),
    ("湖畔の道", (-0.64, 4.21), (-1.3, 2.75), (-5.64, 0.31, 1.85), 58, 1.17),
    ("邸宅の広間", (-0.49, -4.41), (1.25, -3.84), (-1.28, -8.63, 1.31), 61, 1.25),
    ("寝台のある宿", (-0.7, -1.05), (0.74, -1.05), (-1.17, 1.69, 1.45), 78, 1.01),
    ("大広間", (-1.09, -8), (1.01, -7.51), (0.43, -14.15, 1.41), 64, 1.96),
    ("丸いアーチ", (-0.5, 4.02), (0.72, 4.61), (1.18, 0.6, 1.51), 75, 1.49),
    ("木組みの路地", (0.63, 1.3), (-0.72, 2.12), (-0.66, -2.87, 1.53), 65, 1.54),
    ("講義室", (-0.81, -3.05), (0.83, -3.17), (1.71, -6.49, 1.6), 66, 1.24),
    ("川港の荷", (-0.99, 0.46), (0.94, 0.49), (-2.33, -5.12, 1.57), 59, 1.65),
    ("病院の廊下", (0.49, 0.58), (-0.71, -1.06), (-0.66, -5.38, 1.43), 50, 1.01),
    ("閲覧室", (-0.815, -0.814), (0.63, -0.81), (-3.945, -3.347, 1.48), 64, 1.12),
    ("台所", (2.82, 1.16), (3.54, -0.54), (2.07, -2.46, 1.37), 85, 1.01),
]
INDOOR = {7, 9, 11, 12, 13, 14, 16, 18, 19, 20}


def era(i):
    return next(
        k
        for n, k in [
            (4, "旧約"),
            (10, "1世紀"),
            (13, "4世紀"),
            (15, "中世"),
            (17, "宗教改革"),
            (20, "現代"),
        ]
        if i <= n
    )


def names(i):
    t = seq(i)
    people = [ref(r) for r in t if r["kind"] == "person"] or ["speech0", "speech1"]
    return ref(t[0]), people, next(ref(r) for r in t if r["kind"] == "act")


def light(i, eye, at, r):
    ind = i in INDOOR
    d = unit(V([-0.65, -0.72, 0.84]))
    if i == 10:
        d = np.load(ROOT / "sources/galilee-sky.npz")["direction"]
    light = dict(
        sun=d,
        rgb=[2.12, 1.78, 1.29],
        fill=[0.51, 0.59, 0.76],
        exposure=1.04 if ind else 0.79,
        indoor=ind,
        lamp=V(at) + [1.25, -1.36, 1.17],
        color=[1, 0.76, 0.51],
        power=3.8 if ind else 0,
    )
    return light


def soles(people, angle=0):
    p = np.concatenate([a[:, :3] for *_, a, b in people])
    return p[p[:, 2] <= p[:, 2].min() + 0.003] @ yaw(angle)


def cut(pieces, o):
    return [
        (k, m, t, np.column_stack([v[:, :3] - V(o, "f"), v[:, 3:]]).astype("f"), f)
        for k, m, t, v, f in pieces
    ]


def choose(ray, h, b, q, foot):
    xy = V(q)
    delta = np.arange(-6, 7) * 0.127
    offsets = np.array([(x, y) for x in delta for y in delta])
    probe = xy + offsets
    ang = np.arange(16) * np.pi / 8
    ring = np.vstack(
        (
            [0.0, 0.0],
            np.column_stack([np.sin(ang), np.cos(ang)]) * 0.32,
            np.column_stack([np.sin(ang), np.cos(ang)]) * 0.16,
        )
    )
    xy = probe[:, None] + ring
    z, I = ray.ground(xy, h + 1.93)
    z = z.reshape(len(probe), -1)
    sp = (np.abs(z - h) > 0.42).sum(1)
    floor, ix = ray.ground(probe[:, None] + foot[None, :, :2], h + 0.38)
    floor = floor.reshape(len(probe), -1)
    spread = np.ptp(floor, axis=1)
    dist = np.linalg.norm(probe - b, axis=1)
    cost = (
        np.linalg.norm(offsets, axis=1)
        + spread * 18
        + sp * 10
        + np.maximum(1.23 - dist, 0) * 16
        + np.maximum(spread - 0.012, 0) * 80
    )
    i = cost.argmin()
    return probe[i], np.median(floor[i]), round(spread[i] * 1000, 2), sp[i]


def angle(v):
    return np.degrees(np.arctan2(v[0], -v[1]))


def setup(i, r):
    k, people, act = names(i)
    ja, a, b, cam, fov, H = LAYOUT[i - 1]
    c, _, _ = load_asset(k)
    center = V([(a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, 0.0])
    origin = center.round(4)
    s = Rays(c)
    cast = []
    for j, who in enumerate(people):
        x, y = (a, b) if j == 0 else (b, a)
        mesh, *_ = load_asset(who)
        h = 0.21 if i == 10 else 0
        base = 180 if who.startswith("speech") else 0
        deg = angle(unit(V(y) - x) + unit(V(cam[:2]) - x) * 0.26)
        q, z, swing, sp = choose(s, h, y, x, soles(mesh, deg + base))
        cast.append(
            dict(
                key=who,
                position_m=(np.r_[q, z] - origin).round(6),
                yaw_deg=round(deg, 4),
                scale=1,
                axis_offset=base,
                spread_mm=swing,
                blocked=int(sp),
            )
        )
    aim = V(np.mean([o["position_m"] for o in cast], axis=0))
    aim[2] = H
    eye = V(cam) - origin
    return dict(
        id=i,
        ja=ja,
        era=era(i),
        unit_m=1,
        up="+Z",
        front="-Y",
        place=k,
        origin=origin,
        actors=cast,
        act=act,
        fps=24,
        seconds=5,
        view=dict(eye=eye, look=aim, lens=18 / np.tan(np.radians(fov / 2))),
        light=light(i, eye, aim, r),
    )


if __name__ == "__main__":
    (ROOT / "work/draft").mkdir(exist_ok=True, parents=True)
    for i in range(1, 21):
        d = setup(i, 1)
        print(
            i, *[(o["position_m"].round(3), o["spread_mm"], o["blocked"]) for o in d["actors"]], flush=True
        )
        save(ROOT / f"work/draft/{i:02}.json", d)
