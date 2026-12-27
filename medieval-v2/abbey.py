"""One working enclosure. Each export can place a different threshold at the origin."""

from mason import Scene, V, X, Y, Z, np, rz, pos, pi
from rooms import turn, room
from churches import altar, tower
from precinct import cloister

A = 9.416
WINGS = {
    "scriptorium": ([A, 0, 0], -1),
    "refectory": ([-A, -4.431, 0], 1),
    "dormitory": ([-A, 4.431, 0], 1),
    "chapel": ([0, A, 0], 0),
}


def rot(q):
    return np.rint(rz(q * pi / 2))


def chapel(s):
    w = 3.882
    d = 15.036
    h = 6.98
    s.piece("sanctuary")
    s.block([0, d / 2, -0.219], [2 * w, d, 0.212], "stone")
    s.floor(-w, w, 0, d, 0, "chalk", 0.883)
    s.piece("nave")
    s.bay(False, 0, 0, 2 * w, -0.311, h, 0.647, 0, 2.422, 1.146, arch=1, role="door")
    s.bay(False, 0, d, 2 * w, -0.311, h, 0.647, 2.4, 4.81, 1.53, arch=1, glass="plain")
    for side in [-1, 1]:
        for j in range(4):
            u = d * (j + 0.5) / 4
            s.bay(
                True,
                u,
                w * side,
                d / 4,
                -0.311,
                h,
                0.624,
                1.55,
                4.326,
                0.659,
                arch=1,
                glass="plain",
                m="stone",
            )
            s.pier(side * (w - 0.398), j * d / 4, 0, 4.397, 0.217)
            s.beam([w * side, j * d / 4, h - 0.161], [0, j * d / 4, h + 2.521], 0.153, 0.205)
            s.block([w * side, j * d / 4, 2.118], [1.113, 0.572, 4.831], "stone")
        for j in range(5):
            s.block([side * 2.516, 2.044 + j * 1.48, 0.232], [1.572, 0.43, 0.464], "oak")
    for j in range(1, 4):
        s.archway(False, 0, j * d / 4, 4.397, 3.129, 0.452, 0.314, 0.702, mat="chalk")
    s.roofline(0, -0.471, d + 0.51, h, w + 0.55, 2.718)
    s.cross(0, -0.342, h + 3.16, 0.946, "stone")
    altar(s, d - 2.2, False)
    s.piece("campanile")
    tower(s, 5.648, 4.79, 3.914, 11.224, 3.519, base=-0.312)
    s.rod([5.648, 4.79, 9.314], [5.648, 4.79, 9.447], 0.115, "brass")
    s.beam([4.963, 4.79, 10.028], [6.336, 4.79, 10.028], 0.18)
    for y in [3.236, 6.343]:
        s.beam([5.648, y, 10.026], [5.648, 4.79, 10.026], 0.154)
        s.beam([5.648, y, 10.026], [5.648, y, 11.147], 0.163)
    s.camera("inside", [1.233, 0.92, 1.48], [0, 11.629, 2.851], 83)


def move(s, p, q):
    r = rot(q)
    p = V(p)

    def mapping(v):
        return (p + r @ v).tolist()

    turn(s, 0, p, r)
    s.lights = [mapping(v) for v in s.lights]
    s.shots = {k: (mapping(c), mapping(v), f, l) for k, (c, v, f, l) in s.shots.items()}

    def shift(along, c, axis, z):
        u, v, h = mapping(pos(along, c, axis, z))
        along = bool(along ^ (q % 2))
        return along, v if along else u, u if along else v, h

    s.springs = [(tag, V(mapping(v))) for tag, v in s.springs]
    s.portals = [(tag, role, *shift(a, c, axis, z), w, h) for tag, role, a, c, axis, z, w, h in s.portals]
    stairs = []
    for n, rise, going, w, c, ax, along, *_ in s.stairs:
        a, cc, b, z = shift(along, c, ax, 0)
        sign = round(float((r @ pos(along, 0, 1, 0))[int(not a)]))
        stairs.append((n, rise, going, w, cc, b, a, sign))
    s.stairs = stairs


def monastery(s):
    root = s.root
    s.root = "cloister"
    cloister(s)
    s.camera("abbey", [-27.563, -46.964, 39.21], [-1.24, 5.391, 1.337], 55)
    s.camera("north", [7.672, 4.978, 1.612], [6.455, 12.081, 6.843], 89)
    s.camera("garth", [5.281, -5.392, 1.535], [-1.525, 2.039, 3.048], 93)
    s.routes = {}
    s.routes["gate"] = [0, -A, 0, 0]
    for key, (p, q) in WINGS.items():
        b = Scene(key, s.when, s.seed, s.age, s.rich, s.lod)
        if key == "chapel":
            chapel(b)
        else:
            room(b, True)
        for piece in b.parts:
            if not piece.node.startswith(key + "."):
                piece.node = key + "." + piece.node
        move(b, p, q)
        for tag in ("parts", "lights", "springs", "rests", "portals", "joints"):
            getattr(s, tag).extend(getattr(b, tag))
        s.routes[key] = [*p, q]
        for name, shot in b.shots.items():
            if key == root or key == "chapel" and name == "inside":
                s.shots[name if key == root else "chapel"] = shot
    s.root = root
    p, q = WINGS.get(root, ([0, 0, 0], 0))
    if q:
        move(s, -rot(-q) @ V(p), -q)
        s.routes = {k: [*(rot(-q) @ (V(v[:3]) - p)).tolist(), v[-1] - q] for k, v in s.routes.items()}

    if root == "scriptorium":
        # The new chapel occupies the old camera position. Preserve the
        # registration separately, then use the same east view for both sites.
        from details import SHOTS

        s.registration = {"outside": s.shots["outside"]}
        s.shots["outside"] = next(t[3:] for t in SHOTS if t[1] == "east")
