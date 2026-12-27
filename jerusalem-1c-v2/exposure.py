"""Measure projected soil coverage and occlusion using exported triangle IDs."""

from city import *
from parcels import walled, buildable
from verify import write
import shapely as shp


def hits(orig, dirs):
    a = np.ascontiguousarray(unit(dirs), dtype="f").reshape(-1, 3)
    p = np.ascontiguousarray(np.broadcast_to(orig, a.shape), dtype="f")
    dist = np.empty(len(p), "f")
    ids = np.empty(len(p), "i")
    lib.identify(len(a), ptr(p), ptr(a), ptr(dist), ptr(ids))
    return dist, ids


def observe(key, w=1280):
    _, _, eye, target, fov, _ = SHOTS[key]
    look = unit(V(target) - eye)
    across = unit(np.cross(look, Z))
    up = np.cross(across, look)
    xx, yy = np.meshgrid(np.arange(w) + 0.5 - w / 2, np.arange(w * 9 // 16) + 0.5 - w * 9 // 32)
    d = unit(
        (
            look + (xx[..., None] * across + yy[..., None] * up) * (2 * np.tan(np.radians(fov / 2)) / w)
        ).reshape(-1, 3)
    )
    dist, ids = hits(eye, d)
    valid = ids >= 0
    xyz = V(eye) + dist[valid, None] * d[valid]
    ids = ids[valid]
    ground = {
        "Watershed",
        "Camp level",
        "Lower bank",
        "Steep lane",
        "Verge",
        "Parcel",
        "Earth grade",
        "Earth bank",
        "Gate terrace",
        "Bedding",
        "L1000 flag",
        "Slabs",
        "Stone grade",
        "Subgrade",
        "Bedrock",
        "Terrace foot",
        "Lower terrace",
    }
    raw = np.array([name in ground for fn, name in view.labels])[ids]
    for scope, mask in [("walls", walled()), ("residential", buildable())]:
        selected = shp.contains_xy(mask, *xyz[:, :2].T)
        soil = (raw & selected).sum()
        n = selected.sum()
        print(key, scope, n, soil, round(100 * soil / n, 3), flush=True)
        yield [key, scope, n, soil, round(100 * soil / n, 4)]


def path(key):
    eye = V(SHOTS[key][2])
    t = np.arange(2.5, 600, 5)
    p = ORIGIN - t[:, None] * NORTH + (stepz(t) + 0.02)[:, None] * Z
    dist, ids = hits(eye, p - eye)
    see = dist >= np.linalg.norm(p - eye, axis=1) - 0.04
    names = [view.labels[k][1] if k >= 0 else "sky" for k in ids]
    obstructed = [
        v.startswith(("Atrium", "Terrace", "Edge", "Street", "Common", "Reveals", "Well")) for v in names
    ]
    print(
        key,
        "route",
        sum(see),
        sum(obstructed),
        "".join("+" if a else "H" if b else "." for a, b in zip(see, obstructed)),
        flush=True,
    )
    for at, d, v, h, name in zip(t, dist, see, obstructed, names):
        yield [key, at, round(float(d), 3), int(v), int(h), name]


if __name__ == "__main__":
    print("assembly", make()["seconds"])
    rows = [q for k in ["east1", "east2", "south1", "south2", "south3", "plan"] for q in observe(k)]
    write("coverage", "camera region pixels roads_and_earth percent", rows)
    rays_seen = [q for k in ["east2", "south1", "south2", "south3", "high2", "basin2"] for q in path(k)]
    write("route", "camera chainage_m first_hit_m visible behind_house object", rays_seen)
    assert max(q[-1] for q in rows) <= 15
    assert any(
        sum(q[3] for q in rays_seen if q[0] == k) > 10 and sum(q[4] for q in rays_seen if q[0] == k) > 10
        for k in ["east2", "south1", "south2", "south3"]
    )
