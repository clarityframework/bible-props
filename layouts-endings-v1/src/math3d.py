from models import *


def points(item, each=1):
    return np.concatenate([v[::each, :3] for v, f, t in expand(item)])


def frame(c):
    f = unit(V(c["look"]) - c["eye"])
    r = unit(np.cross(f, Z))
    u = np.cross(r, f)
    return f, r, u


def project(c, p):
    q = V(p) - c["eye"]
    f, r, u = frame(c)
    s = c["lens_mm"] / 36 / (q @ f)
    return np.stack([0.5 + (q @ r) * s, 0.5 - (q @ u) * s * 16 / 9], -1)


def floor_at(c, x, y, z):
    f, r, u = frame(c)
    d = f + (r * (x - 0.5) + u * (0.5 - y) * 9 / 16) * 36 / c["lens_mm"]
    return V(c["eye"]) + d * (z - c["eye"][2]) / d[2]


def base_plane(o):
    ax = yaw(o["yaw_deg"])[:2, :2]
    return (V([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * 0.5 * o["size_m"][:2]) @ ax + o["base_m"][:2]


def space(a, b):
    x, y = base_plane(a), base_plane(b)
    u = np.vstack([yaw(o["yaw_deg"])[:2, :2] for o in (a, b)]).T
    f, g = x @ u, y @ u
    return max((f.min(0) - g.max(0)).max(), (g.min(0) - f.max(0)).max())


def aim(focus, lens, elev, az, offset, span):
    a, t = np.deg2rad([az, elev])
    f = V([sin(a) * cos(t), cos(a) * cos(t), -sin(t)])
    r = unit(np.cross(f, Z))
    u = np.cross(r, f)
    c = dict(lens_mm=lens, pitch_deg=elev, azimuth_deg=az)
    lo = focus.min(0)
    hi = focus.max(0)
    center = (lo + hi) * 0.5
    scale = np.linalg.norm(hi - lo) * 1.6
    y = 0.50 - 0.25 * offset
    for _ in range(13):
        eye = center - f * scale * lens / 36
        c.update(eye=eye, look=center, direction=f, eye_height_m=eye[2])
        q = project(c, focus)
        width, height = np.ptp(q, 0)
        mx, my = q.min(0) + np.ptp(q, 0) / 2
        center = center + r * (mx - 0.5 - offset) * scale - u * (my - y) * scale * 9 / 16
        scale *= np.clip(max(width / (0.93 - 2 * abs(offset)), height / 0.804) / span, 0.68, 1.53)
    return c, scale
