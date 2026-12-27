"""Granite marker, volcanic bedrock and small tile-roofed sanctuary."""

from halls import *


def stone_cross(s, o):
    x, y, z = o
    c = V([0.661, 0.248, 0.127])
    s.brick("Pedestal", [x, y, z + 0.194], [1.369, 0.823, 0.388], c, CUT)
    s.brick("Tuff slab", [x, y, z + 1.461], [1.045, 0.274, 2.17], c, CUT)
    y -= 0.148
    for side in [-1, 1]:
        p = V([x + side * 0.438, y, z + 0.529])
        for m in [-1, 1]:
            t = lin(0, 1, 85)
            line(
                s,
                "Interlace",
                p + xyz(0.039 * m * sin(56 * t), -0.023 * m * cos(56 * t), 1.874 * t),
                0.018,
                c * 1.266,
            )

    def rosette(u, v, r, n):
        for i in range(n):
            t = i * 2 * pi / n
            a = lin(0, 1, 10)
            d = r * (0.03 + 0.903 * a)
            line(
                s,
                "Rosette",
                xyz(u + d * cos(t + 0.624 * a), y - 0.03, v + d * sin(t + 0.624 * a)),
                r * 0.046,
                c * 1.338,
            )
        t = lin(0, 2 * pi, 53)
        line(s, "Ring", xyz(u + r * cos(t), y - 0.034, v + r * sin(t)), 0.018, c * 1.151)

    rosette(x, z + 0.857, 0.287, 24)
    halo = z + 1.769
    for a, d in zip(lin(0, pi * 1.5, 3), [0.32, 0.493, 0.32, 0.64]):
        u = X * cos(a) + Z * sin(a)
        v = Z * cos(a) - X * sin(a)
        p = V([x, y - 0.039, halo])
        for m in [-1, 1]:
            t = lin(0, 1, 14)
            q = p + u * (d * t)[:, None] + m * v * (0.044 + 0.069 * t**3)[:, None]
            line(s, "Flared arms", q, 0.023, c * 1.133)
            s.ball("Knot", q[-1], [0.041, 0.024, 0.043], c * 1.287, 9)
        s.bar("End", p + u * d - v * 0.112, p + u * d + v * 0.112, 0.021, c * 1.29)
    for m in [-1, 1]:
        rosette(x + 0.227 * m, z + 2.126, 0.118, 13)
        t = lin(0, 1, 30)
        line(
            s,
            "Foliage",
            xyz(x + m * t * 0.325, y - 0.044, z + 1.145 + 0.212 * t + 0.105 * sin(3 * t)),
            0.022,
            c * 1.17,
        )
    s.ball("Heart", [x, y - 0.068, halo], [0.087, 0.048, 0.087], c * 0.79)


def cross_plan(s, w, d, a, h, c, base=0.0, rock=False):
    # Keep the central crossing open. Each arm has two returns and an end.
    dep = 0.497 if rock else 0.384
    for m in [-1, 1]:
        for side in [-1, 1]:
            s.wall(
                "Arm",
                *sorted([m * (a * 0.5 - dep * 0.5), m * (d * 0.5 - dep)]),
                side * (a - dep) / 2,
                base,
                h,
                dep,
                c,
                side=True,
                course=0.583 if rock else 0.329,
            )
            s.wall(
                "Arm",
                *sorted([m * (a * 0.5 - dep * 0.5), m * (w * 0.5 - dep)]),
                side * (a - dep) / 2,
                base,
                h,
                dep,
                c,
                course=0.583 if rock else 0.329,
            )
        for vertical, length in [(False, d), (True, w)]:
            wall = m * (length - dep) * 0.5
            holes = [opening(0, 1.273, 2.364)] if m == -1 and not vertical else [(0, 0.568, 1.445, 2.765)]
            cap = h * 0.511 if rock else h
            s.wall(
                "End", -a * 0.5, a * 0.5, wall, base, cap, dep, c, holes, vertical, 0.584 if rock else 0.326
            )
            if rock:
                s.wall(
                    "Upper",
                    -a * 0.5,
                    a * 0.5,
                    wall,
                    base + cap,
                    h - cap,
                    dep,
                    c,
                    [(0, 0.746, 0.79, 2.321)],
                    vertical,
                    0.586,
                )
                for q in [-1, 1]:
                    v = V([q * 0.423, m * (length / 2 + 0.043), base + cap + 2.281])
                    if vertical:
                        v = v[[1, 0, 2]]
                    p = v - (Y if vertical else X) * q * 0.422 + 0.628 * Z
                    s.bar("Pointed light", v, p, 0.073, c * 1.241, CUT)
                    s.bar("Pointed light", v, v - 1.534 * Z, 0.066, c * 1.213, CUT)
            else:
                s.archway(
                    [
                        m * (length / 2) if vertical else 0,
                        0 if vertical else m * length / 2,
                        base + holes[0][-1],
                    ],
                    0.684 if holes[0][1] > 1 else 0.393,
                    0.13,
                    0.119,
                    c * 1.27,
                    vertical,
                )
    for m in [-1, 1]:
        s.brick("Arm ceiling", [0, m * (a + d) * 0.25, base + h + 0.047], [a, (d - a) * 0.5, 0.099], c, CUT)
        s.brick("Arm ceiling", [m * (a + w) * 0.25, 0, base + h + 0.047], [(w - a) * 0.5, a, 0.099], c, CUT)


def rock(s):
    c = V([0.679, 0.331, 0.209])
    s.hue = c
    for i in range(3):
        depth = 14 - 1.208 * i
        for w, d in [(depth, 6.44 - i * 0.92), (6.44 - i * 0.92, depth)]:
            s.brick(
                "Stepped plinth", [0, 0, 0.2505 + 0.5015 * i], [w, d, 0.503], c * (1 - 0.061 * i), LEDGE
            )
    cross_plan(s, 11.0, 11.0, 4.12, 9.294, c, 1.505, True)
    s.brick("Crossing cap", [0, 0, 10.75], [4.12, 4.12, 0.291], c, LEDGE)
    for h in [2.37, 5.317, 6.184, 9.87, 10.75]:
        for m in [-1, 1]:
            for flip in [True, False]:
                p = [0, m * 5.51, h]
                sz = [4.29, 0.174, 0.218]
                if flip:
                    p[:2] = p[1::-1]
                    sz[:2] = sz[1::-1]
                s.brick("Ledge", p, sz, c, LEDGE)
    for i in range(3):
        b = 1.836 - 0.456 * i
        l = 5.196 - i * 0.51
        path = []
        for j in range(4):
            for x, y in [(b, b), (b, l), (-b, l), (-b, b)]:
                path.append(V([x, y, 10.919]) @ yaw(j * pi / 2))
        for p, q in zip(path, path[1:] + path[:1]):
            if np.linalg.norm(q - p) > 0.001:
                s.bar("Roof crosses", p, q, 0.081, c * 1.19, LEDGE, 8)
    for a in [-1, 1]:
        for b in [-1, 1]:
            s.brick("Rock pier", [a * 1.499, b * 1.499, 5.968], [0.682, 0.693, 9.041], c, CUT)
            s.flame([a * 1.08, b * 1.036, 1.51])
    # Carved tuff faces. Keep the central walk level and the upper rim open.
    for side in [-1, 1]:
        for k in [0, 1]:
            low, high = (11.0, 11.5) if not k else (11.5, 11.0)
            u, v = np.meshgrid(lin(-high, high, 135), lin(-0.032, 11.998, 87))
            p = side * (
                low
                - 0.192
                + 0.031 * sin(u * 2.18 + v * 1.104)
                + 0.045 * cos(1.916 * u + 0.417 * v)
                + s.r.normal(0, 0.023, u.shape)
            )
            xyz0 = xyz(p, u, v) if not k else xyz(u, p, v)
            tint = (
                0.72
                + 0.075 * sin(4 * v + 0.28 * u)
                + 0.057 * cos(7 * v + 0.5 * sin(2.7 * u))
                + 0.086 * sin(0.403 * u - 0.749 * v)
                + s.r.normal(0, 0.057, v.shape)
            )
            s.grid("Cut face", LEDGE, xyz0, u, v, c * tint[..., None])
    altar(s, [0, 3.126, 1.506])
    s.people = [-2.08, -8.314, -0.006]
    s.stands = [[1.23, -8.23, 90], [0, -2.8, 90], [3.46, -0.43, 180]]
    s.cams = [
        ([9.325, -10.159, 14.526], [0, 0, 6.615], 21, 0),
        ([0.031, -4.88, 3.13], [0, 2.7, 3.9], 23, 3),
        ([17.13, -21.04, 36.22], [0, 0, 6.553], 24, 2),
        ([-6.12, -5.5, 17], [0, 0, 10.64], 30, 0),
    ]


def cone(s):
    w, d = 5.969, 7.4676
    c = V([0.726, 0.257, 0.138])
    s.hue = c
    s.base("Podium", w + 0.33, d + 0.34)
    a = 3.552
    cross_plan(s, w, d, a, 4.16, c)
    for m in [-1, 1]:
        truss(s, 0, m * (d + a) * 0.25, 4.235, a + 0.28, (d - a) * 0.5, 0.982, POT)
        for sign in [-1, 1]:
            u = unit(V([0, sign * a * 0.5, -0.982]))
            p = V([m * (w + a) * 0.25, sign * a * 0.25, 4.775])
            s.brick(
                "Tile gable",
                p,
                [(w - a) / 2 + 0.25, 2.255, 0.16],
                POT,
                CLAY,
                axes=V([X, u, np.cross(X, u)]),
            )
        x, b = np.meshgrid(lin(-1, 1, 29), [0.0, 1.0])
        s.grid("Gable", CUT, xyz(m * w / 2, x * a * 0.5, 4.19 + 0.982 * b * (1.001 - abs(x))), x, b, c)
    # Octagonal drum and hollow tapering underside of the cupola.
    for j in range(8):
        t = j * pi / 4
        dxy = V([sin(t), cos(t), 0])
        u = V([cos(t), -sin(t), 0])
        for sign in [-1, 1]:
            s.brick("Drum", dxy * 1.641 + sign * u * 0.431 + 5.646 * Z, [0.542, 0.322, 2.861], c, CUT, -t)
        for h, height in [(4.949, 1.418), (6.861, 0.438)]:
            s.brick("Drum", dxy * 1.641 + h * Z, [0.42, 0.322, height], c, CUT, -t)
        for k in range(7):
            s.brick(
                "Dentil",
                dxy * 1.831 + u * (k - 3) * 0.211 + 6.944 * Z,
                [0.128, 0.146, 0.172],
                MILK * 0.766,
                CUT,
                -t,
            )
    s.profile(
        "Cupola",
        [0, 0, 0],
        [(1.97, 7.047), (2.057, 7.144), (0.096, 9.92), (0.008, 9.949)],
        POT,
        CLAY,
        8,
        offset=pi / 8,
    )
    for t in lin(0, 2 * pi, 8)[:-1] + pi / 8:
        s.bar("Tile seam", [2.055 * sin(t), 2.055 * cos(t), 7.146], [0, 0, 9.988], 0.058, BRICK, CLAY)
    for i in range(1, 16):
        z = 7.144 + i * 0.161
        r = 2.067 - (z - 7.144) * 0.701
        s.profile(
            "Tile edge",
            [0, 0, 0],
            [(r + 0.017, z), (r - 0.016, z + 0.037)],
            BRICK * 0.69,
            CLAY,
            8,
            offset=pi / 8,
        )
    s.brick("Crown", [0, 0, 10.22], [0.065, 0.066, 0.713], dark)
    s.brick("Crown", [0, 0, 10.298], [0.471, 0.066, 0.068], dark)
    altar(s, [0, 2.365, 0])
    for m in [-1, 1]:
        s.flame([m * 1.128, 0.261, 0])
    stone_cross(s, [3.78, -2.032, 0])
    s.people = [-2.071, -4.732, -0.006]
    s.stands = [[1.93, -5, 90], [0.23, -2.28, 90], [-0.5, 1, 0]]
    s.cams = [
        ([11.7, -19.317, 5.521], [0, 0, 4.489], 32, 2),
        ([-0.228, -2.88, 1.51], [0, 1.27, 1.89], 24, 3),
        ([-16, -32, 10.704], [0, 0, 4.37], 39, 0),
        ([4.07, -5.578, 1.68], [3.78, -2.2, 1.475], 30, 2),
    ]


def field(s):
    s.base("Threshold", 5.038, 3.242)
    c = V([0.529, 0.456, 0.409])
    s.brick("Monolith", [0, 0, 11.58], [2.446, 1.168, 23.16], c, CUT)
    x, t = np.meshgrid(lin(-1, 1, 48), [0, 1])
    for side in [-1, 1]:
        s.grid(
            "Rounded head",
            CUT,
            xyz(x * 1.224, side * 0.586, 23.159 + 0.841 * np.sqrt(1.0001 - x * x) * t),
            x,
            t,
            c,
        )
    s.grid("Crest", CUT, xyz(x * 1.224, (t - 0.5) * 1.17, 23.16 + 0.84 * np.sqrt(1.0001 - x * x)), x, t, c)
    for j in range(9):
        z = 2.98 + j * 2.314
        for y in [-1, 1]:
            s.brick("Floor line", [0, 0.595 * y, z - 0.368], [2.458, 0.161, 0.218], stone * 0.794, CUT)
            for x in [-0.552, 0.552]:
                s.brick("False window", [x, y * 0.595, z + 0.564], [0.732, 0.081, 1.257], dark * 0.69, CUT)
                for a in [-1, 1]:
                    s.brick(
                        "Crossbar", [x + a * 0.309, y * 0.691, z + 0.564], [0.107, 0.158, 1.286], c, CUT
                    )
                    s.brick("Crossbar", [x, y * 0.69, z + 0.569 + 0.491 * a], [0.941, 0.151, 0.116], c, CUT)
                s.brick("Mullion", [x, 0.671 * y, z + 0.567], [0.066, 0.126, 1.231], c, CUT)
        for side in [-1, 1]:
            x = 1.247 * side
            s.brick("Side band", [x, 0, z - 0.368], [0.119, 1.263, 0.217], stone * 0.76, CUT)
            s.brick("Side recess", [x, 0, z + 0.564], [0.077, 0.709, 1.257], dark * 0.69, CUT)
            for sign in [-1, 1]:
                s.brick(
                    "Side trim",
                    [x + side * 0.064, sign * 0.322, z + 0.564],
                    [0.129, 0.106, 1.287],
                    c,
                    CUT,
                )
                s.brick(
                    "Side trim",
                    [x + side * 0.064, 0, z + 0.564 + sign * 0.491],
                    [0.128, 0.913, 0.119],
                    c,
                    CUT,
                )
            s.brick("Side mullion", [x + side * 0.053, 0, z + 0.564], [0.108, 0.068, 1.231], c, CUT)
    for side in [-1, 1]:
        s.brick("False door", [0, side * 0.619, 1.292], [1.381, 0.083, 2.574], dark, CUT)
        for sign in [-1, 1]:
            s.brick("Jamb", [sign * 0.602, side * 0.714, 1.14], [0.139, 0.168, 2.281], c, CUT)
            for z in [0.111, 2.171]:
                s.brick("Beam end", [sign * 0.462, side * 0.798, z], [0.178, 0.22, 0.178], c * 0.8, CUT)
        for z in [0.111, 2.172]:
            s.brick("Door frame", [0, side * 0.706, z], [1.624, 0.193, 0.173], c, CUT)
    for j in range(15):
        x, y = s.r.uniform([-22, 5], [25, 21])
        h = s.r.uniform(2.346, 9.734)
        s.brick("Uncarved markers", [x, y, h * 0.5], [0.882, 0.41, h], c, CUT, j)
    # A separate masonry chamber, looking toward the marker.
    for x in [-1.833, 1.833]:
        s.wall("Chamber", -13, -7.551, x, 0, 2.692, 0.554, c, side=True)
    s.wall("Chamber", -2.145, 2.145, -7.812, 0, 2.671, 0.539, c, [opening(0, 1.389, 2.25)])
    s.wall("Chamber", -2.145, 2.145, -13.086, 0, 2.69, 0.54, c)
    s.brick("Roof", [0, -10.349, 2.856], [4.32, 5.973, 0.371], c, CUT)
    s.flame([0.823, -8.71, 0], 0.895)
    s.people = [1.87, -2.481, -0.006]
    s.stands = [[-2.42, -3.87, 90], [0.28, -11.536, 90]]
    s.cams = [
        ([17.45, -39.8, 7.04], [0, 0, 11.281], 31, 2),
        ([-0.282, -12.12, 1.39], [0.221, -8.1, 1.238], 23, 3),
        ([-38, -53, 17], [0, 1, 10.29], 32, 0),
        ([1.325, -4.282, 5.837], [0, 0, 5.692], 39, 2),
    ]
