"""Assemble selected, existing meshes at the recorded transforms."""

import os, json, time, sys
from pathlib import Path
import numpy as np
from mesh import ROOT, V, spin, parts, save, unit, pivots, IMAGES, MATS
from readback import decode
from views import NAMES, setup, lights, CAP

input_dir = {k: Path(os.environ[k]) for k in ("GRAIN", "GRANARY", "WEAR", "CURVE")}
input_dir["FORM"] = ROOT / "out/cast"


def take(lib, name, members=None, omit=()):
    file = (
        input_dir[lib]
        / ("assets" if lib == "GRANARY" else "" if lib == "FORM" else "models")
        / (name + ".glb")
    )
    nodes, mats, images = decode(file, library=True)
    prefix = {"GRAIN": "", "GRANARY": "Far_", "FORM": "Fit_", "WEAR": "Fit_"}[lib]
    out = {}
    for obj, materials in nodes.items():
        if (members is not None and obj not in members) or obj in omit:
            continue
        out[obj] = {}
        for key, val in materials.items():
            a, b, glow, r, m = mats[key]
            k = prefix + key
            base = None
            if a >= 0:
                assert b >= 0
                tex = images[a]
                base = next(
                    (
                        n[:-6]
                        for n, x in IMAGES.items()
                        if n.endswith("_color")
                        and x == tex
                        and IMAGES[n[:-6] + "_normal"] == images[b]
                    ),
                    k,
                )
                for idx, suffix in ((a, "_color"), (b, "_normal")):
                    data = images[idx]
                    assert base + suffix not in IMAGES or IMAGES[base + suffix] == data
                    IMAGES[base + suffix] = data
            item = (base, 1, r, m)
            assert MATS.setdefault(k, item) == item
            out[obj][k] = val
    if members is not None:
        assert set(out) == set(members)
    return out


def pitch(p, center, angle, normals):
    c = np.cos(angle)
    s = np.sin(angle)
    for a, d in ((p, center), (normals, [0, 0, 0])):
        y = a[:, 1] - d[1]
        z = a[:, 2] - d[2]
        a[:, 1] = d[1] + c * y - s * z
        a[:, 2] = d[2] + s * y + c * z


def inclination(yaw, sitting):
    raw = np.load(input_dir["CURVE"] / "curves.npz", allow_pickle=False)["22_04"]
    assert raw.shape == (449, 29)
    samples = np.linspace(0, len(raw) - 1, 121)
    d = np.interp(samples, np.arange(len(raw)), raw[:, 8])
    if sitting:
        d = d[::-1]
    theta = (0.018 if sitting else -0.078) - (d - d[0]) * (0.32 if sitting else 0.74)
    axis = spin(yaw)[:, 0] * [1, 1, 1]
    q = np.sin(theta[:, None] * 0.5) * axis
    return np.float32(np.c_[q[:, 0], q[:, 2], -q[:, 1], np.cos(theta * 0.5)])


class Model:
    def __init__(self, k, r, dst):
        self.k = k
        self.r = r
        self.dst = dst
        self.groups = []
        for registry in (pivots, IMAGES, parts, MATS):
            registry.clear()

    def place(
        self,
        asset,
        nodes,
        point=(0, 0, 0),
        yaw=0,
        scale=(1.0, 1.0, 1.0),
        center=(0, 0, 0),
        prefix="",
        color=(1, 1, 1),
        edit=None,
    ):
        target = []
        rot = spin(np.radians(yaw))
        for name, items in nodes.items():
            key = prefix + {
                "CellLeaf": "CellDoor",
                "Palms": "DateTrees",
                "WaterPot": "DeskPot",
            }.get(name, name.replace("Foot", "Plinth"))
            if prefix.startswith("Actor_"):
                key = prefix + (
                    "Body_" + name[5:] if name.startswith("Body.") else "Robe_" + name
                )
            assert key not in parts, key
            target.append(key)
            for mat, (v, f) in items.items():
                p, n, uv, rgb = (
                    v[:, i:j].copy() for i, j in ((0, 3), (3, 6), (10, 12), (12, 15))
                )
                if edit is not None:
                    edit(name, p, n, rgb)
                p = (p - center) * scale @ rot.T + point
                n = unit((n / scale) @ rot.T)
                parts[key][mat].append(
                    (np.float32(p), np.float32(n), uv, np.float32(rgb * color), f)
                )
        self.groups.append(
            dict(
                asset=asset,
                position=list(point),
                yaw_deg=yaw,
                scale=list(scale),
                pivot=list(center),
                nodes=target,
                tint=list(color),
            )
        )
        return target

    def actor(self, style, x, y, a, h=1, animate=False):
        form = take("FORM", style)
        sit = style == "wool"
        if not sit:
            actual = take("WEAR", style)
            for name, items in actual.items():
                for mat, (v, f) in items.items():
                    same, idx = form[name][mat]
                    assert np.array_equal(v, same) and np.array_equal(idx, f)
            form = {
                name: group for name, group in form.items() if name.startswith("Body.")
            } | actual
        head = [
            "Body.head",
            "Body.beard",
            "Body.hair",
            "Fillet",
            "Kerchief",
            "Cord",
            "Cap",
            "RolledHem",
        ]
        author = "Actor_" + {"wool": "seated", "linen": "meter"}.get(style, style) + "_"

        def edit(name, p, n, rgb):
            if style == "linen" and name in ("Body.arm", "Body.hand", "Sleeves"):
                blend = np.clip((1.375 - p[:, 2]) / 0.197, 0, 1) if self.r >= 3 else 1
                blend = blend * blend * (3 - 2 * blend)
                pitch(
                    p,
                    [0, -0.011626, 1.36983],
                    (
                        -0.827 * blend
                        if self.r >= 2
                        else np.where(p[:, 0] < 0, -0.6929, -0.32)
                    ),
                    n,
                )
                if self.r >= 2:
                    p[:, 0] += np.sign(p[:, 0]) * 0.031 * blend
                else:
                    p[:, 0] -= np.where(p[:, 0] < 0, 0.028, 0)
            if self.r >= 2 and name == "Body.hair":
                w = np.clip((p[:, 2] - 1.658) / 0.025, 0.0, 1.0)
                p[:, 2] += w * 0.0048
                p[:, 1] += w * np.clip((p[:, 1] + 0.033) * 0.085, 0, 0.009)
                rgb *= np.array([0.5, 0.43, 0.393])
            if "Fillet" in form and name in ("Fillet", "Cord"):
                p[:, :2] = (p[:, :2] - [0, -0.039]) * 0.891 + [0, -0.032]
            if self.r >= 3 and name == "Body.head" and "Body.hair" in form:
                q = np.clip((p[:, 2] - 1.626) * 49, 0, 1)
                rgb[:] = rgb * (1 - q[:, None]) + q[:, None] * [0.035, 0.016, 0.008]
            if self.r >= 3 and name == "Body.hair":
                rgb[:] *= (
                    0.81
                    + 0.16
                    * np.cos(34 * np.arctan2(p[:, 1] + 0.039, p[:, 0]) + p[:, 2] * 71)
                )[:, None]
            if name in ("Chevron", "Selvedge"):
                rgb[:] = rgb * 0.59 + np.mean(rgb, axis=1, keepdims=True) * [
                    0.31,
                    0.205,
                    0.121,
                ]
            if name.startswith("Body.") and name not in ("Body.hair", "Body.beard"):
                rgb *= [0.843, 0.622, 0.515]

        point = [x, y, 0]
        names = self.place(
            "fit/" + style, form, point, a, [h] * 3, prefix=author, edit=edit
        )
        if animate:
            center = V([0, -0.153, 1.182] if sit else [0, -0.043, 1.505]) * h
            pivot = (center @ spin(np.radians(a)).T + point).tolist()
            track = inclination(np.radians(a), sit)
            rotating = []
            for name, target in zip(form, names):
                if name in head:
                    pivots[target] = (pivot, track)
                    rotating.append(target)
            self.groups[-1].update(
                incline=dict(
                    pivot=pivot, nodes=rotating, source="22_04", seconds=5, keys=121
                )
            )

    def well(self):
        def wear(name, p, n, rgb):
            if self.r < 2:
                return
            if name in ("Bottle", "Chips", "Line"):
                # Distance below the throat limits the solid angle of the sky.
                d = np.maximum(-p[:, 2], 0)
                rgb[:] *= (0.27 + 0.73 / (1 + 1.36 * d))[:, None]
            if self.r >= 3 and name == "Line":
                # Seat the original end on the ground and the bend on the rim.
                p[:10, 2] += 0.00272
                p[10:20, 2] += 0.00018
                p[20:50, 2] += 0.00834
            if self.r >= 3 and name == "Rim":
                rng = np.random.default_rng(3756)
                for j, block in enumerate(p.reshape(-1, 54, 3)):
                    if j in (0, 1):
                        continue
                    c = block.mean(0)
                    dr = unit(c[:2])
                    a = (block[:, :2] - c[:2]) @ dr
                    block[:, :2] += np.outer(
                        a * rng.uniform(-0.184, 0.071) + rng.uniform(-0.016, 0.021), dr
                    )
                    block[:, 2] *= rng.uniform(0.69, 1.22)
                    block[:, 2] += np.where(
                        block[:, 2] > 0.048, a * rng.uniform(-0.146, 0.127), 0
                    )
                    rgb.reshape(-1, 54, 3)[j] *= rng.uniform(0.64, 1.14)
                for j in (0, 1):
                    rgb.reshape(-1, 54, 3)[j] *= 0.867
            if name in ("Rim", "Loose"):
                w = (
                    0.77
                    + 0.14 * np.sin(21 * p[:, 0] + 7 * p[:, 1])
                    + 0.065 * np.cos(6 * p[:, 1])
                )
                rgb[:] *= w[:, None]

        self.place(
            "camp",
            take("GRAIN", "camp", ["Bottle", "Rim", "Chips", "Line", "Loose", "Brush"]),
            edit=wear,
        )
        self.actor("crook", -1.267, 0.146, 82, animate=True)
        self.stand = [[1.574, -0.804, -104]]

    def cell(self):
        def adjust(name, p, n, rgb):
            if name in ("Shackle", "Stocks"):
                p[:, 2] -= 0.019694
            if name == "Straw":
                p[:, 2] -= 0.0176
            if self.r >= 2:
                if name == "Jar":
                    p[:, :2] += [-0.61, 0.259]
                if name == "Bowl":
                    p[:, :2] += [-0.457, 0.258]
                if name == "Ground":
                    rgb *= [0.63, 0.519, 0.467]
                if self.r >= 3 and name in (
                    "Sides",
                    "Wall",
                    "Cell",
                    "South",
                    "Ceiling",
                ):
                    rgb *= [0.817, 0.763, 0.742]

        self.place("cell", take("GRAIN", "cell"), edit=adjust)
        self.place(
            "house",
            take("GRAIN", "house", ["Sideboard"]),
            [0.339, 0.69, 0],
            -90,
            [0.39, 0.538, 0.711],
            [2.038, 4.041, 0],
        )
        self.actor("wool", 0.21, 0.69, -90, animate=True)
        self.stand = [[1.189, -0.527, -109]]

    def yard(self):
        base = take("GRAIN", "famine", omit=["Measure"])
        wood, faces = base["Palms"]["Timber"]
        # Taper the top ring of each tree down to meet all the leaf stems.
        for tree in wood.reshape(5, -1, 15):
            trunk = tree[: 13 * 33].reshape(13, 3, 11, 15)
            ring = trunk[-1, -1]
            axis = tree[13 * 33 : 13 * 33 + 5, :3].mean(0)
            ring[:, :3] = axis + (ring[:, :3] - axis) * 0.035
        for k in ("Ladder0", "Ladder2", "Ladder3"):
            p = base[k]["Timber"][0]
            p[:, 2] -= p[:, 2].min()
            p[:, 1] -= 0.13551
        if self.r >= 2:
            strip = {"Strike": base.pop("Strike")}
            if self.r >= 3:
                strip["Strike"]["Timber"][0][:, -3:] *= [0.673, 0.594, 0.533]
            self.place(
                "famine",
                strip,
                [-0.147, -2.286, 0.98452],
                -9.54,
                [1.201, 1, 1],
                [-1.01, -2.618, 0.691],
            )

        def tint(n, p, norm, rgb):
            if self.r >= 3:
                if n == "SmallBin":
                    p[:, 2] += 0.00054 * np.clip((0.731 - p[:, 2]) / 0.04, 0.0, 1.0)
                if n == "Ground":
                    rgb *= [0.896, 0.669, 0.531]
                if n.startswith("Dome"):
                    rgb[:] *= np.array([0.824, 0.718, 0.612]) * (
                        0.84 + int(n[-1]) * 0.039
                    )

        self.place("famine", base, edit=tint)
        cup = take("GRAIN", "plenty", ["Measure"])
        for mat, rows, count in (("Timber", 8, 47), ("Seed", 4, 36)):
            v, f = cup["Measure"][mat]
            for row, sign in [(0, -1), (rows - 1, 1)]:
                i = np.arange(count) + row * (count + 1)
                c = v[i].mean(0, dtype=float)
                c[3:6] = [0, 0, sign]
                fan = np.int32(np.c_[i, i + 1, np.full(count, len(v))])
                f = np.vstack([f, fan[:, ::sign]])
                v = np.vstack([v, c.astype("f")])
            cup["Measure"][mat] = (v, f)
        if self.r >= 3:
            foot = cup["Measure"]["Timber"][0]
            foot[:, 2] += 0.00054 * np.clip((0.731 - foot[:, 2]) / 0.04, 0.0, 1.0)
        self.place("plenty", cup, [0.354, 0.081, 0] if self.r >= 2 else [0, 0, 0])
        group = take("GRANARY", "egypt1450", ["magazines"])
        for name, (v, f) in group["magazines"].items():
            use = f[(v[f, 1].max(1) < -10.9)]
            idx, back = np.unique(use.ravel(), return_inverse=True)
            group["magazines"][name] = (v[idx], np.int32(back.reshape(-1, 3)))
        self.place(
            "egypt1450",
            group,
            [0, 13.85, 0],
            center=[24.055, -13.51, 0],
            color=(0.736, 0.873, 1.0),
        )
        self.actor("linen", -0.147, -1.709, 0)
        self.actor("caravan", -1.95, -2.52, 92, 0.952 if self.r >= 3 else 1.042)
        self.actor("pasture", -2.751, -3.066, 120, 0.979)
        self.actor("crook", -3.436, -3.758, 121, 0.952)
        self.stand = [[0.618, -3.427, -132]]

    def write(self):
        k = self.k
        getattr(self, k)()
        _, e, t, f, _ = setup(self.r)[k]
        l = lights(k, self.r)
        bb = np.vstack(
            [a[0] for node in parts.values() for g in node.values() for a in g]
        )
        meta = dict(
            name=k,
            version=self.r,
            unit="m",
            up="Z",
            yaw="about +Z from -Y",
            size_m=np.ptp(bb, axis=0).tolist(),
            stand=self.stand,
            groups=self.groups,
            lamps=[],
            camera=dict(eye=e, look=t, lens=f, hour="day", says=CAP[k]),
            sun=l[0],
            key=l[1],
            fill=l[2],
            sky=l[3],
            exposure=l[7],
            haze=l[8],
        )
        for sub in ["models", "layouts"]:
            (self.dst / sub).mkdir(exist_ok=True, parents=True)
        if k in ("well", "cell"):
            meta["light_24fps"] = [
                dict(t=i / 24, key=l[1], fill=l[2])
                for i in range(121)
                for l in [lights(k, self.r, i / 24)]
            ]
        file = self.dst / "models" / (k + ".glb")
        save(file, [])
        assert file.stat().st_size < 30_000_000
        # Provide actual frame-zero mesh bounds for subassemblies with baked offsets.
        nodes = decode(file, 0, library=True)[0]
        bb = {}
        for name, g in nodes.items():
            vs = np.vstack([v[:, :3] for v, f in g.values()]).astype(float)
            bb[name] = dict(
                center_m=((vs.max(0) + vs.min(0)) / 2).round(7).tolist(),
                size_m=np.ptp(vs, axis=0).round(7).tolist(),
            )
        meta["bounds_at_0s"] = bb
        (self.dst / "layouts" / (k + ".json")).write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n"
        )


if __name__ == "__main__":
    for k in sys.argv[3:] or NAMES:
        Model(k, int(sys.argv[1]), Path(sys.argv[2])).write()
