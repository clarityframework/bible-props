"""Self-contained glTF 2.0 geometry, colours, local camera and callable scene cards."""

from match import *
import struct, json, sys, math


def y_up(p):
    return np.float32(V(p)[..., [0, 2, 1]] * [1, 1, -1])


def save_json(path, ob):
    path.write_text(
        json.dumps(ob, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def export(b, t, path):
    p, live = b.pose(t)
    i = b.i
    nodes = []
    access = []
    views_b = []
    meshes = []
    mats = []
    buf = bytearray()

    def put(x, attr, kind=5126):
        v = np.ascontiguousarray(x)
        offset = len(buf)
        buf.extend(v.tobytes())
        views_b.append(
            dict(buffer=0, byteOffset=offset, byteLength=v.nbytes, target=34962)
        )
        dims = dict(
            bufferView=len(views_b) - 1,
            componentType=kind,
            count=len(v),
            type="VEC" + str(v.shape[1]),
        )
        if attr == "p":
            dims.update(min=v.min(0).tolist(), max=v.max(0).tolist())
        if kind == 5121:
            dims.update(normalized=True)
        access.append(dims)
        return len(access) - 1

    phase = [
        "Enduring",
        "Earlier",
        "Spill",
        "Bank",
        "Later",
        "Tuft",
        "Grove",
        "Departing",
    ]
    materials = [
        "Stone",
        "Soil",
        "Field",
        "Timber",
        "Metal",
        "Water",
        "Terrain",
        "Plaster",
        "Brick",
        "Bark",
        "Leaf",
        "Marble",
    ]
    triangles = 0
    for mode in np.unique(b.mode[live]):
        for evidence in [0, 1]:
            name = phase[mode] + ("_Record" if evidence else "_Inferred")
            pick = (
                live[b.fpart]
                & (b.mode[b.fpart] == mode)
                & (b.tri.view("i")[:, 7] == evidence)
            )
            prim = []
            for mat in np.unique(b.tri.view("i")[pick, 6]):
                f = b.tri[pick & (b.tri.view("i")[:, 6] == mat)]
                tr = y_up(p[f.view("i")[:, :3]])
                # When an intermediate course is clipped at its current height,
                # a roof edge can have zero area. Buds can also be smaller than
                # one float32 coordinate increment. Emit only actual surfaces.
                edges = tr.astype(np.float64)
                cross = np.cross(edges[:, 1] - edges[:, 0], edges[:, 2] - edges[:, 0])
                area = np.linalg.norm(cross, axis=1)
                if 0 < t < 1:
                    face = area > 0
                    f, tr, cross, area = f[face], tr[face], cross[face], area[face]
                    if not len(area):
                        continue
                    normals = np.float32(cross / area[:, None])
                else:
                    normals = unit(np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]))
                assert (np.linalg.norm(normals, axis=1) > 0.9999).all(), (i, mode, mat)
                triangles += len(f)
                layer = dict(
                    metallicFactor=0.21 if mat == METAL else 0,
                    roughnessFactor=0.195 if mat == LAKE else 0.84,
                )
                material = dict(
                    name=name + "_" + materials[mat],
                    doubleSided=True,
                    pbrMetallicRoughness=layer,
                )
                mats.append(material)
                colors = np.uint8(
                    np.clip(np.c_[f[:, 3:6], np.ones(len(f))] * 255 + 0.5, 0, 255)
                )
                attributes = dict(
                    POSITION=put(tr.reshape((-1, 3)), "p"),
                    NORMAL=put(normals.repeat(3, axis=0), "n"),
                    COLOR_0=put(colors.repeat(3, axis=0), "c", 5121),
                )
                prim.append(dict(attributes=attributes, material=len(mats) - 1))
            if prim:
                nodes.append(dict(name=name, mesh=len(meshes)))
                meshes.append(dict(name=name, primitives=prim))
    eye, aim, lens, *_ = views[i]
    F = unit(V(aim) - eye)
    side = unit(np.cross(F, Z))
    up = np.cross(side, F)
    matrix = np.eye(4)
    matrix[:, :3] = y_up([side, up, -F, eye])
    nodes.append(dict(name="Locked_view", matrix=matrix.ravel().tolist(), camera=0))
    camera = dict(
        type="perspective",
        perspective=dict(
            aspectRatio=16 / 9,
            yfov=2 * math.atan(36.0 / lens * 9 / 32),
            znear=0.085,
            zfar=83000.0,
        ),
    )
    doc = dict(
        asset=dict(version="2.0", generator="Site pairs"),
        scene=0,
        scenes=[dict(nodes=list(range(len(nodes))))],
        cameras=[camera],
        accessors=access,
        bufferViews=views_b,
        materials=mats,
        meshes=meshes,
        nodes=nodes,
        buffers=[dict(byteLength=len(buf))],
    )
    js = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    js += b" " * (-len(js) % 4)
    size = 28 + len(js) + len(buf)
    assert size <= 30_000_000
    path.write_bytes(
        struct.pack("<4sIII4s", b"glTF", 2, size, len(js), b"JSON")
        + js
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )
    print(path.name, len(meshes), triangles, size, flush=True)
    return np.ptp(p[live[b.vpart]], axis=0)


def card(i, t, size):
    title = ja[i] + "・" + ["古代", "現代"][t]
    key = names[i] + "-" + ["then", "now"][t]
    eye, aim, lens, stand, _ = views[i]
    what = [
        "南の段と三つの入口",
        "岩とオリーブの木立",
        "岸の黒い石と船着き場",
        "踊り場と池の石段",
        "楕円を描く連続アーチ",
        "北の入口と客席の弧",
        "三つに分かれた客席と舞台側",
    ][i]
    english = [
        "Southern Steps Jerusalem",
        "Garden of Gethsemane",
        "Sea of Galilee shore",
        "Pool of Siloam",
        "Colosseum Rome",
        "Three Gauls Lyon",
        "Great Theatre Ephesus",
    ][i]
    obj = dict(
        name=key,
        kind="place",
        ja=title,
        words=[ja[i], what, english, ["ancient", "modern"][t]],
        module="scene.py",
        call=f'load("{key}")',
        world=["bible", "modern"][t],
        hours=["day"],
        size_m=np.round(size.astype(float), 4).tolist(),
        ground=f'ground(load("{key}"), x, y) -> z',
        stand=[stand],
        views=[dict(eye=eye, look=aim, lens=lens, hour="day", says=what)],
        clear_m=0.3,
        light={"sun": light(i, t).tolist()},
        never=["測量・遺構の同定", "裏側や見えない室内の復元", "年代や位置の断定"],
        **{
            "from": "Original procedural geometry. MIT. Numerical and visual references in 資料.md."
        },
    )
    save_json(ROOT / (key + ".part.json"), obj)


if __name__ == "__main__":
    for k in sys.argv[1] if len(sys.argv) > 1 else "1234567":
        i = int(k) - 1
        b = Match(i)
        for t, word in enumerate(["then", "now"]):
            size = export(b, t, ROOT / "models" / (names[i] + "-" + word + ".glb"))
            card(i, t, size)
