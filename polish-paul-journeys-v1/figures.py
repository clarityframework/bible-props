"""Posed, clothed figures. Local front +Y, right +X. Skeleton landmarks follow the mesh."""

import itertools

import numpy as np
from numpy import cos, pi, sin
from scipy.spatial.transform import Rotation

from interlock import relation
from mesh import A, Form, X, Y, Z, frame, strip, support, transform, unit, yaw

dyed = [
    [0.59, 0.438, 0.239],
    [0.283, 0.064, 0.035],
    [0.086, 0.139, 0.134],
    [0.16, 0.106, 0.061],
    [0.454, 0.285, 0.158],
    [0.271, 0.226, 0.182],
    [0.38, 0.147, 0.054],
    [0.56, 0.489, 0.335],
]
leather = A([0.091, 0.046, 0.019])


def solve_elbow(a, b, pole):
    d = b - a
    l = np.linalg.norm(d)
    n = d / l
    h = min(0.31, max(0.27, l * 0.52))
    u = (l * l + h * h - (h * 0.935) ** 2) / (2 * l)
    return a + n * u + np.sqrt(max(h * h - u * u, 0.0001)) * unit(pole - n * (n @ pole))


def limb(m, a, b, radii, c, n=12, flute=0):
    t = np.arange(n) * 2 * pi / n
    e = frame(b - a)
    radial = np.stack([cos(t), sin(t)], 1) @ e[:, :2].T
    rows = []
    for u, r in radii:
        rows.append(
            a + u * (b - a) + radial * (r + flute * sin(7 * t + u * 1.44))[:, None]
        )
    m.rings(A(rows), c)


def hand(m, j, w, e, s, c, open_):
    D = unit(w - e)
    side = unit(np.cross(D, X))
    if open_:
        side = unit(np.cross(D, Z + 0.1 * X))
    down = unit(np.cross(side, D)) * (-s)
    m.oval(
        w + D * 0.042,
        [0.041, 0.021, 0.061],
        c,
        10,
        6,
        np.stack([side, np.cross(D, side), D], 1),
    )
    for i, n in enumerate(["index", "middle", "ring", "pinky"]):
        length = [0.074, 0.082, 0.076, 0.062][i]
        pt = w + D * 0.08 + side * (1.5 - i) * 0.018
        for k in range(4):
            j[n + str(k + 1)] = pt
            if k == 3:
                break
            q = (k + 0.4) * (0.115 if open_ else 0.36)
            end = pt + length * [0.44, 0.33, 0.23][k] * (
                D * cos(q) + down * sin(q) + side * (1.5 - i) * 0.068
            )
            m.rod(pt - 0.0015 * D, end, 0.0093 - 0.00095 * k, c, 7, 0.0085 - 0.001 * k)
            pt = end
    m.rod(
        w + D * 0.031 + side * 0.024,
        w + D * 0.081 + side * 0.049 + down * 0.013,
        0.015,
        c,
        8,
        0.011,
    )


def portrait(seed, skin, bend, turn, beard):
    rng = np.random.default_rng(seed + 18)
    m = Form("head")
    hair = (
        A([0.039, 0.022, 0.012]) * (1 + seed % 4 * 0.4)
        if seed % 5
        else A([0.245, 0.216, 0.174])
    )
    t = np.arange(24) * pi / 12
    rings = []
    for z, w, d, y in [
        (-0.097, 0.042, 0.043, 0.046),
        (-0.083, 0.068, 0.077, 0.024),
        (-0.035, 0.081, 0.087, 0.013),
        (0.012, 0.085, 0.099, 0.002),
        (0.052, 0.083, 0.096, -0.001),
        (0.087, 0.067, 0.073, -0.008),
        (0.112, 0.034, 0.041, -0.017),
        (0.119, 0.008, 0.011, -0.018),
    ]:
        rings.append(np.stack([w * cos(t), y + d * sin(t), 0 * t + z], 1))
    m.rings(A(rings), skin)
    m.oval([0, 0.095, -0.019], [0.014, 0.024, 0.032], skin * 0.94)
    m.oval([0, 0.098, -0.063], [0.028, 0.006, 0.0045], skin * 0.38)
    for s in [-1, 1]:
        m.oval([0.082 * s, -0.011, -0.016], [0.014, 0.021, 0.033], skin * 0.93)
        m.oval([0.034 * s, 0.090, 0.0], [0.018, 0.0035, 0.0038], skin * 0.16, 9, 5)
        m.oval([0.033 * s, 0.092, 0.014], [0.025, 0.005, 0.005], hair, 9, 5)
        m.oval([0.033 * s, 0.087, 0.021], [0.032, 0.011, 0.008], skin, 9, 5)
    m.oval([0, -0.015, 0.045], [0.092, 0.104, 0.093], hair, 18, 9)
    for i in range(33):
        a = 2 * pi * i / 33
        z = 0.018 + 0.05 * sin(a) + rng.uniform(-0.013, 0.013)
        m.oval(
            [0.081 * cos(a), 0.087 * sin(a) - 0.016, z],
            [0.018, 0.019, 0.029 + rng.random() * 0.024],
            hair * rng.uniform(0.72, 1.25),
            7,
            5,
        )
    if beard:
        for a in np.linspace(-1.49, 1.49, 20):
            m.oval(
                [0.069 * sin(a), 0.087 * cos(a) + 0.011, -0.08 + 0.037 * abs(sin(a))],
                [0.015, 0.015, rng.uniform(0.031, 0.051)],
                hair * rng.uniform(0.72, 1.31),
                7,
                5,
            )
        m.oval([0, 0.104, -0.052], [0.037, 0.008, 0.011], hair)
    R = yaw(turn) @ Rotation.from_euler("x", bend, degrees=True).as_matrix()
    for v in m.v:
        v[:, :3] = v[:, :3] @ R.T
        v[:, 3:6] = v[:, 3:6] @ R.T
    return m


def figure(
    scene,
    ground,
    x,
    y,
    angle,
    seed,
    pose="stand",
    scale=1,
    step=0.045,
    turn=0,
    nod=0,
    z=0,
    animate=False,
):
    idx = len(scene.people)
    root = f"p{idx:02}"
    rot = yaw(angle)
    body = Form("skin")
    cloth = Form("tunic")
    shoe = Form("sandal")
    skin = A([0.373, 0.186, 0.091]) * (0.82 + seed % 4 * 0.079)
    dye = A(dyed[seed % 8])
    seat = pose == "write"
    base = A([x, y, z], float)

    def world(q):
        return rot @ (q * scale) + base

    def joint(name, p):
        scene.joints[root + "_" + name] = world(p)

    lean = {"write": 0.21, "warm": 0.117, "load": 0.069, "wind": 0.123}.get(pose, 0.033)
    drop = 0.351 if seat else max(0, step**2 * 0.48)
    hj = 0.884 - drop
    cz = 1.376 - drop
    h = Z * hj
    scene.joints["Hips_" + root] = world(h)
    for s, side in ((-1, "left"), (1, "right")):
        keys = {}
        hip = h + s * X * 0.092
        ty = 0.356 if seat else step * s
        ankle = A([s * 0.108, ty, 0.079])
        px, py = world(ankle)[:2]
        top = support(ground, px, py, z - 0.091, z + 0.092)
        ankle[2] += (top - z) / scale
        # Seat the entire curved sole on the tallest point under its footprint.
        sole = Form()
        sole.oval(
            ankle - 0.067 * Z + 0.042 * Y, [0.055, 0.137, 0.0120032], leather, 14, 6
        )
        trial = transform(sole.part("trial"), rot, base, scale)
        delta = relation(ground, trial, top, 0.014)[0]
        if abs(delta) > 0.01:
            raise ValueError((root, side, delta))
        ankle[2] += delta / scale
        toe = ankle + Y * 0.152 - Z * 0.052
        k = A([s * 0.11, 0.405, 0.504]) if seat else 0.5 * (ankle + hip) + Y * 0.032
        keys.update(hip=hip, knee=k, ankle=ankle, toe=toe)
        limb(
            body,
            ankle,
            k,
            [(0, 0.034), (0.16, 0.038), (0.48, 0.054), (0.72, 0.062), (1.06, 0.049)],
            skin,
        )
        if not seat:
            limb(
                body,
                k,
                k * 0.53 + hip * 0.47,
                [(-0.06, 0.048), (0.11, 0.055), (0.64, 0.077), (1, 0.087)],
                skin,
            )
        ref = ankle - 0.079 * Z
        foot = ref + Y * 0.042
        shoe.oval(foot + 0.012 * Z, [0.055, 0.137, 0.0120032], leather, 14, 6)
        body.oval(foot + 0.047 * Z, [0.052, 0.127, 0.034], skin)
        for t in [0.016, 0.091]:
            shoe.oval(
                foot + t * Y + Z * (0.05 if t < 0.05 else 0.039),
                [0.055, 0.014, 0.037],
                leather,
                12,
                6,
            )
        scene.feet.append((root, side, world(ref).tolist(), top))
        a = A([s * 0.177, lean, cz])
        b = A(
            [
                s * (0.263 + 0.012 * sin(seed)),
                0.043 - 1.1 * step * s + 0.034 * cos(seed),
                0.852 - drop,
            ]
        )
        if pose == "stand" and seed % 3 == 0 and s == 1:
            b = A([0.14, 0.259, 1.09])
        if pose == "stand" and seed % 4 == 1 and s == -1:
            b = A([-0.21, 0.207, 1.07])
        if pose == "dictate":
            b = A([0.173, 0.49, 1.29]) if s == 1 else A([-0.201, 0.331, 1.122])
        if pose == "signal":
            b = A([0.266, 0.366, 1.651]) if s == 1 else A([-0.265, 0.269, 0.952])
        if pose == "speak" and s == 1:
            b = A([0.274, 0.473, 1.401])
        if pose == "speak" and s == -1:
            b = A([-0.265, 0.326, 1.046])
        if pose in ["load", "warm"]:
            b = A([s * 0.166, 0.53, 1.018 if pose == "load" else 1.116])
        if pose == "warm":
            b[2] += 0.045 * s * sin(1.75 * seed) - 0.09 * (seed % 2)
            b[1] += 0.062 * cos(seed + s)
        if pose == "wind":
            b = A([s * 0.339, 0.411, 1.26 + s * 0.144])
        if pose == "write":
            b = A([s * 0.161, 0.616 if s == 1 else 0.525, 0.879])
        if pose == "walk":
            b[1] += lean
        e = solve_elbow(
            a,
            b,
            X * s * 1.25 - Y * 0.418 + Z * 0.193
            if seat
            else X * s * 0.41 - Y * 0.61 - Z,
        )
        keys.update(arm=a, elbow=e, hand=b)
        end = a + 0.78 * (e - a)
        limb(
            cloth,
            a,
            end,
            [
                (-0.27, 0.047),
                (-0.06, 0.092),
                (0.18, 0.095),
                (0.63, 0.092),
                (0.94, 0.101),
                (1, 0.103),
            ],
            dye,
            28,
            0.006,
        )
        limb(
            body,
            a * 0.37 + e * 0.63,
            e,
            [(0, 0.056), (0.83, 0.048), (1.18, 0.043)],
            skin,
        )
        swing = animate and pose == "speak" and s == 1
        fore = Form("skin") if swing else body
        limb(
            fore,
            e,
            b,
            [(-0.08, 0.046), (0.24, 0.05), (0.64, 0.039), (1.07, 0.026)],
            skin,
        )
        hand(
            fore,
            keys,
            b,
            e,
            s,
            skin,
            pose in ["warm", "speak", "wind", "dictate", "signal"],
        )
        if swing:
            scene.put(root + "_gesture", fore, base, angle, scale)
            scene.animate(
                root + "_gesture",
                world(e),
                lambda t: 18 * sin(pi * t / 5) ** 2 - 7 * sin(pi * t * 4 / 5),
                "x",
            )
        for n, p in keys.items():
            joint(side + "_" + n, p)
    # Woven hem, belt and asymmetric pleats
    t = np.arange(56) * pi / 28
    hem = 0.218 if seed in (7, 10) and pose == "stand" else 0.513 + (seed % 3) * 0.037
    profile = [
        (hem, 0.242, 0.204 + abs(step) * 0.55, 0),
        (0.745, 0.211, 0.183, 0),
        (0.938, 0.178, 0.144, 0),
    ]
    if seat:
        profile = [
            (0.464, 0.127, 0.123, 0.031),
            (0.502, 0.198, 0.279, 0.151),
            (0.559, 0.213, 0.302, 0.174),
            (0.626, 0.201, 0.268, 0.166),
            (0.67, 0.174, 0.134, 0.046),
        ]
    profile.extend(
        [
            (1.007 - drop, 0.163, 0.129, 0.10 * lean),
            (1.062 - drop, 0.153, 0.121, 0.22 * lean),
            (1.08 - drop, 0.179, 0.153, 0.31 * lean),
            (1.193 - drop, 0.176, 0.131, 0.5 * lean),
            (cz - 0.11, 0.194, 0.141, 0.84 * lean),
            (cz, 0.201, 0.113, lean),
            (cz + 0.036, 0.17, 0.113, lean),
            (cz + 0.078, 0.085, 0.081, lean),
        ]
    )

    def tube(profile, amp, color):
        rows = []
        colors = []
        for i, (z0, w, d, y0) in enumerate(profile):
            a = t + z0 * 0.36
            f = amp * (
                sin(13 * a + seed)
                + 0.6 * sin(21 * t - 3 * z0)
                + 0.48 * sin(7 * a + 4 * z0)
            )
            zz = z0 + amp * 1.1 * sin(4 * t + seed + z0)
            if seat and i == 0 and z0 < 0.5:
                zz[:] = z0
                f[:] = 0.0
            rows.append(np.stack([(w + f) * cos(t), (d + f) * sin(t) + y0, zz], 1))
            colors.append(color * (1 + 10 * f[:, None]))
        cloth.rings(A(rows), A(colors))

    tube(profile, 0.009, dye)
    tube(
        [
            (1.012 - drop, 0.179, 0.148, 0.154 * lean),
            (1.048 - drop, 0.174, 0.144, 0.19 * lean),
        ],
        0.001,
        leather,
    )
    if (pose in ["speak", "warm", "dictate"] or seed % 3 == 0) and pose not in [
        "write",
        "load",
        "wind",
    ]:
        wool = A(dyed[(seed + 4) % len(dyed)])
        cape = Form("cloak")
        u = np.linspace(-1, 1, 35)
        rows = []
        colors = []
        wind = 1 if pose != "walk" else 1.86
        for tt in np.linspace(0, 1, 25):
            width = 0.201 + 0.044 * tt + 0.013 * sin(8 * tt)
            ax = u * width + 0.019 * tt * sin(2 * tt + seed)
            fold = (
                0.012 * sin(21 * u - 3 * tt)
                + 0.009 * cos(9 * u + 5 * tt)
                + 0.005 * sin(32 * u + tt * 3)
            ) * (0.64 + tt)
            ay = (
                lean
                - 0.027
                - 0.187 * (1 - (1 - tt) ** 11)
                - lean * tt
                - 0.064 * wind * tt**2
                + fold
                + 0.062 * u**4
            )
            az = (
                cz
                + 0.074
                - (0.67 + 0.08 * sin(seed)) * tt
                + 0.04 * tt * sin(6 * u + seed)
                + 0.094 * tt * u
                - 0.087 * u**2 * (1 - tt)
                + 0.011 * cos(16 * u) * (1 - tt)
            )
            rows.append(np.stack([ax, ay, az], 1))
            band = 0.28 if tt > 0.91 and tt < 0.966 else 1.0
            colors.append(wool * band * (1 - 7 * fold[:, None]))
        cape.add(A(rows), strip(25, len(u), False), A(colors))
        scene.put(root + "_cloak", cape, base, angle, scale)
    if pose == "walk" and seed == 1:
        carry = Form("belt")
        for i in range(2):
            start = A([-0.134, 0.02, 1.396])
            end = A([0.185, 0.03, 0.914])
            curve = np.linspace(0, 1, 29)
            path = start + (end - start) * curve[:, None]
            path[:, 1] = lean + (-1) ** i * (0.106 + 0.057 * sin(curve * 2.37))
            path[:, 2] += 0.04 * (1 - curve)
            for a, b in itertools.pairwise(path):
                carry.rod(a, b, 0.016, leather, 9)
        carry.oval([0.142, -0.168, 0.884], [0.129, 0.065, 0.124], leather * 1.23, 16, 7)
        carry.oval([0.142, -0.213, 0.919], [0.12, 0.024, 0.072], leather * 0.89, 16, 7)
        carry.oval(
            [0.141, -0.239, 0.895], [0.011, 0.004, 0.012], [0.378, 0.213, 0.048], 9, 6
        )
        scene.put(root + "_belt", carry, base, angle, scale)
    chin = A([0, lean + 0.026, 1.562 - drop])
    neck = chin - Z * 0.09
    limb(body, neck - 0.085 * Z, chin, [(0, 0.079), (0.67, 0.06), (1, 0.067)], skin)
    head = portrait(seed, skin, -27 if seat else nod, turn, seed % 3 != 1)
    for v in head.v:
        v[:, :3] += chin
    for lab, form in [
        ("skin", body),
        ("tunic", cloth),
        ("sandal", shoe),
        ("head", head),
    ]:
        scene.put(root + "_" + lab, form, base, angle, scale)
    if animate:
        scene.animate(
            root + "_head",
            world(neck),
            lambda t: (
                (16 if pose == "speak" else 11)
                * sin(2 * pi * t / 5)
                * (0.68 + 0.32 * sin(3 * pi * t / 5 + seed))
            ),
            "z",
        )
    scene.people.append(
        {
            "id": root,
            "at": base.tolist(),
            "yaw_deg": angle,
            "scale": scale,
            "pose": pose,
            "step": step,
            "turn": turn,
            "nod": nod,
            "seed": seed,
        }
    )
    return root
