"""Marks are paths in local page coordinates. No fonts or scanned documents."""

import numpy as np

marks = {
    "A": "00 24 40/11 31",
    "E": "44 04 00 40/02 32",
    "F": "44 04 00/02 32",
    "I": "14 34/24 20/10 30",
    "L": "04 00 40",
    "M": "00 04 22 44 40",
    "N": "00 04 40 44",
    "O": "10 01 03 14 34 43 41 30 10",
    "R": "00 04 34 43 32 02/22 40",
    "S": "43 34 14 03 12 32 41 30 10 01",
    "T": "04 44/24 20",
    "V": "04 20 44",
    "X": "04 40/44 00",
    "C": "43 34 14 03 01 10 30 41",
    "P": "00 04 34 43 32 02",
    "D": "00 04 24 43 41 20 00",
    "U": "04 01 10 30 41 44",
}


def sheet(key):
    rng = np.random.default_rng(1812)
    W, H = (1320, 860) if key in ("map", "stone") else (800, 1152)
    a = np.zeros((H, W, 3), dtype="u1")
    a[:] = [244, 226, 182] if key != "stone" else [219, 204, 179]
    ink = [50, 31, 19]
    red = [165, 40, 18]

    def line(s, t, r=1, c=ink):
        x0, y0 = s
        x1, y1 = t
        x0 *= W
        x1 *= W
        y0 *= H
        y1 *= H
        l = max(0, int(min(x0, x1) - r - 2))
        h = max(0, int(min(y0, y1) - r - 2))
        z = a[h : int(max(y0, y1) + r + 2), l : int(max(x0, x1) + r + 2)]
        if not z.size:
            return
        v, u = np.indices(z.shape[:2])
        x = u + l - x0
        y = v + h - y0
        dx = x1 - x0
        dy = y1 - y0
        t = np.clip((x * dx + y * dy) / max(0.01, dx * dx + dy * dy), 0, 1)
        z[(x - dx * t) ** 2 + (y - dy * t) ** 2 < r * r] = c

    def run(x, y, w, h, t, r, c=ink):
        for i, b in enumerate(t):
            for part in marks.get(b, "").split("/"):
                pts = [(x + w * (i + int(k[0]) * 0.18), y + h * (1 - int(k[1]) * 0.25)) for k in part.split()]
                for q, p in zip(pts, pts[1:]):
                    line(q, p, r, c)

    def box(x, y, a, b, c=red, r=2):
        for s, t in [((x, y), (a, y)), ((a, y), (a, b)), ((a, b), (x, b)), ((x, b), (x, y))]:
            line(s, t, r, c)

    if key.startswith("page"):
        box(0.072, 0.053, 0.928, 0.947, [150, 92, 45], 2)
        box(0.084, 0.063, 0.916, 0.937, [150, 92, 45], 1)
        for j, t in enumerate(["IN", "CERA", "ET", "VERO", "VITA", "PER", "MARI", "VIA", "FIAT"]):
            if j in (3, 4, 5):
                continue
            run(0.22, 0.1 + j * 0.094, 0.154, 0.061, t, 4, ink if j % 4 else red)
        run(0.343, 0.369, 0.409, 0.235, "O" if key == "pageA" else "C", 15, red)
        # Same letters and ruling on both leaves apart from the marked glyph.
        for j in [2, 6]:
            line((0.12, j * 0.094 + 0.137), (0.19, j * 0.094 + 0.137), 5, red)
    elif key == "stone":
        box(0.023, 0.042, 0.977, 0.958, [121, 109, 84], 6)
        run(0.135, 0.143, 0.108, 0.14, "MEMORIA", 8)
        run(0.144, 0.719, 0.078, 0.122, "IN PACE", 6)
        for _ in range(360):
            q = rng.uniform(0.183, 0.785), rng.uniform(0.4, 0.64)
            line(
                q,
                (q[0] + rng.uniform(-0.031, 0.083), q[1] - 0.047),
                rng.uniform(2, 10),
                rng.choice([[162, 145, 119], [127, 119, 93], [194, 168, 123], [245, 224, 187]]),
            )
    elif key == "map":
        box(0.024, 0.029, 0.976, 0.97, [78, 44, 21], 3)
        for k in range(1, 10):
            line((k * 0.1, 0.03), (k * 0.1, 0.97), 1, [206, 172, 116])
        for i in range(1, 8):
            line((0.024, i * 0.122), (0.976, i * 0.122), 1, [206, 172, 116])
        u = np.linspace(0.036, 0.967, 251)
        coast = (
            0.4
            + 0.081 * np.sin(u * 11)
            + 0.08 * np.sin(u * 4)
            + 0.026 * np.sin(u * 39)
            + rng.normal(0, 0.006, len(u))
        )
        for j, (y, x) in enumerate(zip(u, coast)):
            if j:
                line((coast[j - 1], u[j - 1]), (x, y), 3)
            if j % 4 == 0:
                line((x - 0.064, y), (x - 0.016, y), 1.2, [59, 116, 118])
        for i in range(60):
            x, y = rng.uniform(0.63, 0.89), rng.uniform(0.08, 0.86)
            line((x - 0.013, y + 0.026), (x, y), 1.6)
            line((x, y), (x + 0.016, y + 0.025), 2)
        for s, t in [
            ((0.51, 0.84), (0.566, 0.66)),
            ((0.566, 0.66), (0.50, 0.5)),
            ((0.5, 0.5), (0.605, 0.414)),
            ((0.605, 0.414), (0.55, 0.17)),
        ]:
            line(s, t, 4, red)
            line(s, s, 10, red)
        for x, y in [(0.14, 0.19), (0.19, 0.76), (0.29, 0.43)]:
            run(x, y, 0.03, 0.032, "MARE", 1.5)
    else:
        for x in [0.08, 0.14, 0.45, 0.65, 0.76, 0.92]:
            line((x, 0.04), (x, 0.96), 2, red)
        for j in range(23):
            y = 0.054 + 0.04 * j
            line((0.08, y), (0.92, y), 1, [167, 97, 74])

            def roman(n):
                k = ""
                for m, t in [(50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]:
                    k += t * (n // m)
                    n %= m
                return k

            for x, t in [
                (0.094, "I" if j % 2 else "X"),
                (0.166, roman(16 + 2 * j)),
                (0.47, roman((4 * j) % 17 + 1)),
                (0.671, roman(j % 5 + 1)),
                (0.786, roman(j % 9 + 1)),
            ]:
                run(x, y + 0.008, 0.022, 0.021, t, 1.53, red if j == 11 else ink)
    y, x = np.indices((H, W))
    gr = rng.normal(0, 4, (H, W)) + rng.normal(0, 2, (H, 1)) + rng.normal(0, 2, (1, W))
    return np.clip(a + gr[:, :, None], 0, 255).astype("u1")
