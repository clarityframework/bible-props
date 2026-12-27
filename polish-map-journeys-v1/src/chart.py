"""A north-up plate with a geographic register independent of the camera."""

from functools import lru_cache
import cv2
import numpy as np
from .letter import shapes, words, width
from .relief import paint, ease
from .itinerary import path, grid, routes, ports, place_text, meters, era, title

shapes.update(
    {
        "ベ": "05226498/6071/8192",
        "い": "1115273846/719394",
        "き": "1271/2483/305475/16283878",
        "世": "0494/202909/5056868088/2898",
        "紀": "2003320525/43061647/2629/1809/3849/51919555/5458799987",
        "元": "1181/0393/333608/6368799996",
        "前": "1022/8072/0292/1419/14444939/1646/1747/6467/939989",
        "上": "4048/4484/0999",
        "良": "4051/221219/12828515/1383/191948/457899/9667",
        "港": "0012/0314/1709/3292/4055/7075/2595/4627/7597/46767747/4748599988",
        "旅": "1022/0232/121509/14343829/6053/5292/753539/557899/9577",
        "陸": "0109/013113353617/4191/6063/3393/5345/738595/4696/6669/3999",
        "路": "0131330301/2328/0509/2535/0938/6053/51917546/5496/5759/57979959",
        "漂": "0011/0324/072509/4191/5254/7274/42949444/4454/5696/4797/777989/5949/8899",
        "船": "020719/12424939/2022/2334/0525/2637/605245/708295/5659/56969959",
        "面": "0191/5133/1319/13939919/3339/7379/3575/3777",
        "高": "4051/0292/23838424/2324/1619/16969989/3738/37787838",
    }
)
ink = (11, 34, 41)
warm = (255, 241, 204)
gold = (251, 190, 98)
mint = (134, 206, 202)
red = (164, 46, 25)
blue = (23, 70, 118)
aa = cv2.LINE_AA
offsets = {
    "sea": {
        "Caesarea": (-94, 7),
        "Sidon": (66, -7),
        "Myra": (14, -50),
        "Fair Havens": (7, 42),
        "Malta": (-40, 43),
        "Syracuse": (90, 7),
        "Rhegium": (93, -13),
        "Puteoli": (97, 3),
        "Rome": (78, -13),
    },
    "ascent": {
        "Capernaum": (117, 1),
        "Nazareth": (-84, -2),
        "Samaria": (-79, 0),
        "Bethel": (73, 1),
        "Jerusalem": (-120, -2),
    },
    "exile": {"Babylon": (94, 7), "Aleppo": (-88, -5), "Jerusalem": (-109, 0), "Damascus": (-90, -4)},
}


def latin(a, text, x, y, sz=0.52, c=gold, thick=1):
    cv2.putText(a, text, (int(x), int(y)), cv2.FONT_HERSHEY_DUPLEX, sz, c, thick, aa)


def line(a, p, c, t=1):
    cv2.polylines(a, [np.rint(p).astype("i")], False, c, t, aa)


def disk(a, p, r, c, f=-1):
    cv2.circle(a, tuple(np.rint(p).astype(int)), r, c, f, aa)


def square(a, b, d, c):
    cv2.rectangle(a, b, d, c, -1)


def ticks(a, t, b, color):
    line(a, [t, b], color)
    for pos in (t, b):
        line(a, [np.array(pos) - [0, 4], np.array(pos) + [0, 4]], color)


def compass(a, key):
    p = np.array([863, 55] if key == "sea" else [44, 56])
    disk(a, p, 24, ink)
    disk(a, p, 21, gold, 1)
    for j in range(4):
        u = np.array([0, -1])
        v = np.array([1, 0])
        for _ in range(j):
            u, v = v, -u
        cv2.fillConvexPoly(
            a,
            np.int32([p + u * (21 if not j else 15), p + 4 * v, p - 4 * v]),
            gold if not j else warm,
            aa,
        )
    disk(a, p, 3, red)


def label(a, text, x, y, sz=22, fade=1, stats=None):
    w = width(text, sz)
    l = x - w // 2 - 8
    r = x + (w + 1) // 2 + 8
    box = (l, y - sz // 2 - 5, r, y + sz // 2 + 5)
    if stats is not None:
        stats.append((text, box))
    assert 0 <= l < r <= 918 and box[1] >= 0 and box[3] <= 440, (text, box)
    u = a[box[1] : box[3], l:r]
    u[:] = u * (1 - 0.9 * fade) + np.array(ink) * (0.9 * fade)
    words(a, text, x, y, sz, warm, 1, fade=fade)


@lru_cache(None)
def background(key, rev):
    g = grid(key)
    base, water = paint(g)
    im = np.empty((440, 1280, 3), "u1")
    im[:, :918] = base
    im[:, 918:] = ink
    compass(im, key)
    line(im, [(917, 0), (917, 439)], gold, 2)
    return im


def sample(points, d, target):
    return np.column_stack([np.interp(target, d, c) for c in points.T])


def draw_line(im, p, d, end, col, rev, delta=0, land=None):
    # Measured arc position in km, offset the two directions normal to the trail.
    t = np.linspace(0, d[-1], 1100)
    curve = sample(p, d, t)
    if delta:
        tangent = np.gradient(curve, axis=0)
        tangent /= np.maximum(1e-8, np.linalg.norm(tangent, axis=1)[:, None])
        curve += np.c_[-tangent[:, 1], tangent[:, 0]] * delta
    dist = np.r_[0, np.linalg.norm(np.diff(curve, axis=0), axis=1).cumsum()]
    limit = np.interp(end, t, dist)
    rr = np.arange(0, dist[-1], 11)
    for x, q in zip(rr, sample(curve, dist, rr)):
        color = col
        if rev >= 3 and land is not None and x > np.interp(land, t, dist):
            color = blue
        disk(im, q, 4, warm)
        disk(im, q, 3, color if x <= limit else (130, 110, 77))
    for u in (0.16, 0.5, 0.77) if rev >= 3 and delta < 0 else (0.22, 0.58, 0.84):
        if u * t[-1] > end:
            continue
        j = int(u * (len(t) - 1))
        dv = curve[j + 2] - curve[j - 2]
        dv = dv / np.linalg.norm(dv)
        if delta < 0:
            dv = -dv
        norm = np.array([-dv[1], dv[0]])
        pts = np.array([curve[j] + dv * 8, curve[j] - dv * 6 + norm * 5, curve[j] - dv * 6 - norm * 5])
        line(im, np.vstack([pts, pts[0]]), warm, 3)
        cv2.fillConvexPoly(im, np.rint(pts).astype("i"), col, aa)
    return sample(curve, t, [end])[0]


def progress(key, d, f, rev):
    if key == "sea" and rev >= 3:
        marks = [d[routes[key].index(n)] for n in ports]
        return float(np.interp(f, 6 + np.arange(9) * 13, marks) / d[-1])
    return float(np.clip((f - 4) / 104, 0, 1))


def reveal(idx, f):
    if not idx:
        return 1.0
    return float(ease((f - 13 * idx + 1) / 7.0))


def register(a, key, d, frac, rev, f):
    x = 942
    words(a, era[key], x, 29, 21, gold, 1, align="left")
    words(a, title[key], x, 75, 30, warm, 1, align="left")
    line(a, [(x, 110), (1254, 110)], (87, 123, 121))
    if key == "sea":
        for j, port in enumerate(ports):
            idx = routes[key].index(port)
            t = d[idx] / d[-1]
            y = 136 + j * 35
            active = frac >= t - 1e-6
            latin(a, "%02d" % (j + 1), x, y + 6, 0.5, gold if active else mint)
            words(a, place_text[port], x + 46, y, 21, warm, align="left", fade=reveal(j, f))
            if rev >= 3:
                mode = {0: "出発", 4: "漂着", 7: "上陸", 8: "陸路"}.get(j)
                if mode:
                    words(
                        a,
                        mode,
                        1250,
                        y,
                        22,
                        mint if j != 4 else gold,
                        0.74,
                        align="right",
                        fade=reveal(j, f),
                    )
                line(a, [(974, y + 16), (1252, y + 16)], (26, 57, 61))
            else:
                disk(a, [1247, y], 4, gold if active else mint, -1 if active else 1)
    elif key == "ascent":
        words(a, "ガリラヤ湖", x, 144, 21, warm, align="left")
        latin(a, "-210 m", 1156, 151, 0.64, mint)
        words(a, "エルサレム", x, 186, 21, warm, align="left")
        latin(a, "750 m", 1165, 193, 0.64, gold)
        dx = d / d[-1]
        poly = np.c_[x + dx * 305, 344 - meters * 0.12].astype("i")
        cv2.fillPoly(a, [np.vstack([poly, [1247, 378], [x, 378]]).astype("i")], (31, 73, 73), aa)
        line(a, [(x, 344), (1248, 344)], mint)
        line(a, poly, gold, 2)
        disk(a, [x + 305 * frac, 344 - np.interp(frac, dx, meters) * 0.12], 6, warm)
        if rev >= 3:
            current = np.interp(frac, dx, meters)
            xx = round(x + 305 * frac)
            yy = round(344 - current * 0.12)
            line(a, [(xx, yy + 8), (xx, 379)], mint)
            latin(a, "%+d m" % round(current), 1164, 221, 0.53, warm)
            latin(a, "0 m", 1200, 337, 0.46, mint)
            for k in (4, 7):
                disk(a, poly[k], 3, warm)
        latin(a, "0", x, 401, 0.46, warm)
        latin(a, "~ %d km" % round(d[-1]), 1155, 401, 0.53, warm)
    else:
        for i, (msg, text, c) in enumerate(
            [("行き", "エルサレム → バビロン", red), ("帰り", "バビロン → エルサレム", blue)]
        ):
            y = 157 + i * 114
            words(a, msg, x + 43, y, 23, gold, align="left")
            disk(a, (x + 14, y), 11, warm)
            disk(a, (x + 14, y), 8, c)
            words(a, text, x, y + 47, 21, warm, align="left")
        latin(a, "~ %d km" % round(d[-1]), x + (118 if rev >= 3 else 0), 402, 0.72, mint)
        if rev >= 3:
            words(a, "行き", x, 394, 21, mint, align="left")
            line(a, [(x, 359), (1254, 359)], (66, 96, 95))


def chart(key, rev=1, f=119, stats=None):
    im = background(key, rev).copy()
    a = im[:, :918]
    xy, d = path(key)
    g = grid(key)
    p = g.xy(xy)
    end = d[-1]
    frac = progress(key, d, f, rev)
    tip = draw_line(
        a,
        p,
        d,
        end * frac,
        red if key != "exile" else blue,
        rev,
        8 if key == "exile" else 0,
        land=d[-4] if key == "sea" else None,
    )
    if key == "exile":
        draw_line(a, p, d, end, red, rev, -8)
    for name, ofs in offsets[key].items():
        idx = routes[key].index(name)
        q = p[idx]
        alpha = float(ease((frac - d[idx] / end) * 12 + 1)) if key == "sea" and idx else 1
        if key == "sea":
            alpha = reveal(list(ports).index(name), f)
        if alpha:
            disk(a, q, 8, ink)
            disk(a, q, 6, warm)
            disk(a, q, 4, red if key != "exile" else blue)
            label(
                a,
                place_text[name],
                *np.rint(q + ofs).astype(int),
                24 if key == "sea" else 27,
                alpha,
                stats,
            )
    if rev >= 3 and key == "sea":
        ix = routes[key].index("Malta")
        q = p[ix]
        if frac >= d[ix] / end:
            for sx in [-1, 1]:
                line(a, [q + [-6, -sx * 6], q + [6, sx * 6]], gold, 2)
    disk(a, tip, 11, ink)
    disk(a, tip, 9, gold)
    disk(
        a, tip, 5, blue if key == "exile" or (rev >= 3 and key == "sea" and end * frac > d[-4]) else red
    )
    register(im, key, d, frac, rev, f)
    scale = {"sea": 300, "ascent": 30, "exile": 200}[key]
    span = round(scale / g.km * 918)
    square(
        a,
        (16, 360 if key != "exile" else 128),
        (max(119, 32 + span), 431 if key != "exile" else 199),
        ink,
    )
    sy = 372 if key != "exile" else 140
    latin(a, str(scale) + " km", 25, sy + 14, 0.57, warm)
    ticks(a, (24, sy + 36), (24 + span, sy + 36), gold)
    if key == "sea":
        latin(im, "~ %d km" % round(end), 1137, 37, 0.56, mint)
    if key == "ascent":
        words(im, "＋960", 1104, 30, 20, mint, align="left")
        latin(im, "m", 1180, 38, 0.62, mint)
    return im


def compose(key, scenery, rev, f=119):
    a = np.vstack([chart(key, rev, f), scenery])
    line(a, [(0, 439), (1279, 439)], gold, 1)
    return a
