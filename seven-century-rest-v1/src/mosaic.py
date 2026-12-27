"""Rosettes in a repeating opus tessellatum field."""

from materials import np, pack


def tesserae(n=1536):
    rand = np.random.default_rng(722)
    y, x = np.indices((n, n), dtype="f") / (n / 96)
    y += 0.029 * rand.normal(size=x.shape)
    x += 0.029 * rand.normal(size=x.shape)
    i, j = x.astype(int) % 96, y.astype(int) % 96
    u, v = i - 47.5, j - 47.5
    r = np.hypot(u, v)
    theta = np.arctan2(v, u)
    s = r * np.sin(theta * 4)
    k = np.maximum(abs(u), abs(v))
    c = np.zeros(x.shape, "i")
    c[r < 35] = 1
    c[r < 33] = 3
    c[r < 31] = 2
    c[r < 29] = 0
    c[(r < 27) & (abs(s) < 9)] = 2
    c[(r < 25) & (abs(s) < 5)] = 3
    c[(r < 23) & (abs(s) < 2)] = 0
    corner = np.hypot(abs(u) - 29, abs(v) - 29)
    c[corner < 6] = 1
    c[corner < 4] = 3
    c[r < 11] = 1
    c[r < 8] = 3
    c[r < 5] = 2
    c[k > 40] = 1
    c[k > 42] = 0
    c[k > 44] = 3
    c[k > 46] = 1
    palette = np.float32([[221, 206, 174], [55, 48, 50], [142, 62, 42], [194, 144, 67]])
    q = rand.uniform(0.72, 1.15, (96, 96))[i, j]
    seam = np.minimum(abs(x - np.rint(x)), abs(y - np.rint(y)))
    t = np.clip((seam - 0.035) * 16, 0, 1)
    colors = palette[c] * q[..., None]
    noise = rand.standard_normal(x.shape, dtype="f")
    pack(
        "Mosaic",
        colors * t[..., None] + np.float32([75, 65, 55]) * (1 - t[..., None]),
        t * q + 0.044 * noise,
        noise[..., None] * 7,
    )


if __name__ == "__main__":
    tesserae()
