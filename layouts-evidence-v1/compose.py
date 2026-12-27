"""Choose lens, direction, depth and a reserved title area before drawing the contact sheet."""

import sys

sys.path.insert(0, "src")
from scenes import *
import csv

var = "ABCDE"
# Direction and pitch are independent for each group. Profile order is deliberately permuted.
sides = [
    [-18, 25, -52, 49, 4],
    [3, -51, 43, -29, 61],
    [-2, 22, -31, -12, 9],
    [21, -6, 67, -23, 0],
    [43, -9, -39, 28, 4],
    [-27, 15, -5, 36, -42],
    [21, 41, -13, -33, 71],
    [32, -16, 53, 9, -51],
    [0, -20, 19, -8, 12],
    [-24, 46, -13, 62, 4],
    [19, -24, 56, -65, 1],
    [12, -35, 57, 76, -13],
]
pitches = [
    [23, 49, 33, 68, 85],
    [9, 26, 45, 63, 77],
    [38, 54, 73, 27, 86],
    [24, 46, 62, 72, 87],
    [30, 51, 64, 81, 41],
    [32, 57, 84, 47, 69],
    [16, 37, 65, 82, 43],
    [24, 42, 61, 82, 35],
    [7, 15, 23, 37, 52],
    [27, 38, 57, 70, 84],
    [14, 33, 57, 71, 87],
    [41, 53, 76, 30, 85],
]
angles = [11, 138, 71, -43, 19]
colors = [[1, 0.74, 0.43], [0.84, 0.908, 1], [1, 0.87, 0.62], [1, 0.61, 0.29], [0.91, 0.93, 1]]
names = ["横の戸口", "奥の窓の縦桟", "高窓の横桟", "灯を囲う二枚の板", "斜めに開いた鎧戸"]
foreground = [
    "spoon cup strip flask lamp",
    "clod chalk clod chip clod",
    "strip weight chip strip strip",
    "weight chip chalk chip weight",
    "chip strip lamp cup chalk",
    "strip chip weight strip chalk",
    "clod chalk chip strip chip",
    "chisel chalk clod chip chisel",
    "strip strip strip strip strip",
    "waxbit chip waxbit waxbit waxbit",
    "chip chalk chip weight chalk",
    "strip weight cup strip strip",
]
background = [
    "cup flask lamp spoon cup",
    "clod clod chalk clod chalk",
    "lamp flask cup lamp strip",
    "lamp weight strip weight lamp",
    "lamp cup flask lamp chip",
    "cup lamp flask lamp cup",
    "flask bag clod flask bag",
    "clod chisel chalk chisel clod",
    "rail rail rail rail rail",
    "chip strip chip chip chip",
    "cup bag lamp flask weight",
    "flask lamp cup lamp flask",
]


def choose_prop(objs, h, c, x, y, key, max_frac, k, n, plane, box):
    # Search a contact on the supporting plane. Retain a separate silhouette near the edge.
    ang = (-34 if k % 2 else 23) - c["azimuth_deg"]
    s = scale_info(key)[1]
    A, B = box
    cand = []
    for q in [
        x,
        x + (0.065 if x > 0.5 else -0.065),
        x + (-0.115 if x > 0.5 else 0.115),
        x + (-0.27 if x > 0.5 else 0.27),
        0.575 if x > 0.5 else 0.425,
        0.17,
        0.82,
        0.95,
        0.05,
    ]:
        for v in [
            y,
            y + 0.06 * np.sign(y - 0.5),
            y - 0.07 * np.sign(y - 0.5),
            y + 0.115 * np.sign(y - 0.5),
            y - 0.14 * np.sign(y - 0.5),
            y - 0.24 * np.sign(y - 0.5),
            y - 0.32 * np.sign(y - 0.5),
            y - 0.4 * np.sign(y - 0.5),
            y - 0.48 * np.sign(y - 0.5),
        ]:
            xy = floor_at(c, q, v, h)
            if np.dot(xy - c["eye"], c["direction"]) <= 0:
                continue
            zdist = np.linalg.norm(xy - c["eye"]) * 36 / c["lens_mm"]
            scale = min(1, 1.03 * max_frac * zdist / max(s))
            if key in ["cup", "bag", "flask", "lamp", "spoon", "strip", "weight", "chisel"] and scale < 0.69:
                continue
            o = prop(
                key,
                *xy[:2],
                h,
                ang,
                scale,
                "端の遮り" if plane == "手前" else "奥の目印",
                plane,
                tint=[0.81, 0.73, 0.64] if plane == "手前" else [0.8, 0.73, 0.66],
            )
            corners = base_plane(o)
            if np.max(np.abs(corners - objs[0]["base_m"][:2]) - V(objs[0]["size_m"])[:2] * 0.49) > 0:
                continue
            if min(space(o, b) for b in objs[1:]) < 0.00048:
                continue
            vec = V([*xy[:2], h]) + Z * scale * s[2] * 0.5
            center = project(c, vec)
            if not 0.01 < center[0] < 0.99 or not -0.04 < center[1] < 1.04:
                continue
            err = abs(center[0] - x) + abs(center[1] - y)
            cand.append((err, o))
        if cand and min(t[0] for t in cand) < 0.14:
            break
    return min(cand, key=lambda p: p[0])[1] if cand else None


def build(n, k):
    objs = main_items(n, k)
    h = levels[n - 1]
    focus = np.concatenate([points(o, 1) for o in objs if o["role"] == "主役"])
    profile = (n * 2 + k) % 5
    off = 0.132 * (-1 if (n + k) % 2 else 1)
    lens = [24, 35, 50, 85, 50][(n + k) % 5]
    if n == 9:
        lens = [50, 85, 35, 24, 50][k]
    if n == 3:
        lens = [50, 24, 35, 85, 50][k]
    pitch = pitches[n - 1][k]
    az = sides[n - 1][k]
    zoom = [0.98, 0.855, 1, 0.846, 0.97][(n + k) % 5]
    if n == 1 and k == 3:
        zoom = 1.03
    if n == 2 and k == 1:
        zoom = 1.01
    if n == 12 and k == 0:
        zoom = 0.995
    c, span = aim(focus, lens, pitch, az, off, zoom)
    # The side opposite the negative space is the side for the edge props.
    hsign = np.sign(off)
    if n == 9:
        for o in objs:
            if o["role"] in ["背板", "側板"]:
                o.update(plane="奥")
        objs.append(
            prop(
                "strip",
                0.112 * hsign,
                -0.146,
                h,
                0,
                0.855,
                role="端の遮り",
                depth="手前",
                tint=[0.39, 0.28, 0.19],
            )
        )
    else:
        for side, key, plane in [
            (1, foreground[n - 1].split()[k], "手前"),
            (-1, background[n - 1].split()[k], "奥"),
        ]:
            x = 0.5 + hsign * (0.368 if (k + side) % 3 else -0.16)
            y = 0.941 if side > 0 else 0.092
            o = None
            for name in [key, "chip" if side == 1 else "chalk", "waxbit"]:
                o = choose_prop(
                    objs,
                    h,
                    c,
                    x,
                    y,
                    name,
                    0.29 if side > 0 else 0.32,
                    k,
                    n,
                    plane,
                    (focus.min(0), focus.max(0)),
                )
                if o is not None:
                    break
            if o is None:
                raise ValueError((n, k, plane))
            objs.append(o)
    a = np.radians(angles[profile] + az + (n % 3) * 5)
    if n == 12:
        a = pi / 2
    axis = V([cos(a), sin(a), 0])
    # Source positions set independently of the screen orientation.
    azlight = np.deg2rad([87, 177, 26, -104, -41][profile] - az + 3 * n)
    e = np.deg2rad([31, 48, 69, 24, 55][profile])
    d = V([sin(azlight) * cos(e), cos(azlight) * cos(e), sin(e)])
    ref = (focus.min(0) + focus.max(0)) * 0.5
    if n == 1:
        ref = V([0.062, -0.009, h + 0.034])
    if n == 2:
        ref = V([0, 0, h + 0.376])
    if n == 6:
        ref = V([0.037, -0.055, h + 0.006])
    if n == 9:
        ref = V([0, -0.074, h + 0.026])
    if n == 12:
        ref = V([0, -0.004, h + 0.0032])
    if n == 10:
        ref = V([-0.008, 0, h + 0.009])
    if n == 3:
        ref = V([0, 0, h + 0.003])
    exp = [0.88, 0.91, 0.68, 0.93, 0.75][profile]
    energy = [2.48, 1.92, 1.55, 2.94, 1.95][profile]
    sky = V([0.174, 0.195, 0.24]) * (0.91 if profile in (0, 1, 3) else 1.12)
    source_range = [2, 3, 3.6, 0.63, 1.95][profile]
    if n == 4:
        energy = 1.35
    if n == 2 and k in (0, 2):
        d = unit(V([-0.58, -0.39, 0.7]))
    if n == 9:
        d = unit(V([0.23 * cos(k * 2), -0.8, 0.72]))
        sky *= 1.9
    if n == 11:
        sky *= 1.4
    if (n, k) == (1, 3):
        ref = V([0.080, -0.024, h + 0.023])
        axis = unit(V([0.7, -0.72, 0]))
        sky *= 1.1
    if (n, k) == (2, 1):
        ref[2] = h + 0.30
        sky *= 1.43
    if (n, k) == (3, 4):
        axis = unit(V([0.2, 0.98, 0]))
        ref[1] = -0.028
        sky *= 1.17
    if (n, k) == (4, 4):
        axis = unit(V([0.29, 1, 0]))
        ref[1] = -0.009
        sky *= 1.17
    if (n, k) == (5, 1):
        ref[1] -= 0.043
    if (n, k) == (6, 3):
        sky *= 0.9
    if (n, k) == (7, 4):
        sky *= 1.34
    if (n, k) == (8, 1):
        ref[0] -= 0.02
    if (n, k) == (9, 3):
        ref[1] += 0.034
        sky *= 1.17
    if (n, k) == (10, 4):
        ref[0] += 0.003
        sky *= 1.06
    if (n, k) == (11, 2):
        d = unit(V([-0.42, -0.35, 0.63]))
        sky *= 1.25
    if (n, k) == (12, 0):
        sky *= 1.22
        energy = 1.55
    if n == 4:
        base = V([1, 0.972, 0.936]) if k % 2 == 0 else V([0.92, 0.967, 1])
    else:
        base = V(colors[profile])
    l = dict(
        type=names[profile],
        to_light=d,
        reference_height_m=ref[2] + source_range * d[2],
        rgb=base * energy,
        fill=sky,
        key_fill_ratio=energy / max(sky),
        exposure=exp,
    )
    edges = [[-0.076, 0.32], [-0.192, 0.053], [-0.067, 0.235], [-0.22, 0.079], [-0.078, 0.181]][profile]
    width = span
    cut = [4, 1, 2, 3, 5][profile]
    if n == 2:
        edges = [-0.265, 0.19]
    if n == 9:
        edges = [-0.17, 0.128]
    if n == 10:
        edges = [-0.134, 0.28]
    if n == 11:
        edges = [-0.172, 0.27]
    if (n, k) == (1, 3):
        edges = [-0.09, 0.232]
        cut = 0
    if (n, k) == (3, 4):
        edges = [-0.19, 0.09]
        cut = 0
    if (n, k) == (4, 4):
        edges = [-0.09, 0.211]
        cut = 0
    if (n, k) == (5, 1):
        edges = [-0.122, 0.187]
    if (n, k) == (6, 3):
        edges = [-0.139, 0.23]
    if (n, k) == (8, 1):
        edges = [-0.16, 0.15]
    if (n, k) == (10, 4):
        edges = [-0.221, 0.25]
    if (n, k) == (11, 2):
        edges = [-0.187, 0.248]
        cut = 0
    if n == 12:
        width = 0.536
        edges = [-0.018, 0.018]
        cut = 0
        l["type"] = "細く開いた戸板"
    caster = dict(
        what=l["type"],
        anchor_m=ref,
        axis=axis,
        width_m=width,
        edges=edges,
        cut=cut,
        penumbra=0.018 if n != 12 else 0.005,
        plane_height_m=ref[2] + source_range * d[2] * 0.48,
    )
    return dict(
        variant=var[k],
        camera=c,
        light=l,
        objects=objs,
        caster=caster,
        caption_xywh=[0 if off > 0 else 0.75, 0, 0.25, 1],
        five_seconds="固定。" + moves[n - 1],
    )


if __name__ == "__main__":
    groups = []
    decisions = "DBEEBDEBDECA"
    reasons = [
        "本の下端から光をたどると皿の欠けた弧に着く。",
        "口と肩を明るい帯でつなぎ、土に残る下半分を暗く保てる。",
        "上から見た左右の赤い字が同じ大きさで、輪の切れ目を比べられる。",
        "数えやすい列の端に離れた一枚が残り、影の中でも縁を追える。",
        "道の折れ目と斜めの明暗の境で小石が止まる。",
        "開いた紙の折り線を下ると、封の割れ目が見える。",
        "低い光がつま先の薄さと鼻緒の長い影を拾う。",
        "手前の縁と字の影が斜めに交わり、中央の傷が目に入る。",
        "筒の奥行きと手前の丸い端が同時に見え、空きが一本分と分かる。",
        "花の凹凸を左右に並べ、石と土の反射の差で見分けられる。",
        "切れた両端を離し、尖った影と手前の飾りが両方見える。",
        "表の下端から奥まで読める傾きで、光が一行に重なる。",
    ]
    for i in range(1, 13):
        groups.append(
            dict(
                number=i,
                name=titles[i - 1],
                intent=purpose[i - 1],
                selected=decisions[i - 1],
                reason=reasons[i - 1],
                options=[build(i, j) for j in range(5)],
            )
        )
    save("layouts.json", dict(unit_m=1, up="+Z", floor=0, aspect=[16, 9], scenes=groups))
