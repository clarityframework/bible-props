"""Fixed optical axis, 36 mm wide film. Metres, Z up, viewer looks north."""

import numpy as np
from form import V, ROOT

# id, label, vocabulary, human origin, direction, eye, look, focal length,
# ambient exposure, time, alternate clear stand, lamp positions / rgb / radiant intensity
SHOTS = {
    "doors": (
        "雲に開く門",
        "雲 天 門 door cloud 開く",
        "階段を見上げる人の先で両扉が開く",
        [-2.13, -8.25, 0],
        -24,
        [0.54, -12.67, 1.396],
        [0, 1.32, 4.244],
        25,
        0.96,
        "day",
        [-0.96, -8.3],
        [[0, 4.88, 4.92, 1, 0.65, 0.29, 108], [-5, -5, 6, 0.4, 0.6, 1, 16]],
    ),
    "deep": (
        "海から立つ影",
        "荒海 波 影 sea storm",
        "荒波を割って立つ、輪郭の途切れた影",
        [-1.567, -4.64, 1.552],
        -16,
        [0.78, -9.368, 2.46],
        [0.2, 9.0, 3.22],
        29,
        1.12,
        "dusk",
        [-2.85, -5.56],
        [[-2, 31, 13, 0.67, 0.85, 1, 487]],
    ),
    "wheels": (
        "火と目のある輪",
        "火 目 車輪 wheel fire",
        "雲と火の中から輪とその縁の目が現れる",
        [-1.834, -3.612, 0],
        -19,
        [0.31, -8.877, 1.504],
        [0.47, 1.32, 2.096],
        30,
        0.89,
        "dusk",
        [-1.43, -4.31],
        [
            [0.43, 0.48, 1.057, 1, 0.226, 0.027, 15],
            [-4, 3, 3, 1, 0.464, 0.078, 22],
            [4, 3, 3, 1, 0.452, 0.07, 18],
        ],
    ),
    "glass": (
        "ガラスの海",
        "澄んだ海 水面 御座 七つの灯 glass throne",
        "誰も座らない御座と七つの灯が映る",
        [-3.77, -9.02, 0],
        -16,
        [-0.85, -16.45, 1.23],
        [0, 4.6, 2.317],
        29,
        0.93,
        "day",
        [-4.42, -9.19],
        [[0, 5.61, 7.21, 1, 0.81, 0.472, 76], [-6, -4, 10, 0.34, 0.72, 1, 58]],
    ),
    "valley": (
        "乾いた骨の谷",
        "谷 骨 静寂 bones valley",
        "乾いた骨が散らばる谷を見渡す",
        [-1.82, -2.06, 0],
        -18,
        [0.18, -6.91, 1.08],
        [0.733, 3.143, 0.481],
        29,
        1.17,
        "day",
        [-2.86, -2.13],
        [[4, 3, 10, 1, 0.65, 0.39, 18]],
    ),
    "city": (
        "光の都",
        "天 都 下る 光 飛来 city light",
        "山の向こう、雲を分けて降りてくる黄金の城壁",
        [1.85, -3.17, 0],
        21,
        [0.18, -7.947, 1.359],
        [0, 71, 10.9],
        28,
        0.87,
        "dusk",
        [0.816, -2.847],
        [[0, 258, 152, 1, 0.57, 0.17, 24243]],
    ),
}
KEYS = list(SHOTS)
DYNAMIC = ("doors", "wheels")


def desc(k):
    title, words, says, p, a, eye, look, lens, gain, hour, stand, lights = SHOTS[k]
    return dict(
        name=k,
        title=title,
        words=words.split(),
        says=says,
        person=[p, a],
        eye=eye,
        look=look,
        lens=lens,
        gain=gain,
        hour=hour,
        stand=[[*stand, 0]],
        lamps=lights,
        metres=1,
        up="Z",
    )


def sun(k):
    p = np.array(
        [
            [-0.56, 0.65, 0.79],
            [-0.22, 0.962, 0.29],
            [0.39, 0.751, 0.628],
            [-0.555, 0.62, 0.52],
            [0.762, 0.462, 0.338],
            [-0.23, 0.963, 0.31],
        ][KEYS.index(k)]
    )
    return (p / np.linalg.norm(p)).tolist()
