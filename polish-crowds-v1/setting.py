"""Re-group existing geometry. Keep local coordinates near the audience."""

from collections import defaultdict

import numpy as np

from geometry import combine, compact
from parts import load_glb, unit
from sprigs import branches


def settle(v, f, base):
    # Close the cropped patch in the original index order.
    n = len(v)
    t = f[:, :3]
    sides = np.vstack([t[:, [j, (j + 1) % 3]] for j in range(3)])
    _, i, count = np.unique(
        np.sort(sides, axis=1), axis=0, return_index=True, return_counts=True
    )
    a, b = sides[i[count == 1]].T
    cap = v.copy()
    cap[:, 2] = base
    cap[:, 3:6] = [0, 0, -1]
    wall = np.vstack((t[:, ::-1] + n, np.c_[b, a, a + n], np.c_[b, a + n, b + n]))
    return np.vstack((v, cap)), np.vstack((f, np.c_[wall, np.zeros(len(wall), "i")]))


def ground(v, f, hill):
    p = v[:, :3]
    lo = np.array([-27, -15])
    hi = np.array([27, 32 if hill else 19])
    select = ((p[:, :2] >= lo) & (p[:, :2] <= hi)).all(1)[f[:, :3]].all(1)
    v, f = compact(v, f[select])
    x, y, z = v[:, :3].T
    r = np.clip(np.round(-y / 1.2), 0, 9)
    if hill:
        y += 0.221 * np.where(r > 0, y + 1.2 * r, np.minimum(y, 0)) * (y > -11)
        pad = np.clip((10 - np.abs(x)) / 2, 0, 1) * np.clip((6 - y) / 1.3, 0, 1)
        z[:] = z * (1 - pad) + r * 0.239 * pad
        v[:, 6:9] *= [1.15, 0.86, 0.73]
    else:
        z *= 1 - np.clip((12 - abs(x)), 0, 1) * np.clip(10 - abs(y), 0, 1)
        v[:, 6:9] *= [0.86, 0.58, 0.49]
    v[:, 3:6] = unit(v[:, 3:6])
    return settle(v, f, -10)


def shape(src, name):
    a, b = src.nodes[name]
    v, f = compact(src.v, src.f[a:b])
    arr = np.column_stack([v[:, :6], v[:, 8:11]])
    table = {
        "cut": 1,
        "ledge": 1,
        "gravel": 0,
        "flax": 7,
        "linen": 7,
        "foliage": 3,
        "cedar": 2,
        "bronze": 2,
        "clay": 4,
        "plaster": 6,
        "wick": 5,
    }
    f[:, 3] = np.array([table.get(s.label, 1) for s in src.surfaces], "i")[f[:, 3]]
    return arr, f


def setting(root, name):
    hill = name == "hill"
    gate = name == "apart"
    folder = "jerusalem-1c-v2" if gate else "galilee-village-v1"
    part = "gate" if gate else "farm" if hill else "basalt"
    p = load_glb(
        root / folder / "models" / (part + ".glb"),
        part,
        origin=(-402, 474, 19) if gate else (0, 0, 0),
    )
    bundles = defaultdict(list)
    # Survey axes of the gate, village and farm are parallel.
    dy = 9.4 if gate else 9.6 if hill else 5.92
    wood = {}

    def foliage(v, f, stem):
        if stem.startswith(("Olive-", "Vine-")):
            if f[0, 3] == 2:
                wood[stem] = v.copy()
            elif f[0, 3] == 3:
                return branches(v, f, wood[stem], int(stem.split("-")[-1]) + 83)
        return v, f

    for key in p.nodes:
        stem = key.split("#")[0]
        if gate:
            if stem.startswith(
                ("Flint", "Passer", "Flame", "Saucer", "Jar", "Bedding")
            ):
                continue
            v, f = shape(p, key)
            group = "portal"
            if stem == "Gate terrace":
                group = "ground"
                v[np.abs(v[:, 2]) < 0.1, 2] = -0.033
            elif stem == "Flagstones":
                if "#" in key:
                    continue
                group = "paving"
                v[v[:, 2] > -0.02, 2] = 0
            elif stem in ("Gate leaves", "Timber gate", "Beam ends", "Stud", "Strap"):
                group = "doors"
            elif stem in (
                "Gatehouses",
                "Limestone skin",
                "Corner bond",
                "Screen",
                "Jamb",
                "Air opening",
                "Vent",
                "Cill",
                "Foot course",
                "Roof curb",
                "Roof joists",
                "Earthen cap",
            ):
                group = "wings"
        elif stem == "Continuous_land":
            v, f = shape(p, key)
            v[:, 1] += dy
            bundles["ground"].append(ground(v, f, hill))
            continue
        elif hill:
            if stem.startswith("Barley") and (
                int(stem.split("-")[-1]) % 4 == 0 or p.region(key)[:, 1].mean() < -4.6
            ):
                continue
            if stem.startswith(
                (
                    "Olive-",
                    "Barley",
                    "Terrace",
                    "Field_step",
                    "Vine-",
                    "Lookout",
                    "Shade",
                )
            ):
                v, f = shape(p, key)
                v, f = foliage(v, f, stem)
                group = (
                    "harvest"
                    if stem.startswith(("Barley", "Vine"))
                    else "row"
                    if stem.startswith("Olive-")
                    else "field"
                )
                if stem.startswith("Olive-"):
                    k = int(stem.split("-")[-1])
                    # Two trees near the edges, shifting trunk and all foliage together.
                    if k == 0:
                        duplicate = v.copy()
                        duplicate[:, :3] += [18.8, 5.38 + dy, 0.04]
                        bundles["row"].append((duplicate, f.copy()))
                if stem.startswith("Lookout") or stem == "Shade":
                    group = "lookout"
            else:
                continue
        else:
            if not stem.startswith(
                (
                    "House_",
                    "Repair_panel",
                    "Clay_roof",
                    "Palm_joist",
                    "Spare_reeds",
                    "Olive-",
                    "Water_jar",
                    "Well_coping",
                    "House_Stairs",
                )
            ):
                continue
            v, f = shape(p, key)
            v, f = foliage(v, f, stem)
            if key == "House_Rooms#2":
                v[:, 1] -= 0.007
            group = "tree" if stem.startswith("Olive-") else "courtyard"
            if stem == "Palm_joist":
                v[:, 1] += 0.006
            if stem.startswith("Olive-") and (
                abs(v[:, 0].mean()) < 6 and v[:, 1].mean() < -5
            ):
                continue
        v[:, 1] += dy
        bundles[group].append((v, f))
    lamp = None
    if name == "lamps":
        gl = []
        for key in p.nodes:
            if key.split("#")[0] != "Oil":
                continue
            v, f = shape(p, key)
            v, f = compact(v, f[v[f[:, :3], 1].mean(1) < -5])
            v[:, :3] -= [-1.51, -5.754, 1.121]
            if f[0, 3] != 5:
                f[:, 3] = 4
            gl.append((v, f))
        lamp = combine(gl)
    return (
        {k: combine(seq) for k, seq in bundles.items()},
        lamp,
        dict(
            file=folder + "/models/" + part + ".glb",
            origin=[-402, 474, 19] if gate else [0, 0, 0],
            at=[0, dy, 0],
            yaw_deg=0,
            scale=1,
        ),
    )
