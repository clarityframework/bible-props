"""Metric assembly, origins, measurement points, GLB animation and local materials."""

from contextlib import contextmanager
from pathlib import Path
import json, struct
from math import pi, cos, sin
import numpy as np
from mesh import V, unit, X, Y, Z, rx, ry, rz, frame
from stone import Site, SURF, METAL
import view

ROOT = Path(__file__).resolve().parent
for k, c in dict(
    linen="efe2c2",
    madder="904538",
    oat="ac8e68",
    kersey="584234",
    bluecloth="345363",
    cloak="4c5550",
    saffron="bd7839",
    wool="62444a",
    flax="d4b794",
    headcloth="bfac8a",
    hair="31231e",
    rope="b98c5e",
    black="211e22",
    meat="ac7650",
    earthen="9b5e43",
    ember="f8540a",
    loaf="c6853d",
    crust="83441c",
    grass="8e8d4e",
    leaf="637246",
    sage="a0a065",
    violet="916697",
    mist="8c999b",
    farbank="676e77",
    dust="ccb78d",
    umber="534736",
    ashgrey="878077",
).items():
    SURF[k] = (c, 0.89, 1.17)
SURF.update(
    sea=("37525d", 0.135, 0.5),
    scale=("9b9484", 0.372, 1.0),
    glazed=("9b5033", 0.366, 1.3),
)
METAL["scale"] = 0.37


def pulse(t):
    a = 2 * pi * t / 120
    return 0.57 * sin(5 * a) + 0.29 * sin(9 * a) + 0.14 * sin(2 * a)


def axis(v):
    return V(v)[..., [0, 2, 1]] * V([1, 1, -1])


def clean(a):
    return json.loads(json.dumps(a, default=lambda x: x.tolist()))


def dump(path, data):
    path.write_text(
        json.dumps(clean(data), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


class Stage(Site):
    def __init__(self, name):
        super().__init__(name, 1345, 0.71, 1, 0)
        self.ver = 3
        self.groups = {}
        self.points = []
        self.lamps = []
        self.stand = []
        self.wave = []

    @contextmanager
    def item(self, key, p=(0, 0, 0), yaw=0, scale=1.0, role="prop"):
        assert key not in self.groups
        self.node = key
        start = len(self.parts)
        a = len(self.points)
        yield
        A = rz(np.deg2rad(yaw))
        for part in self.parts[start:]:
            part.p[:] = part.p @ A.T * scale + p
            part.n[:] = part.n @ A.T
        for i in range(a, len(self.points)):
            k, v = self.points[i]
            self.points[i] = (k, V(v) @ A.T * scale + p)
        self.groups[key] = dict(
            name=key, role=role, at=V(p, dtype=float), yaw_deg=yaw, scale=scale
        )

    def shot(self, eye, look, lens, time, power=0.6, haze=0.022):
        self.camera = dict(eye=eye, look=look, lens=lens)
        self.time = time
        self.power = power
        self.haze = haze

    def box_of(self):
        p = np.concatenate([q.p for q in self.parts])
        return p.min(0), p.max(0)

    def layout(self):
        lo, hi = self.box_of()
        return clean(
            dict(
                name=self.root,
                version=self.ver,
                unit="m",
                up="Z",
                front="+Y",
                size_m=hi - lo,
                items=list(self.groups.values()),
                camera=self.camera,
                sky=self.time,
                light=dict(
                    sun=view.direction(self.time),
                    lamps=self.lamps,
                    key=view.TIMES[self.time][3],
                    fill=view.TIMES[self.time][4],
                    strength=self.power,
                ),
                haze=self.haze,
                stand=self.stand,
            )
        )

    def picture(self, geo, width=1280, aa=2, rays=4, index=0):
        cam = self.camera
        fov = 2 * np.rad2deg(np.arctan(18 / cam["lens"]))
        shot = cam["eye"], cam["look"], fov, self.haze
        wave = pulse(index) if self.wave else 0.0
        view.POWER[self.time] = self.power * (1 + 0.137 * wave)
        if self.wave:
            v, f, m = geo
            v = v.copy()
            j = 0
            for q in self.parts:
                if q.node in self.wave:
                    z = self.groups[q.node]["at"][2]
                    v[j : j + len(q.p), 2] = z + (q.p[:, 2] - z) * (1 + 0.126 * wave)
                j += len(q.p)
            geo = v, f, m
        return view.draw(
            geo, shot, self.time, width, aa, rays, self.lamps, len(self.lamps)
        )


def export(s, path):
    buf = bytearray()
    j = dict(
        asset=dict(version="2.0", generator="Daybreak workshop"),
        scene=0,
        scenes=[dict(nodes=[])],
        nodes=[],
        meshes=[],
        bufferViews=[],
        accessors=[],
        materials=[],
    )

    def attr(a, kind="VEC3", target=34962):
        a = np.ascontiguousarray(a, "<u4" if target == 34963 else "<f4")
        b = dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes)
        if target:
            b.update(target=target)
        r = dict(
            bufferView=len(j["bufferViews"]),
            componentType=5125 if target == 34963 else 5126,
            count=len(a),
            type=kind,
        )
        if target != 34963:
            r.update(
                min=np.atleast_1d(a.min(0)).tolist(),
                max=np.atleast_1d(a.max(0)).tolist(),
            )
        j["bufferViews"].append(b)
        buf.extend(a.tobytes())
        j["accessors"].append(r)
        return len(j["accessors"]) - 1

    def node(o):
        j["scenes"][0]["nodes"].append(len(j["nodes"]))
        j["nodes"].append(o)

    mats = {}
    motion = []
    for name, g in s.groups.items():
        prim = []
        yaw = np.deg2rad(g["yaw_deg"])
        tr = g["at"]
        scale = g["scale"]
        A = rz(yaw)
        parts = [q for q in s.parts if q.node == name]
        assert parts
        for key in sorted(set(q.mat for q in parts)):
            if key not in mats:
                c, r, _ = SURF[key]
                base = [*(V(list(bytes.fromhex(c))) / 255.0) ** 2, 1.0]
                m = dict(
                    name=key,
                    pbrMetallicRoughness=dict(
                        baseColorFactor=base,
                        roughnessFactor=r,
                        metallicFactor=METAL.get(key, 0),
                    ),
                    doubleSided=True,
                )
                if key in ("ember", "lamp"):
                    m.update(emissiveFactor=[1, 0.265, 0.033])
                mats[key] = len(mats)
                j["materials"].append(m)
            pts = []
            ns = []
            ids = []
            offset = 0
            for part in parts:
                if part.mat != key:
                    continue
                pts.append((part.p - tr) @ A / scale)
                ns.append(part.n @ A)
                ids.append(part.f + offset)
                offset += len(part.p)
            n = np.concatenate(ns)
            n[np.linalg.norm(n, axis=1) < 1e-6] = Z
            v = np.concatenate(pts)
            idx = np.concatenate(ids)
            a, b, c = v[idx].transpose(1, 0, 2)
            idx = idx[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-13]
            assert len(idx)
            prim.append(
                dict(
                    attributes=dict(POSITION=attr(axis(v)), NORMAL=attr(axis(unit(n)))),
                    indices=attr(idx.ravel(), "SCALAR", 34963),
                    material=mats[key],
                )
            )
        if name in s.wave:
            motion.append(len(j["nodes"]))
        node(
            dict(
                name=name,
                mesh=len(j["meshes"]),
                translation=axis(tr).tolist(),
                rotation=[0, sin(yaw / 2), 0, cos(yaw / 2)],
                scale=[scale] * 3,
            )
        )
        j["meshes"].append(dict(name=name, primitives=prim))
    for name, p in s.points:
        node(dict(name=name, translation=axis(p).tolist()))
    if motion:
        t = attr(np.arange(121) / 24, "SCALAR", None)
        v = attr([[1, 1 + 0.126 * pulse(i), 1] for i in range(121)], target=None)
        j["animations"] = [
            dict(
                name="Hearth",
                samplers=[dict(input=t, output=v, interpolation="LINEAR")],
                channels=[
                    dict(sampler=0, target=dict(node=i, path="scale")) for i in motion
                ],
            )
        ]
    j["buffers"] = [dict(byteLength=len(buf))]
    data = json.dumps(j, separators=(",", ":")).encode()
    data += b" " * (-len(data) % 4)
    blob = struct.pack(
        "<4sIII4s", b"glTF", 2, len(data) + len(buf) + 28, len(data), b"JSON"
    )
    blob += data + struct.pack("<I4s", len(buf), b"BIN\0") + buf
    assert len(blob) < 30_000_000
    path.write_bytes(blob)
