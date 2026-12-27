"""All transforms are continuous on the closed interval 0 through 6 s."""

from form import *

RISE = 5.656
FPS = 24
N = 144


def fade(x):
    t = np.clip(x, 0, 1)
    return t * t * t * (10 + t * (-15 + 6 * t))


def shimmer(t):
    return float(fade((t - 0.27) / 2.147) * fade((5.73 - t) / 2.147))


def opening(t):
    return float(fade((t - 0.338) / 4.727))


def track(key, t):
    if key.startswith("Epiphany"):
        k = shimmer(t)
        return V([0, 1.689 + 0.063 * (1.0 - k), 3.474 + 0.031 * k]), 0, 1.0
    if key.startswith("Flank"):
        sign = 1 if "east" in key else -1
        return (
            V([sign * 6.659, 1.926, 4.85 + 0.183 * sin(0.768 * t + sign)]),
            -0.137 * sign,
            1.0,
        )
    if key.startswith("Leaf"):
        u = 1 if "right" in key else -1
        return V([2.94 * u, 2.81, 3.793]), -u * 1.325 * opening(t), 1.0
    if key.startswith("Falling"):
        i = int(key[7:])
        a = 1 if i % 2 else -1
        p = (i * 7 % 19) / 19
        f = fade((t - 0.018 - (i % 7) * 0.19) / (4.3 + 0.257 * (i % 3)))
        return (
            V(
                [
                    a * (4.28 + 8.34 * p + 0.851 * f),
                    5.0 + i % 5,
                    11.68 + 2.7 * sin(i * 5.47) - f * (10.217 + 3.53 * sin(i * 5.47)),
                ]
            ),
            0.52 * i,
            0.159 + 0.124 * p,
        )
    if key.startswith("Wild"):
        j = int(key[4])
        p = V(
            [[-14.51, 8.41, 0], [-5.47, 0.6, 0], [4.916, 3.731, 0], [17.8, 17.83, 0]]
        )[j]
        r = [1.474, 1.279, 1.244, 2.11][j]
        q = fade((t - 0.114 - 0.43 * j) / 3.93)
        return (
            p + Z0 * (r * (-6.49 + RISE * q) + 0.106 * sin(t * 2.347 + j * 2.1)),
            [0.172, -0.416, -0.273, -0.383][j],
            r,
        )
    return None


Z0 = V([0.0, 0.0, 1.0])


def animate(doc, acc):
    times = lin(0, 6, N)
    channels = []
    samplers = []
    known = {}
    for i, node in enumerate(doc["nodes"]):
        k = node["name"]
        if track(k, 0) is None:
            continue
        if not channels:
            time = acc(times, pos=True, motion=True)
        if k not in known:
            pos, rot, scale = zip(*(track(k, t) for t in times))
            vals = {
                "translation": gl(pos),
                "rotation": xyz(
                    np.zeros(len(rot)), sin(V(rot) / 2), np.zeros(len(rot))
                ),
            }
            vals["rotation"] = np.column_stack([vals["rotation"], cos(V(rot) / 2)])
            vals["scale"] = np.tile(V(scale)[:, None], (1, 3))
            known[k] = {}
            for prop, value in vals.items():
                if np.max(np.ptp(value, axis=0)) < 1e-9:
                    continue
                known[k][prop] = len(samplers)
                samplers.append(
                    dict(
                        input=time,
                        output=acc(value, motion=True),
                        interpolation="LINEAR",
                    )
                )
        for prop, idx in known[k].items():
            channels.append(dict(sampler=idx, target=dict(node=i, path=prop)))
    if channels:
        doc["animations"] = [dict(name="Passage", channels=channels, samplers=samplers)]
