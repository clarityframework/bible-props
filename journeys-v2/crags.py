"""Layered outcrops. The wall is one fractured surface with bedding and cross joints."""

import numpy as np
from mesh import V, faces, normals, Z, rz, smooth
from stone import hull_faces
from tread import profile, perpendicular


def cliff(s):
    rng = np.random.default_rng(s.seed * 313 + 529)
    w = s.land
    # More samples near the viewer. Gouges follow the discontinuities in each bed.
    ys = np.r_[np.arange(-8, 28, 0.091), np.arange(28, 56, 0.153), np.arange(56, 113, 0.321)]
    H = V(
        [
            0.63,
            1.184,
            0.28,
            0.788,
            0.446,
            1.637,
            0.219,
            0.502,
            0.896,
            0.34,
            1.242,
            0.488,
            1.421,
            0.214,
            1.92,
            0.71,
            0.45,
            1.17,
            1.4,
            1.32,
            1.68,
        ]
    )
    beds = np.r_[0, np.cumsum(H)]
    z, b = np.meshgrid(ys, np.arange(len(H) * 6), indexing="xy")
    i = b // 6
    f = V([0.0, 0.07, 0.15, 0.66, 0.855, 0.973])[b % 6]
    band = beds[i] + f * H[i]
    dy = z + 0.116 * band + 0.162 * np.sin(band * 1.66 + z * 0.48)
    across = w.n(dy, band, 1.54, 3)
    micro = w.n(dy, band, 0.155, 14)
    # Independent slips break the long horizontal lines.
    strata = (
        band
        - 1.076
        + 0.22 * np.sin(0.603 * z + 0.23)
        + 0.195 * np.sin(0.258 * z + 0.131 * band)
        + 0.237 * w.n(z, band, 5.6, 91)
    )
    strata += 0.057 * micro + 0.048 * across + 0.086 * w.n(z, band, 0.643, 46)
    g = smooth(-0.2, 0.16, np.sin(dy * 0.177 + band * 0.052) + 0.135 * np.cos(dy * 0.881))
    strata += g * 0.368
    high = np.maximum(z - 24, 0) * 0.124 + (0.95 * np.sin(0.167 * z)) * smooth(24, 39, z)
    height = high + strata
    joints = dy * 0.294 + 0.137 * w.n(dy, band, 3.23, 13) + 0.09 * np.sin(0.67 * dy + 2.63)
    fissure = (1 - smooth(0, 0.094, abs(joints - np.round(joints)))) ** 1.4
    secondary = (1 - smooth(0.0, 0.127, abs(np.sin(dy * 2.186 + 0.584 * band)))) * smooth(
        0.1, 0.65, across
    )
    recess = V([0.262, 0.139, 0.036, 0.012, 0.049, 0.168])[b % 6]
    emergence = rng.uniform(-0.442, 0.264, len(H))[i]
    rock = (
        3.415
        + 0.736 * np.cos(z * 0.431)
        + 0.644 * np.sin(0.241 * z + 1.96)
        + 0.446 * w.n(z, band, 5.6, 97)
    )
    rock += 0.192 * band + 0.201 * across + 0.089 * micro + 0.091 * w.n(dy, band, 0.674, 33)
    rock += recess + emergence + 0.456 * fissure + 0.192 * secondary + 0.023 * H[i]
    rock += 0.857 * smooth(0.4, 0.94, np.sin(0.295 * dy + 0.11 * band)) + 0.88 * smooth(
        1, 7, band
    ) * np.cos(0.283 * z)
    rock = np.maximum(1.92 + 0.086 * np.cos(3.37 * z), rock)
    # The ridge turns into a scree-filled terrace, then returns into the ground.
    peak = (
        7.88 + 2.815 * np.sin(0.247 * z + 0.55) + 1.3 * w.n(dy, band, 14, 66) + 0.946 * np.sin(0.65 * z)
    )
    rock += smooth(peak, peak + 2.715, band) * np.maximum(0, band - peak) * 1.941
    x = s.axis(z) + rock
    Htop = height[-1]
    points = np.stack([x, z, height], -1)
    points = np.concatenate([points, points[-1:] - V([0, 0, 54.0])])
    # Keep opening normals toward the lane.
    pts = points.reshape(-1, 3)
    tris = faces(*points.shape[:2])[:, ::-1]
    s.node = "bedded-limestone"
    s.add(pts, tris, "scarp")
    tone = (
        1
        + rng.uniform(-0.119, 0.052, len(H))[i]
        + 0.042 * micro
        + 0.032 * across
        + 0.034 * w.n(dy, band, 0.611, 77)
    )
    shade = rng.uniform(0.0, 1.0, len(H))[i]
    stone = np.stack([0.96 + 0.079 * shade, 0.984 + 0.031 * shade, 1.034 - 0.092 * shade], axis=2)
    s.parts[-1].rgb = np.vstack([stone, stone[-1:]]).reshape(-1, 3) * (
        1 + s.red * V([0.0, -0.31, -0.489])
    )
    s.parts[-1].tint = np.vstack([tone, tone[-1:]]).ravel()
    s.node = "scree"
    s.burial = []
    sites = []
    for _ in range(1480):
        y = rng.uniform(-6, 74)
        right = rng.random() > 0.32
        rad = 0.019 + 0.423 * rng.random() ** 3.92
        w0 = profile(s, y)[0]
        low = max(0.697, w0 * 0.5 * perpendicular(s, y)) + 0.04 + rad
        top = (2.91 if right else 2.66) - 0.38 * rad
        if top <= low:
            continue
        x = s.axis(y) + (1 if right else -1) * rng.uniform(low, top)
        if any((x - a) ** 2 + (y - b) ** 2 < (0.92 * (rad + c)) ** 2 for a, b, c in sites):
            continue
        sites.append((x, y, rad))
        mat = rng.choice(["calcarenite", "shale", "calcarenite", "tuff", "flint"])
        stone_block(s, x, y, rad, mat, rng, True)
    assert len(s.burial) > 300


def stone_block(s, x, y, r, material, rng, log=False):
    """Place an angular clast a controlled fraction below the actual triangle height."""
    m = int(rng.integers(5, 9))
    ang = np.arange(m) * np.pi * 2 / m + rng.uniform(-0.144, 0.144, m)
    extent = rng.uniform(0.69, 1.1, m)
    foot = np.column_stack(
        [
            extent * np.cos(ang),
            extent * np.sin(ang) * rng.uniform(0.54, 0.891),
            rng.uniform(0.0, 0.154, m),
        ]
    )
    mid = foot * V([1.07, 0.99, 1]) + V([0.034, 0.017, 0.29])
    crown = foot * rng.uniform(0.412, 0.867) + V([0.092, -0.061, rng.uniform(0.559, 1.011)])
    cloud = np.vstack([foot, mid, crown]) @ rz(rng.uniform(-np.pi, np.pi)) * r
    cloud[:, 2] += cloud[:, 0] * rng.uniform(-0.179, 0.197)
    h = np.ptp(cloud[:, 2])
    ground = s.ground(x, y)
    floor = ground - h * rng.uniform(0.229, 0.473)
    cloud += V([x, y, floor - cloud[:, 2].min()])
    s.add(cloud, hull_faces(cloud), material)
    if log:
        item = s.parts[-1]
        item.rgb = 1 + s.red * V([0.05, -0.178, -0.283])
        low = float(item.p[:, 2].min())
        high = float(item.p[:, 2].max())
        s.burial.append((x, y, ground, low, high, (ground - low) / (high - low)))
