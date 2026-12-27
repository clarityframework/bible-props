"""Wattle, reed roof, terrain and pinnate veins on seven-lobed castor leaves."""

import numpy as np

from mesh import Form, frame
from works import (
    A,
    add,
    basalt,
    box,
    cedar,
    chalk,
    clay,
    earth,
    flax,
    grid,
    jar,
    path,
    scene,
    shot,
    tau,
    unit,
    wall,
)


def plain(x, y):
    edge = np.clip((np.hypot(x, y) - 2.467) / 8, 0, 1)
    return edge * (
        0.417 * np.sin(x / 4 + 0.33 * y)
        + 0.171 * np.cos(y * 2 + 0.42 * x)
        + 0.081 * np.sin(x * 9 + y * 2.61)
        + np.maximum(0.0, y - 14) * 0.064
    )


def leaf(f, ribs, p, axis, r, tint, seed, wilt):
    a = np.arange(98) * tau / 98
    phi = 7 * a
    b = frame(axis)
    n = b[:, 2]
    x = b[:, 0]
    y = b[:, 1]
    l = (
        0.325
        + 0.608 * (0.5 + 0.5 * np.cos(phi)) ** 1.35
        + 0.044 * np.cos(49 * a)
        + 0.073 * np.sin(a * 2 + seed)
    )
    u = np.linspace(0.004, 1, 6)[:, None]
    w = l[None] * r * u
    curl = 0.15 * r * np.sin(phi) * u + 0.106 * r * u * np.cos(3 * a + seed)
    if wilt:
        curl += 0.57 * r * u**2 * np.sin(a * 4 + seed)
    v = (
        p
        + w[:, :, None] * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y)
        + curl[:, :, None] * n
    )
    v[:, :, 2] -= u**2 * r * (0.69 if wilt else 0.208)
    v[:, :, 1] += u**2 * r * (0.485 if wilt else 0.072)
    col = tint[None, None, :] * (
        0.89 + 0.13 * np.cos(phi)[None, :, None] + 0.148 * u[:, :, None]
    )
    grid(f, np.concatenate([v, v[:, 0:1]], 1), np.concatenate([col, col[:, 0:1]], 1))
    for j in range(0, 98, 14):
        k = v[:, j] + 0.0019 * n
        path(ribs, k, np.linspace(0.0032, 0.00051, len(k)), tint * 1.67, 4)


def castor(s, rng, wilt):
    u = rng.uniform
    stems = Form("bark")
    blades = Form("leaf", 0.681)
    veins = Form("vein")
    root = A([-1.594, -0.711, -0.063])
    top = A([-1.315, -0.782, 2.976])
    t = np.linspace(0, 1, 17)[:, None]
    stem = root + (top - root) * t + 0.081 * np.sin(9 * t) * [1.0, 0.61, 0]
    path(stems, stem, np.linspace(0.077, 0.018, len(stem)), [0.326, 0.141, 0.061], 12)
    for i in range(15):
        a = i * 2.399
        start = stem[5 + i % 11]
        extent = u(0.518, 1.083)
        end = start + extent * A([np.cos(a), np.sin(a), 0.359 + 0.266 * np.cos(a)])
        if wilt:
            end += A([0.038, 0.349, -0.389])
        b = np.linspace(0, 1, 7)[:, None]
        branch = start + b * (end - start) + np.sin(np.pi * b) * [0, 0.031, 0.107]
        path(
            stems,
            branch,
            np.linspace(0.021, 0.008, len(branch)),
            [0.34, 0.172, 0.065],
            8,
        )
        for j in range(4):
            d = a + 2.47 * j + i * 0.68
            axis = unit(A([0.76 * np.cos(d), 1.194 * np.sin(d), u(0.281, 1.241)]))
            p = branch[3 + j]
            tip = p + axis * u(0.161, 0.359)
            if wilt:
                tip += A([0.031, 0.115, -0.36])
                axis = unit(axis + [0, 0.66, -1.22])
            stems.rod(p, tip, 0.007, clay * 0.744, 6, 0.004)
            tint = u(0.629, 1.062) * A(
                [0.463, 0.26, 0.083] if wilt else [0.178, 0.329, 0.041]
            )
            leaf(
                blades,
                veins,
                tip,
                axis,
                u(0.216, 0.38) * (0.659 if wilt else 1.0),
                tint,
                u(0, tau),
                wilt,
            )
        if i % 4 == 0:
            tuft = branch[-1]
            stems.rod(tuft, tuft + [0, 0, 0.195], 0.008, clay, 7)
            for k in range(13):
                pos = tuft + [
                    0.032 * np.sin(2.39 * k),
                    0.032 * np.cos(2.39 * k),
                    0.013 * k,
                ]
                stems.oval(
                    pos, [0.026, 0.026, 0.032], clay * (0.433 if wilt else 0.86), 7, 4
                )
    add(s, "Castor-stems", stems)
    add(s, "Palmate-leaves", blades, False)
    add(s, "Veins", veins, False)


def shelter(s, rng):
    u = rng.uniform
    poles = Form("reed")
    straw = Form("reed")
    ties = Form("cord")
    bundle = Form("linen")
    jar(bundle, [0.997, -0.131, 0], 0.607, clay)
    for i in (-1, 1):
        for j in (-1, 1):
            x = i * 1.166
            y = j * 0.814 + 0.361
            path(
                poles,
                [
                    [x + 0.071 * i, y, -0.146],
                    [x - 0.058 * i, y + 0.03, 1.262],
                    [x, y, 2.473 - 0.121 * j],
                ],
                A([0.077, 0.062, 0.041]),
                cedar * u(0.69, 1.226),
                11,
            )
            for k in range(3):
                a = np.linspace(0, tau, 15)
                v = np.stack(
                    [
                        x + 0.093 * np.cos(a),
                        y + 0.083 * np.sin(a),
                        2.261 - 0.121 * j + 0.036 * k + 0.046 * np.cos(a),
                    ],
                    1,
                )
                path(ties, v, 0.014, flax)
        poles.rod(
            [1.169 * i, -0.707, 2.457], [1.169 * i, 1.498, 2.134], 0.063, cedar, 10
        )
        poles.rod(
            [-1.473, 0.372 + 0.811 * i, 2.259 - 0.12 * i],
            [1.439, 0.392 + 0.811 * i, 2.259 - 0.12 * i],
            0.078,
            cedar,
            11,
        )
    for j in range(10):
        x = -1.19 + 0.265 * j
        poles.rod([x, -0.717, 2.413], [x, 1.457, 2.102], 0.028, cedar, 8)
    for k in range(124):
        y = -0.826 + 0.0195 * k
        if u(0, 1) < 0.103:
            continue
        x = np.linspace(-1.36 - u(0, 0.192), 1.36 + u(0, 0.151), 9)
        z = 2.397 - 0.157 * y + 0.034 * np.cos(3 * x + k * 0.17) + u(-0.036, 0.041)
        path(
            straw,
            np.stack([x, y + 0.04 * np.sin(x * 4 + k), z], 1),
            u(0.011, 0.022),
            flax * u(0.613, 1.03),
            6,
        )
    for j in range(67):
        x = -1.229 + 0.037 * j
        if u(0, 1) < 0.056:
            continue
        a = u(0.015, 0.08)
        b = u(1.772, 2.267)
        path(
            straw,
            A([[x, 1.192, a], [x + 0.041, 1.215, 0.92], [x - 0.053, 1.209, b]]),
            u(0.014, 0.022),
            flax * u(0.439, 0.948),
            6,
        )
    for h in [0.376, 1.136, 1.691]:
        t = np.linspace(-1.271, 1.281, 67)
        path(
            ties,
            np.stack([t, 1.171 + 0.028 * np.cos(t * 43), h + 0.031 * np.cos(5 * t)], 1),
            0.013,
            flax,
            5,
        )
    for j in range(47):
        x = 0.881 - 0.036 * j
        poles.rod(
            [x, -0.273, 0.016], [x, 0.862, 0.016], 0.018, earth * u(0.687, 1.224), 6
        )
    add(s, "Shelter", poles)
    add(s, "Reed-screen", straw)
    add(s, "Bindings", ties)
    add(s, "Water-jar", bundle)


def outlook(wilt=False, seed=84):
    s = scene()
    rng = np.random.default_rng(seed)
    u = rng.uniform
    y, x = np.mgrid[-16:36:215j, -38:38:263j]
    f = Form("sand")
    grid(f, np.stack([x, y, plain(x, y)], 2), earth)
    add(s, "Wind-swept-earth", f)
    q = []
    box(q, [0, 24, 2.303], [53, 2.683, 4.714], earth * 0.811, 0.033)
    for j in range(-6, 6):
        h = u(4.821, 5.682)
        box(q, [j * 4.523, 23.816, h / 2], [2.155, 3.582, h], chalk * 0.645, 0.062)
        for i in [-1, 0, 1]:
            box(
                q,
                [j * 4.523 + 0.713 * i, 22.447, h + 0.247],
                [0.461, 0.627, 0.533],
                earth * 0.84,
                0.013,
            )
    for i in range(26):
        x = u(-22, 20)
        y = u(26, 36)
        h = u(4.439, 6.045)
        box(q, [x, y, h / 2], [2.145, 2.881, h], chalk * u(0.601, 0.864), 0.06)
    wall(s, "Horizon-town", q, "lime")
    rocks = Form("stone")
    for j in range(1102):
        x, y = u(-12, 12), u(-5, 11)
        r = 0.014 + u(0, 1) ** 4 * 0.186
        if abs(x) < 1.581 and abs(y) < 1.4:
            continue
        rocks.oval(
            [x, y, plain(x, y) - 0.012],
            [r, r * 0.764, r * 0.666],
            basalt * u(0.683, 2.414),
            8,
            5,
        )
    add(s, "Stony-ground", rocks)
    shelter(s, rng)
    castor(s, rng, wilt)
    if wilt:
        dust = Form("dust", 0.841)
        for j in range(1721):
            p = A([u(-4, 4), u(-4, 6), u(0.018, 1.19) ** 2])
            r = u(0.0012, 0.00443)
            dust.oval(p, [r, r * u(1, 6), r], chalk, 4, 3)
        add(s, "East-wind", dust, False)
    s.stands = [[1.812, -0.385, 164], [-0.288, -1.495, 90]]
    s.seats = [[0.115, 0.263, 0.034, -90]]
    if wilt:
        shot(
            s,
            [3.282, -6.593, 1.132],
            [-0.618, 0.098, 1.618],
            33,
            "heat",
            [0.668, -0.082, 0.961],
            "day",
            "葉がしぼみ小屋を通り抜ける砂",
        )
    else:
        shot(
            s,
            [-3.786, -7.38, 1.225],
            [-0.43, 0.014, 1.736],
            33,
            "day",
            [-0.821, -0.353, 0.729],
            "day",
            "城外の小屋と手のひら形の葉",
        )
    return s


def shade(seed=84):
    return outlook(False, seed)


def scorched(seed=84):
    return outlook(True, seed)
