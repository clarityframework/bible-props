"""Independent Roman capitals. Stroke paths are in units of one cap height."""

from atelier import *

BRIDGE = "FACIVNDVM · COERAVIT"
APPROVAL = "IDEMQVE · PROBAVIT"
BAKER = "EST · HOC · MONIMENTVM"
ATTIC = "INSIGNIBVS · VIRTVTIBVS · EORVM · DOMI · FORISQVE · S · P · Q · R"


def curve(x, y, rx, ry, a, b, n=13):
    t = lin(a * pi, b * pi, n)
    return list(zip(x + rx * cos(t), y + ry * sin(t)))


def strokes(c):
    bowl = [(0, 1), (0.32, 1)] + curve(0.32, 0.756, 0.322, 0.244, 0.5, -0.5)[1:] + [(0, 0.512)]
    paths = {
        "A": [[(0, 0), (0.394, 1), (0.789, 0)], [(0.149, 0.368), (0.632, 0.368)]],
        "B": [
            [(0, 0), (0, 1)],
            bowl,
            [(0, 0.512), (0.342, 0.512)] + curve(0.342, 0.256, 0.335, 0.256, 0.5, -0.5)[1:] + [(0, 0)],
        ],
        "C": [curve(0.416, 0.5, 0.416, 0.5, 0.229, 1.788, 21)],
        "D": [[(0, 0), (0, 1), (0.246, 1)] + curve(0.246, 0.5, 0.508, 0.5, 0.5, -0.5)[1:] + [(0, 0)]],
        "E": [[(0.589, 0), (0, 0), (0, 1), (0.573, 1)], [(0, 0.53), (0.454, 0.53)]],
        "F": [[(0, 0), (0, 1), (0.571, 1)], [(0, 0.524), (0.442, 0.524)]],
        "G": [
            curve(0.426, 0.5, 0.426, 0.5, 0.215, 1.737, 20),
            [(0.731, 0.115), (0.731, 0.426), (0.561, 0.426)],
        ],
        "H": [[(0, 0), (0, 1)], [(0.702, 0), (0.702, 1)], [(0, 0.5), (0.702, 0.5)]],
        "I": [[(0, 0), (0, 1)]],
        "M": [[(0, 0), (0, 1), (0.493, 0.106), (0.987, 1), (0.987, 0)]],
        "N": [[(0, 0), (0, 1), (0.709, 0), (0.709, 1)]],
        "O": [curve(0.442, 0.5, 0.442, 0.5, 0.0, 2.0, 24)],
        "P": [[(0, 0), (0, 1)], bowl],
        "Q": [
            curve(0.442, 0.5, 0.442, 0.5, 0.0, 2.0, 24),
            [(0.483, 0.241), (0.788, -0.073), (0.96, -0.106)],
        ],
        "R": [[(0, 0), (0, 1)], bowl, [(0.308, 0.508), (0.674, 0.014), (0.764, -0.013)]],
        "S": [
            [
                (0.621, 0.849),
                (0.511, 0.961),
                (0.373, 1),
                (0.209, 0.983),
                (0.066, 0.897),
                (0.018, 0.772),
                (0.079, 0.638),
                (0.546, 0.381),
                (0.62, 0.279),
                (0.611, 0.172),
                (0.536, 0.061),
                (0.39, 0),
                (0.198, 0.012),
                (0.076, 0.067),
                (0, 0.168),
            ]
        ],
        "T": [[(0, 1), (0.752, 1)], [(0.376, 1), (0.376, 0)]],
        "V": [[(0, 1), (0.389, 0), (0.779, 1)]],
        "·": [[(0, 0.462), (0.032, 0.52)]],
    }
    return paths[c]


def legend(s, p, text, w, cap, plate=True, c=INK):
    x, y, z = p
    if plate:
        s.b(
            "Travertine inscription field", [x, y + 0.078, z], [w + 0.48, 0.157, cap * 1.85], WHITE, CALCITE
        )
        for sign in [-1, 1]:
            s.b("Border", [x, y - 0.014, z + sign * 0.884 * cap], [w + 0.48, 0.116, 0.036], MILK, CALCITE)
    paths = []
    pen = 0.0
    for letter in text:
        if letter == " ":
            pen += 0.133
            continue
        ch = strokes(letter)
        left = min(a for path in ch for a, b in path)
        right = max(a for path in ch for a, b in path)
        for path in ch:
            for (a, b), (u, v) in zip(path, path[1:]):
                paths.append((pen + a - left, b, pen + u - left, v, 0.091 if letter != "·" else 0.139))
            if len(path) < 7 and letter != "·":
                for a, b in (path[0], path[-1]):
                    if b in (0, 1):
                        paths.append((pen + a - left - 0.102, b, pen + a - left + 0.102, b, 0.042))
        pen += right - left + 0.301
    ratio = w / (pen - 0.301)
    for i, (a, b, u, v, t) in enumerate(paths):
        q = V([x + (a - (pen - 0.301) * 0.5) * ratio, y - 0.003, z + (b - 0.5) * cap])
        dst = V([(u - a) * ratio, 0, (v - b) * cap])
        width = cap * t * (0.623 + 0.377 * abs(unit(dst)[2]))
        axis = unit(dst)
        s.b(
            "Incised letters",
            q + dst * 0.5 - Y * (i % 4) * 0.00026,
            [np.linalg.norm(dst) + width * 0.429, 0.0095, width],
            c,
            DARK,
            R=V([axis, Y, np.cross(axis, Y)]),
        )
    s.lines.append([text, [x, y, z], w, cap])
