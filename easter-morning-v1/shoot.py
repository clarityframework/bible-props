from view import *
from math import atan, degrees

# eye, aim, focal length on a 36 mm frame
frames = {
    "garden": [
        ([-5.86, -0.52, 0.84], [1.48, 0.135, 1.12], 36, "night", "明けきらない園"),
        ([-4.94, 2.11, 0.48], [1.34, -0.12, 1.054], 32, "night", "木立と遠い灯"),
        ([-2.7, -1.758, 0.233], [-2.4, -2.13, 0.204], 72, "night", "草の露"),
    ],
    "opening": [
        ([4.173, 2.031, 1.294], [0, -0.792, 0.89], 32, "sunrise", "石と入口"),
        ([3.08, 1.73, 0.52], [0, -0.678, 0.78], 31, "day", "開いた口と溝"),
        ([-3.09, -1.68, 1.37], [-1.629, 0.102, 0.472], 23, "beam", "中へ届く光"),
        ([-0.78, -1.66, 1.19], [-1.846, 0.473, 0.53], 27, "beam", "棚と奥壁"),
        ([1.419, -0.304, 1.429], [0.082, -0.906, 0.894], 44, "sunrise", "円盤の縁"),
        ([-1.76, -0.824, 0.876], [-2.065, 0.438, 0.474], 31, "beam", "別に置かれた巻布"),
        ([-2.969, -1.287, 0.83], [-1.407, 0.191, 0.63], 22, "beam", "石の間を横切る光"),
        ([-0.916, -1.59, 0.903], [-1.915, 0.382, 0.509], 30, "beam", "亜麻布に届く光"),
    ],
    "road": [
        ([-5.3, -1.03, 1.07], [0.98, 0.18, 1.04], 37, "late", "三人の道"),
        ([-4.26, 2.13, 1.4], [2, -0.43, 1.038], 39, "late", "手前にもう一人"),
    ],
    "meal": [
        ([-2.34, -0.96, 1.352], [0.14, 0.061, 0.793], 31, "dusk", "夕方の食卓"),
        ([-0.972, 1.193, 0.78], [0, 0.02, 0.573], 39, "dusk", "西日と卓上"),
        ([0.199, -0.433, 0.82], [0.021, 0.012, 0.531], 41, "dusk", "裂いたパン"),
    ],
    "shore": [
        ([-2.41, -1.41, 0.729], [3, 0.48, 0.342], 32, "lake", "岸と小舟"),
        ([-3.66, 1.621, 0.89], [2.3, 0.534, 0.42], 26, "lake", "岸辺に寄せる舟"),
        ([-0.439, -0.212, 0.721], [0, 0.011, 0.169], 44, "lake", "炭と魚"),
        ([-0.463, 0.508, 0.484], [0.006, 0.179, 0.102], 32, "lake", "パンと熾火"),
    ],
    "unfolded": [([-1.52, -2.41, 2.18], [1.46, 0, 0.041], 30, "day", "置き方を変える前の二枚")],
}
for hour in ("before", "sunrise", "day"):
    for eye, aim, f in [
        ([-4.44, -0.92, 1.35], [2.615, 0.522, 0.92], 29),
        ([-2.51, 1.44, 0.61], [3.4, -0.21, 0.57], 31),
    ]:
        frames["shore"].append((eye, aim, f, hour, "同じ岸の空と水面"))


def lighting(hour, t=1):
    # Direction, direct light, sky irradiance, high and low sky, exposure and extinction.
    if hour == "beam":
        return [
            [1, 0.196 - 0.398 * t, 0.024 + 0.121 * t],
            [2.991, 1.494, 0.513],
            [0.172, 0.234, 0.352],
            [0.082, 0.151, 0.281],
            [1.19, 0.618, 0.244],
            0.875 - 0.145 * t,
            0,
        ]
    return {
        "night": [
            [1, -0.126, 0.027],
            [0.082, 0.047, 0.021],
            [0.124, 0.176, 0.313],
            [0.008, 0.016, 0.061],
            [0.48, 0.242, 0.166],
            0.679,
            0.00764,
        ],
        "before": [
            [1, -0.286, -0.06],
            [0.099, 0.035, 0.029],
            [0.084, 0.123, 0.267],
            [0.015, 0.027, 0.152],
            [0.683, 0.228, 0.216],
            0.644,
            0.0091,
        ],
        "sunrise": [
            [1, -0.284, 0.075],
            [3.93, 1.34, 0.278],
            [0.264, 0.264, 0.381],
            [0.092, 0.126, 0.273],
            [1.56, 0.547, 0.152],
            0.714,
            0.007,
        ],
        "day": [
            [1, -0.42, 0.497],
            [2.61, 2.34, 1.739],
            [0.378, 0.572, 0.824],
            [0.047, 0.195, 0.572],
            [0.641, 0.848, 1.028],
            0.567,
            0.0034,
        ],
        "late": [
            [1, 0.391, 0.138],
            [3.98, 2.154, 0.644],
            [0.348, 0.334, 0.382],
            [0.156, 0.178, 0.222],
            [1.246, 0.54, 0.147],
            0.59,
            0.011,
        ],
        "dusk": [
            [1, -0.27, 0.237],
            [3.84, 1.447, 0.312],
            [0.259, 0.219, 0.256],
            [0.163, 0.115, 0.273],
            [1.21, 0.462, 0.217],
            0.687,
            0.012,
        ],
        "lake": [
            [1, -0.094, 0.102],
            [3.741, 1.713, 0.532],
            [0.306, 0.37, 0.481],
            [0.148, 0.192, 0.389],
            [1.372, 0.742, 0.386],
            0.672,
            0.0213,
        ],
    }[hour]


def sources(key):
    return [[0.075, 0.003, 0.173], [-0.094, -0.021, 0.17], [0.041, -0.075, 0.169]] if key == "shore" else []


def init(key, pose=0):
    lib.start()
    bank.clear()
    load(key, pose)
    lib.commit()
    a = V(sources(key), "f")
    lib.lamps(len(a), ptr(a))


def setup(spec, width, ao=5, samples=1):
    eye, look, lens, hour, _ = spec
    field = degrees(2 * atan(18 / lens))
    v = V([*eye, *look, field], "f")
    lib.gallery(int(hour == "beam"))
    lib.prepare(width, width * 9 // 16, ao, samples, int(hour in ["beam", "dusk"]), ptr(v))


def render(key, hour, width, t=1, ns=2):
    d, light, ambient, high, low, expo, haze = lighting(hour, t)
    p = V(
        [
            *unit(V(d)),
            *light,
            *ambient,
            *high,
            *low,
            expo,
            haze,
            5 if key == "shore" else 1,
            0,
            1,
            0.018 if hour == "beam" else 0.009,
        ],
        "f",
    )
    buf = np.empty((width * 9 // 16, width, 3), "u1")
    lib.render(ptr(p), ns, ptr(buf))
    return buf


def stills(width, keys):
    out = ROOT / "work" if width < 1024 else ROOT / "work" / "gallery"
    out.mkdir(exist_ok=True)
    for key in keys:
        init(key)
        for i, v in enumerate(frames[key]):
            if key == "opening" and i >= 6:
                continue
            if key in ["garden", "road", "shore"] and i == 1:
                init(key, 1)
            if key == "shore" and i == 2:
                init(key)
            setup(v, width, *((14, 3) if width >= 1024 else (5, 1)))
            buf = render(key, v[3], width, 1, 5 if width >= 1024 else 2)
            name = f"{key}-{i + 1}"
            Image.fromarray(buf).save(out / (name + ".jpg"), quality=94, subsampling=0)
            print(name, round(buf.mean(), 2), flush=True)


if __name__ == "__main__":
    stills(int(sys.argv[1]), sys.argv[2:] or frames)
