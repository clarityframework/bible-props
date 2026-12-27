"""Keep the metre scale and geometry of the local model libraries."""

import os, json
from pathlib import Path
import numpy as np
from mesh import ROOT, unit, spin
from readback import decode
from functools import lru_cache

meta = {}
data = {}


def packet(k, pairs, center=None, reverse=False, size=None):
    n = 0
    allv = []
    allf = []
    for v, f in pairs:
        allv.append(v)
        allf.append(f + n)
        n += len(v)
    v = np.vstack(allv)
    f = np.vstack(allf).astype("i")
    p = v[:, :3]
    if reverse:
        p[:, :2] *= -1
        v[:, 3:5] *= -1
    if center is None:
        center = (p.min(0) + p.max(0))[:2] * 0.5
    p[:, :2] -= center
    p[:, 2] -= np.min(p[:, 2])
    if size is not None:
        s = np.array(size) / np.ptp(p, axis=0)
        p *= s
        v[:, 3:6] = unit(v[:, 3:6] / s)
    v[np.linalg.norm(v[:, 3:6], axis=1) < 0.5, 3:6] = [0, 0, 1]
    q = p[f]
    wrong = (q[:, :, 2].max(1) < 1.0e-6) & (
        np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2] > 0
    )
    f[wrong] = f[wrong, ::-1]
    meta[k] = dict(
        size=np.ptp(p, axis=0).round(6).tolist(),
        low=p.min(0).round(6).tolist(),
        high=p.max(0).round(6).tolist(),
        faces=len(f),
    )
    data[k + "_v"] = np.float32(v)
    data[k + "_f"] = f
    print(k, len(f), meta[k]["size"], meta[k]["low"])


def coarsen(name, p, f):
    step = 0.019
    idx = np.unique(
        np.c_[np.rint(p[:, :3] / step), p[:, 9]].astype("i"),
        axis=0,
        return_inverse=True,
    )[1].reshape(-1)
    q = np.zeros((idx.max() + 1, 10))
    np.add.at(q, idx, p)
    q /= np.bincount(idx)[:, None]
    q[:, 3:6] = unit(q[:, 3:6])
    f = idx[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 0] != f[:, 2]) & (f[:, 1] != f[:, 2])]
    f = f[np.unique(np.sort(f, axis=1), axis=0, return_index=True)[1]]
    ix, f = np.unique(f, return_inverse=True)
    return q[ix], f.reshape(-1, 3)


def glb(k):
    return decode(k, library=True)[0]


@lru_cache(None)
def source(key, stem):
    return glb(Path(os.environ[key]) / "models" / (stem + ".glb"))


def take(
    key, stem, k, names=None, person=False, reverse=False, origin=None, select=None
):
    groups = source(key, stem)
    obj = []
    for name, mats in groups.items():
        if names and name not in names.split("|"):
            continue
        for mat, (v, f) in mats.items():
            p = v[:, :3].astype(float)
            if select:
                keep = select(*p.T)
                f = f[np.all(keep[f], axis=1)]
                if not len(f):
                    continue
                ix, f = np.unique(f, return_inverse=True)
                f = f.reshape(-1, 3)
                p = p[ix]
                v = v[ix]
            rgb = v[:, 12:15].astype(float)
            tag = 0
            if person:
                tag = (
                    1
                    if name in ("Body", "Head", "Neck", "Hand surface", "Hair", "Locks")
                    else 2
                )
                if (
                    tag == 1
                    and mat in ("Face", "Hand", "Skin")
                    and name not in ("Hair", "Locks")
                ):
                    rgb *= [0.812, 0.704, 0.651]
                if name in ("Hair", "Locks"):
                    rgb[:] = (
                        [0.055, 0.024, 0.012] if k != "elder" else [0.575, 0.501, 0.433]
                    )
                if name == "Upper" and k == "young":
                    rgb[:] = [0.869, 0.255, 0.047]
                if k == "driver" and tag == 2:
                    rgb *= 0.29
                if k == "pupil":
                    if name == "Upper":
                        rgb[:] = [0.524, 0.127, 0.041]
                    # Shorter step and a larger head-to-body ratio.
                    t = np.clip((p[:, 2] - 1.34) / 0.135, 0, 1)
                    p[:, :2] *= 1 + 0.195 * t[:, None]
                    p[:, 2] *= 0.734
                    p[:, :2] *= 0.713
                if k in ("young", "elder"):
                    # One heel forward, trailing toe back, with the arms in opposition.
                    s = 1 if k == "young" else -1
                    t = np.clip((0.966 - p[:, 2]) / 0.82, 0, 1)
                    side = np.tanh(p[:, 0] * 18) * s
                    p[:, 1] -= side * t * 0.221
                    p[:, 0] *= 1 - 0.438 * t
                    t = np.clip((abs(p[:, 0]) - 0.222) / 0.1, 0, 1) * np.clip(
                        (1.404 - p[:, 2]) / 0.455, 0, 1
                    )
                    p[:, 1] += side * t * 0.126
            if mat in ("Oak", "Pine") and k not in ("rack",):
                rgb *= [0.52, 0.295, 0.136]
            if k in ("guest", "walker", "pupil") and name in ("Body", "Hair", "Locks"):
                # Tilt at the neck while retaining the library face.
                r = 0.734 if k == "pupil" else 1.0
                a = np.clip((p[:, 2] / r - 1.367) / 0.116, 0, 1) * (
                    -0.309 if k == "pupil" else 0.307 if k == "guest" else 0.211
                )
                y = p[:, 1] + 0.074 * r
                z = p[:, 2] - 1.471 * r
                p[:, 1] = y * np.cos(a) - z * np.sin(a) - 0.074 * r
                p[:, 2] = y * np.sin(a) + z * np.cos(a) + 1.471 * r
            if k == "counter" and name == "Counter" and mat == "White":
                rgb *= [0.625, 0.734, 0.773]
            if k == "bible" and name == "Reading":
                tag = 4
            if k == "car" and mat in ("Glass", "Mirror"):
                tag = 5
            if k == "screen" and name == "Display":
                tag = 7
            if k == "bench" and mat in ("Pine", "Oak"):
                rgb[:] = [0.077, 0.304, 0.322]
            if k == "rack" and name in ("Stacks", "Ends", "Shelf"):
                rgb *= [0.382, 0.184, 0.065]
            if k == "driver" and name == "Shoes":
                rgb *= 0.38
            vv = np.c_[p, v[:, 3:6], rgb, np.full(len(p), tag)]
            if person:
                vv, f = coarsen(name, vv, f)
            if len(f):
                obj.append((vv, f))
    packet(k, obj, center=origin, reverse=reverse)


def assemble():
    inherited = Path(os.environ["LIB179"])
    props = dict(np.load(inherited / "forms.npz", allow_pickle=False))
    desc = json.loads((inherited / "forms.json").read_text())
    for k in ("book", "pine", "grass", "inkpot"):
        meta[k] = desc[k]
        for end in ("_v", "_f"):
            data[k + end] = props[k + end]
    for k, stem in [
        ("walker", "pullover"),
        ("elder", "work"),
        ("young", "pullover"),
        ("pupil", "pullover"),
        ("raincoat", "rain"),
        ("guest", "mourning"),
    ]:
        take("WEARM", stem, k, person=True, origin=[0, 0])
    people = "Trousers|Shoes|Jacket coat|Neck|Head|Sleeve|Hand surface|Scarf"
    for k, stem, origin in [
        ("reader", "tea", [-3.08, 1.941]),
        ("rider", "rail", [0.737, -0.143]),
        ("driver", "sedan", [0.383, -0.001]),
    ]:
        take("LIFE", stem, k, people, True, True, origin)
    for k, sel in [
        ("bible", "Binding|Spine|Leaves|Reading|Ribbon"),
        ("cup", "Mug"),
        ("chair", "Chair posts|Seat|Armrest"),
        ("desk", "Desk|Table supports"),
        ("counter", "Counter|Sink|Plates|Rinse|Cup|Hob|Kettle"),
    ]:
        take("LIFE", "tea", k, sel, reverse=k != "counter")
    take("LIFE", "sedan", "car", "Cabin", reverse=True, origin=[0, 0])
    # Raise the tilting wheel, then compress the seat under the driver's hips.
    x, y, z = data["car_v"][:, :3].T
    wheel = (
        (x > 0.15) & (x < 0.619) & (z > 0.374) & (z < 0.8) & (y < -0.185) & (y > -0.518)
    )
    z[wheel] += 0.082
    z -= (
        np.clip((x - 0.062) / 0.061, 0, 1)
        * np.clip((z - 0.066) / 0.15, 0, 1)
        * np.clip((0.401 - z) / 0.064, 0, 1)
        * np.clip((y + 0.49) / 0.088, 0, 1)
        * 0.0211
    )
    cab = data.pop("car_v").astype(float)
    cab[:, 2] += 0.2015
    triangles = data.pop("car_f")
    # Full body for the window views. Remove the roof panels for the overhead cut.
    for name in ["car", "cutcar"]:
        cabinfaces = triangles
        if name == "cutcar":
            visor = cab[triangles, 2].min(1) > 1.301
            cabinfaces = triangles[~visor]
        used, ff = np.unique(cabinfaces, return_inverse=True)
        pieces = [(cab[used], ff.reshape(-1, 3))]
        for node in (
            "Compact",
            "Door_L_front",
            "Door_L_back",
            "Door_R_back",
            "Door_R_front",
        ):
            for mat, (v, f) in source("LIFE", "sedan")[node].items():
                if (
                    name == "cutcar"
                    and node == "Compact"
                    and mat in ("Enamel", "Canvas")
                ):
                    mid = v[f, :3].mean(1)
                    roof = (
                        (mid[:, 2] > 1.299)
                        & (abs(mid[:, 0]) < 0.713)
                        & (mid[:, 1] < 0.56)
                        & (mid[:, 1] > -0.954)
                    )
                    f = f[~roof]
                if not len(f):
                    continue
                ix, g = np.unique(f, return_inverse=True)
                q = v[ix, :6].astype(float)
                q[:, [0, 1, 3, 4]] *= -1
                rgb = v[ix, 12:15] * (
                    [0.14, 0.281, 0.334] if mat == "Enamel" else [0.684, 0.744, 0.769]
                )
                tag = 5 if mat == "Glass" else 0
                pieces.append((np.c_[q, rgb, np.full(len(q), tag)], g.reshape(-1, 3)))
        packet(name, pieces, center=[0, 0])
    take("LIFE", "tea", "herb", "HerbPot|Herb")
    take("LIFE", "wake", "bouquet", "Lilies")
    take("MOD", "cemetery", "bench", "Bench|Leg")
    take(
        "MOD",
        "cemetery",
        "marker",
        "Marker|Plinth|Crown",
        select=lambda x, y, z: (x < -6.9) & (y < 1.28),
    )
    take(
        "MOD",
        "library",
        "rack",
        "Stacks|Ends|Shelf|Binding|Foil",
        select=lambda x, y, z: y > 3.67,
    )
    take(
        "MOD",
        "office",
        "screen",
        "Base|Mount|Monitor|Display",
        select=lambda x, y, z: (x < 0) & (y < 0),
    )
    take(
        "MOD",
        "office",
        "keyboard",
        "Keyboard|Key|Space",
        select=lambda x, y, z: (x < 0) & (y < 0),
    )
    take("MOD", "office", "flowers", "Posy")
    take("MOD", "brick", "bag", "Tote")
    np.savez_compressed(ROOT / "forms.npz", **data)
    (ROOT / "forms.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    assemble()
