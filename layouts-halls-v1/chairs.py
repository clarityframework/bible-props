"""Extend the existing models with furnishing and seated figures."""

import json
import struct

import numpy as np
from scipy.spatial.transform import Rotation


def add_furniture(root, bag, add, mesh, layout, score, combine):
    hall = layout("hall", 200, 137)[0]
    motions = score(hall, 3, np.arange(4) / 24, "quiet")
    for i, index in enumerate([6, 23, 25, 44, 57, 64, 77, 81, 82, 97, 103, 110]):
        p = hall[index].copy()
        p[38] = 0.456
        p[34] = 0
        pose = motions[0, index].copy()
        pose[10:16] = [-0.113, 0.453, 0, 0.113, 0.453, 0]
        v, f, _ = mesh(p, pose, 3, 0, 1)
        v[:, 6:9] = v[:, 6:9] ** 0.82
        add("sit" + str(i), v, f, 0.03)
        # The underside of the cloth is compressed at the seat, rising toward the edge.
        q = bag["sit" + str(i) + "_v"]
        facing = (q[:, 2] > 0.4556) & (q[:, 2] < 0.459) & (q[:, 1] < 0.262)
        v = q[facing]
        lift = 0.019 * (
            1 - np.exp(-((v[:, 0] / 0.139) ** 2 + ((v[:, 1] - 0.045) / 0.131) ** 2))
        )
        q[facing, 2] = 0.456 + lift - lift.min()
    src = root / "constantinople"
    origin = json.loads((src / "hall/seats.json").read_text())[0]
    tint = {
        "Bronze": [0.85, 0.465, 0.117],
        "Timber": [0.301, 0.113, 0.036],
        "Leather": [0.436, 0.049, 0.088],
        "Fibre": [0.634, 0.366, 0.154],
        "Ink": [0.053, 0.036, 0.021],
        "Red_clay": [0.245, 0.084, 0.032],
        "Charcoal": [0.052, 0.031, 0.014],
    }
    for mode in ["hall/Hall", "cell/Cell"]:
        b = (src / (mode + ".glb")).read_bytes()
        n = struct.unpack_from("<I", b, 12)[0]
        g = json.loads(b[20 : 20 + n])
        block = memoryview(b)[28 + n :]

        def arr(k):
            a = g["accessors"][k]
            v = g["bufferViews"][a["bufferView"]]
            cols = {"VEC3": 3, "VEC4": 4, "SCALAR": 1}[a["type"]]
            dtype = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[
                a["componentType"]
            ]
            return np.frombuffer(
                block,
                dtype,
                a["count"] * cols,
                v.get("byteOffset", 0) + a.get("byteOffset", 0),
            ).reshape(-1, cols)

        names = {
            "Seat_L1_01": "hallseat",
            "Imperial_seat": "throne",
            "Reed_pen": "reed",
            "Inkwell": "inkpot",
        }
        for m in g["meshes"]:
            if m["name"] not in names:
                continue
            key = names[m["name"]]
            parts = []
            for p in m["primitives"]:
                a = p["attributes"]
                mat = g["materials"][p["material"]]["name"]
                faces = arr(p["indices"]).reshape(-1, 3)
                v = np.c_[
                    arr(a["POSITION"]),
                    arr(a["NORMAL"]),
                    np.tile(tint[mat], (len(arr(a["POSITION"])), 1)),
                ].astype("f")
                r = Rotation.from_euler("x", 90, degrees=True)
                v[:, :3] = r.apply(v[:, :3])
                v[:, 3:6] = r.apply(v[:, 3:6])
                angle = 0
                if key == "hallseat":
                    angle = np.pi - origin["rotation_z_radians"]
                if key == "throne":
                    angle = np.pi
                r = Rotation.from_euler("z", angle)
                v[:, :3] = r.apply(v[:, :3])
                v[:, 3:6] = r.apply(v[:, 3:6])
                parts.append((v, np.c_[faces, np.full(len(faces), 2, "i")].astype("i")))
            v, f = combine(parts)
            v[:, :2] -= v[:, :2].mean(0)
            add(
                key,
                v,
                f,
                dict(hallseat=0.015, throne=0.016, reed=0.001, inkpot=0.003)[key],
                False,
            )
