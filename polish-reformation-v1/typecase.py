"""A small pen alphabet. Paths use a six-by-eight grid. No installed typeface."""

from atelier import *

# Greek capitals, plus the extra Latin sorts for the short notice.
SORTS = {
    "Α": "00 38 60,14 54",
    "Β": "00 08 48 67 65 44 04,44 63 61 40 00",
    "Γ": "00 08 68",
    "Δ": "00 38 60 00",
    "Ε": "60 00 08 68,04 54",
    "Ζ": "08 68 00 60",
    "Η": "00 08,60 68,04 64",
    "Θ": "20 01 07 28 48 67 61 40 20,14 54",
    "Ι": "10 50,30 38,18 58",
    "Κ": "00 08,04 68,04 60",
    "Λ": "00 38 60",
    "Μ": "00 08 33 68 60",
    "Ν": "00 08 60 68",
    "Ο": "20 01 07 28 48 67 61 40 20",
    "Π": "00 08 68 60",
    "Ρ": "00 08 48 67 65 44 04",
    "Σ": "68 08 34 00 60",
    "Τ": "30 38,08 68",
    "Υ": "08 34 68,34 30",
    "Φ": "30 38,23 04 06 27 47 66 64 43 23",
    "Χ": "00 68,08 60",
    "Ω": "00 20 02 06 28 48 66 62 40 60",
    "C": "67 48 28 06 02 20 40 61",
    "D": "00 08 48 66 62 40 00",
    "F": "00 08 68,04 54",
    "G": "67 48 28 06 02 20 40 61 64 34",
    "L": "08 00 60",
    "Q": "20 01 07 28 48 67 61 40 20,32 60",
    "R": "00 08 48 67 65 44 04,24 60",
    "S": "67 48 28 07 05 63 61 40 20 01",
    "V": "08 30 68",
    "X": "00 68,08 60",
}
SORTS.update({a: SORTS[b] for a, b in zip("ABEHIJKMNOPT", "ΑΒΕΗΙΙΚΜΝΟΡΤ")})
GREEK = [
    "ΕΝ ΑΡΧΗ",
    "ΕΠΟΙΗΣΕΝ",
    "Ο ΘΕΟΣ ΤΟΝ",
    "ΟΥΡΑΝΟΝ",
    "ΚΑΙ ΤΗΝ ΓΗΝ",
    "Η ΔΕ ΓΗ ΗΝ",
    "ΑΟΡΑΤΟΣ",
    "ΚΑΙ ΑΚΑΤΑ",
    "ΣΚΕΥΑΣΤΟΣ",
    "ΚΑΙ ΣΚΟΤΟΣ",
    "ΕΠΑΝΩ ΤΗΣ",
    "ΑΒΥΣΣΟΥ",
]


def letters(s, rows, map_point, cap=None):
    for i, line in enumerate(rows):
        for j, c in enumerate(line):
            if c == " ":
                continue
            for path in SORTS[c].split(","):
                seq = [V([int(x), int(z)], float) for x, z in path.split()]
                for p, q in zip(seq, seq[1:]):
                    u = unit(q - p)
                    d = V([u[1], -u[0]]) * (0.64 if abs(u[0]) < 0.65 else 0.39)

                    def project(a):
                        return map_point(
                            (j + (a[0] + 0.5) / 9) / 12,
                            (i + 1 - (a[1] + 0.5) / 13) / len(rows),
                        )

                    s.quad(
                        *(project(a) for a in [p - d, q - d, q + d, p + d]),
                        "madder" if i == 0 and j == 0 and cap else "ink"
                    )


def lines(s, fn, n=16, blocks=1):
    for side in range(blocks):
        for i in range(n):
            v = (i + 0.163) / n
            length = s.rng.uniform(0.64, 1) if i % 5 == 4 else 0.976
            for j in range(8):
                x = (side + 0.016 + length * j * 0.118) / blocks
                y = x + s.rng.uniform(0.067, 0.116) / blocks
                a = v + s.rng.uniform(0.16, 0.36) / n
                s.quad(fn(x, v), fn(y, v), fn(y, a), fn(x, a), "ink")


def book(s, k, p, yaw, greek=True):
    with s.item(k, p, yaw):
        for i in (-1, 1):
            s.block([i * 0.129, 0, 0.006], [0.258, 0.349, 0.012], "hide", 0.002)
            s.block([i * 0.125, 0, 0.025], [0.246, 0.333, 0.026], "ivory", 0.001)

            def page(u, v):
                r = u if i > 0 else 1 - u
                return V(
                    [
                        i * (0.002 + 0.245 * r),
                        0.166 - 0.332 * v,
                        0.039 + 0.019 * sin(2.98 * r**0.793),
                    ]
                )

            s.panel(
                [
                    [page(u, v) for u in np.linspace(0, 1, 33)]
                    for v in np.linspace(0, 1, 4)
                ],
                "paper",
            )
            for edge in (0, 1):
                a = V([page(u, edge) for u in np.linspace(0, 1, 33)])
                s.panel([a, a * [1, 1, 0] + Z * 0.038], "ivory")
            u = 0 if i < 0 else 1
            a = V([page(u, v) for v in [0, 1]])
            s.panel([a, a * [1, 1, 0] + Z * 0.038], "ivory")

            def surface(u, v):
                return page(0.09 + 0.83 * u, 0.08 + 0.841 * v) + Z * 0.00061

            if greek:
                letters(s, GREEK[:6] if i < 0 else GREEK[6:], surface, True)
            else:
                lines(s, surface, 20, 2)
        s.rod([0, -0.172, 0.014], [0, 0.172, 0.014], 0.014, "hide", 16)


def closed(s, p, w, d, h, m):
    s.block(V(p) + Z * h * 0.5, [w - 0.007, d - 0.012, h - 0.011], "ivory", 0.002)
    for z in (0.00275, h - 0.00275):
        s.block(V(p) + Z * z, [w, d, 0.0055], m, 0.001)
    s.block(V(p) + [-0.5 * w, 0, h * 0.5], [0.012, d, h], m, 0.003)
