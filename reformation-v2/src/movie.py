from show import *


def shot(i, w=864, aa=3, ao=4):
    t = i / 24

    def phase(x):
        v = np.clip(x, 0, 1)
        return v * v * (3 - 2 * v)

    pull = phase((t - 1.42) / 1.71) - phase((t - 4.92) / 1.77)
    close = phase((t - 5.84) / 1.59)
    eye = (
        V([-1.256, -2.71, 1.85])
        + V([-0.219, 0.412, -0.265]) * pull
        + V([0.508, 0.928, -0.292]) * close
    )
    aim(
        "action",
        eye,
        [
            -0.055,
            -0.772 + 0.667 * pull - 0.176 * close,
            1.186 + 0.31 * pull + 0.067 * close,
        ],
        56 + 5 * pull - 6 * close,
        4,
        ["shop", "press"],
    )
    return picture("action", w, aa, ao, i)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    path.mkdir(exist_ok=True, parents=True)
    if len(sys.argv) > 2:
        for i in [0, 19, 35, 58, 83, 99, 129, 158, 173, 191]:
            Image.fromarray(shot(i, 576, 2)).save(path / (str(i) + ".jpg"), quality=95)
    else:
        for i in range(192):
            Image.fromarray(shot(i)).save(path / f"{i:03}.png")
