"""Write Y-up GLB. Preserve per-primitive textures, including the actual sheets on the desk."""

import sys, time

sys.path.insert(0, "src")
from scene import *


def frame(p, q):
    z = unit(V(p) - q)
    x = unit(np.cross(Z, z))
    return rotation(gl(V([x, np.cross(z, x), z])))


def glb(s, path, freeze=None):
    nodes = []
    roots = []
    meshes = []
    views = []
    acc = []
    buf = bytearray()
    mats = []
    images = []
    mids = {}
    tx = {}
    lamps = []
    groups = {}

    def node(a, parent=None):
        i = len(nodes)
        nodes.append(a)
        (roots if parent is None else nodes[parent].setdefault("children", [])).append(i)
        return i

    def raw(data):
        while len(buf) % 4:
            buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(data)))
        buf.extend(data)
        return len(views) - 1

    def arr(a, bound=False, normalize=False):
        a = np.ascontiguousarray(a)
        j = dict(
            bufferView=raw(a.tobytes()),
            componentType={"f": 5126, "B": 5121, "H": 5123, "I": 5125}[a.dtype.char],
            count=len(a),
            type={1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4"}[1 if a.ndim == 1 else a.shape[1]],
        )
        if bound:
            j.update(min=a.min(0).reshape(-1).tolist(), max=a.max(0).reshape(-1).tolist())
        if normalize:
            j.update(normalized=True)
        acc.append(j)
        return len(acc) - 1

    for name, data in s.tex.items():
        tx[name] = len(images)
        images.append(
            dict(
                bufferView=raw(data),
                name=name,
                mimeType="image/jpeg" if data[:2] == b"\xff\xd8" else "image/png",
            )
        )
    if freeze is None:
        for b, (o, *_) in s.pivots.items():
            groups[b] = node(dict(name=b, translation=gl(o)))
    for n, m, v, f, placements, b, new in s.parts:
        k = NAMES.index(m)
        tex = m + "_base" in tx
        if m not in mids:
            mat = dict(
                name=m,
                doubleSided=True,
                pbrMetallicRoughness=dict(
                    metallicFactor=0.73 if k in (8, 11) else 0.0,
                    roughnessFactor=0.41 if k in (8, 11, 15) else 0.847,
                ),
            )
            if k == 6:
                mat["emissiveFactor"] = [1, 0.452, 0.122]
            if tex:
                mat["pbrMetallicRoughness"]["baseColorTexture"] = dict(index=tx[m + "_base"])
                mat["normalTexture"] = dict(index=tx[m + "_normal"])
            mids[m] = len(mats)
            mats.append(mat)
        p = v[:, :3].astype(float)
        norm = unit(v[:, 3:6])
        if b:
            o, M = s.move(b, freeze or 0)
            p -= o
            if freeze is not None:
                p = p @ M + o
                norm = norm @ M
        a = dict(
            POSITION=arr(gl(p).astype("f"), True),
            NORMAL=arr(gl(norm).astype("f")),
            COLOR_0=arr(
                np.c_[np.rint(v[:, 8:11].clip(0, 1) * 255), np.full(len(v), 255)].astype("B"),
                normalize=True,
            ),
        )
        if tex:
            a.update(
                TEXCOORD_0=arr(v[:, 6:8]), TANGENT=arr(np.c_[gl(unit(v[:, 11:14])), v[:, 14]].astype("f"))
            )
        prim = dict(
            attributes=a, indices=arr(f.ravel().astype("H" if len(v) < 65535 else "I")), material=mids[m]
        )
        meshes.append(dict(name=n, primitives=[prim]))
        for i, (p, angle, d) in enumerate(placements):
            node(
                dict(
                    name=n + ("_" + str(i) if len(placements) > 1 else ""),
                    mesh=len(meshes) - 1,
                    translation=gl(p),
                    rotation=[0, sin(np.radians(angle / 2)), 0, cos(np.radians(angle / 2))],
                    scale=d[[0, 2, 1]],
                ),
                groups.get(b),
            )
    node(dict(name="Camera", camera=0, translation=gl(s.eye), rotation=frame(s.eye, s.look)))

    def light(p, r, col, u, kind):
        j = node(
            dict(
                name="Lamp" + str(len(lamps)),
                translation=gl(p),
                rotation=r,
                extensions=dict(KHR_lights_punctual=dict(light=len(lamps))),
            )
        )
        lamps.append(dict(type=kind, intensity=u, color=col))
        return j

    for p in s.lamps:
        light(p, [0, 0, 0, 1], [1, 0.51, 0.147], 36 if s.i == 1 else 8, "point")

    def sun(t):
        return frame(s.light(t)[0], np.zeros(3))

    d, w, *_ = s.light(freeze or 0)
    w = V(w)
    sun_id = light([0, 0, 8], sun(freeze or 0), w / max(w), max(w), "directional")
    j = dict(
        asset=dict(version="2.0", generator="Hills and shallows"),
        scene=0,
        scenes=[dict(nodes=roots)],
        nodes=nodes,
        images=images,
        textures=[dict(source=i) for i in range(len(images))],
        materials=mats,
        meshes=meshes,
        accessors=acc,
        bufferViews=views,
        cameras=[
            dict(
                type="perspective",
                perspective=dict(
                    yfov=2 * np.arctan(10.125 / s.lens), aspectRatio=16 / 9, znear=0.02, zfar=25000
                ),
            )
        ],
        extensionsUsed=["KHR_lights_punctual"],
        extensions=dict(KHR_lights_punctual=dict(lights=lamps)),
    )
    if s.i != 2 and freeze is None:
        for n, p in s.joints:
            node(dict(name=n, translation=gl(p)))
        channels = []
        samplers = []
        t = np.arange(121, dtype="f") / 24
        track = arr(t, True)

        def animate(i, q):
            channels.append(dict(sampler=len(samplers), target=dict(node=i, path="rotation")))
            samplers.append(dict(input=track, output=arr(V(q, "f"))))

        if s.i != 2:
            animate(sun_id, [sun(u) for u in t])
        for b, i in groups.items():
            animate(i, [rotation(coord(s.move(b, u)[1])) for u in t])
        j["animations"] = [dict(name="Five", samplers=samplers, channels=channels)]
    if not images:
        del j["images"],j["textures"]
    while len(buf) % 4:
        buf.append(0)
    j["buffers"] = [dict(byteLength=len(buf))]
    js = json.dumps(j, default=put, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    data = (
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(js) + len(buf), len(js), b"JSON")
        + js
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )
    assert len(data) < 30000000
    Path(path).write_bytes(data)


def layout(s):
    p = []
    for n, m, v, f, poses, b, new in s.parts:
        for i, (q, a, d) in enumerate(poses):
            w = v[:, :3] * d @ yaw(a) + q
            p.append(
                dict(
                    name=n + ("_" + str(i) if len(poses) > 1 else ""),
                    origin_m=q,
                    yaw_deg=a,
                    scale=d,
                    size_m=np.ptp(w, axis=0),
                    material=m,
                    source="new" if new else "delivered",
                )
            )
    return dict(
        unit_m=1,
        up="Z",
        view=dict(eye=s.eye, look=s.look, lens=s.lens),
        light=s.light(0),
        origin_in_source=s.origin,
        sky=s.key+"-sky.npz",
        lamps=s.lamps,
        seat=s.seats,
        stand=s.stands,
        individuals=s.models,
        parts=p,
    )


if __name__ == "__main__":
    for key in keys:
        s = Room(key, int(sys.argv[1]))
        t = time.perf_counter()
        path = ROOT / "scenes" / (key + ".glb")
        glb(s, path)
        save(path.with_suffix(".json"), layout(s))
        print(key, path.stat().st_size, round(time.perf_counter() - t, 3), flush=True)
        if len(sys.argv) > 2 and s.i != 2:
            d = Path(sys.argv[2])
            d.mkdir(exist_ok=True, parents=True)
            for j in (0, 20, 40, 60, 80, 100, 120):
                glb(s, d / f"{key}{j:03}.glb", j / 24)
