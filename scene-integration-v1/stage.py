"""Local joins and read-back checks. X right, +Y away from front camera, +Z up."""

import ctypes as C

import numpy as np

from parts import ROOT, vector
from shapes import core, legs, shoe, tablet


def ptr(a):
    return C.c_void_p(a.ctypes.data)


def relation(a, b, height=0.0, span=0.0):
    if not hasattr(relation, "fn"):
        fn = C.CDLL(str(ROOT / "contact.so")).relation
        fn.restype = C.c_double
        fn.argtypes = (
            [C.c_int, C.c_void_p, C.c_void_p] * 2 + [C.c_double] * 3 + [C.c_void_p]
        )
        relation.fn = fn
    ids = np.zeros(2, "i")
    for p in [a, b]:
        if not (
            p.v.shape[1] == 15
            and p.v.dtype == np.float32
            and p.f.shape[1] == 4
            and p.f.dtype == np.int32
            and p.f.flags.c_contiguous
            and p.v.flags.c_contiguous
        ):
            raise ValueError(p.name)
    result = relation.fn(
        len(a.f),
        ptr(a.v),
        ptr(a.f),
        len(b.f),
        ptr(b.v),
        ptr(b.f),
        height,
        span,
        0.00001,
        ptr(ids),
    )
    if ids[0] < 0:
        return result, "", ""
    return result, a.names(ids[0]), b.names(ids[1])


def settle(a, b, height, span=0.054):
    dz, k, source = relation(a, b, height, span)
    if not k or abs(dz) > span:
        raise ValueError((a.name, b.name, "no bearing", height, dz))
    # 1.5 micrometres suppresses float32 edge ambiguity at a coincident contact.
    dz += 0.0000015
    b.offset([0, 0, dz])
    trial = relation(a, b, height, span)
    if abs(trial[0]) > 0.00001:
        raise ValueError((a.name, b.name, trial))
    return {
        "surface": k,
        "patch": source,
        "shift_mm": round(1000 * dz, 5),
        "error_mm": round(abs(trial[0]) * 1000, 6),
    }


def contacts(a, b):
    if np.any(a.bounds[0] > b.bounds[1]) or np.any(a.bounds[1] < b.bounds[0]):
        return
    hit, u, v = relation(a, b)
    if hit:
        raise ValueError(f"cut {a.name}/{u} × {b.name}/{v}")


class Assembly:
    def __init__(self, lib, row, work=ROOT / "work"):
        self.lib = lib
        self.row = row
        self.parts = {}
        self.checks = []
        self.work = work
        self.name = row["id"]
        self.room = self.parts["room"] = lib.get(row["room"])
        self.eye = vector(row["eye"])
        self.look = vector(row["look"])
        self.lamps = self.room.lamps or [
            vector(s).tolist() for s in row["lamps"].split("|") if s
        ]
        self.placements = []
        self.actors = []
        for cmd in row["items"].split("|"):
            if cmd:
                self.item(*cmd.split())
        for j, cmd in enumerate(row["people"].split("|")):
            if cmd:
                self.figure(j, *cmd.split())
        if not self.actors:
            raise ValueError("missing figure")

    def add(self, k, p, host, level, action="set"):
        if k in self.parts:
            raise ValueError(k)
        contact = settle(self.parts[host], p, level)
        for q in self.parts.values():
            contacts(q, p)
        self.parts[k] = p
        self.checks.append(
            dict(scene=self.name, key=k, host=host, operation=action, **contact)
        )
        return contact["shift_mm"] / 1000

    def item(self, k, asset, host, x, y, z, h):
        x, y, z, h = map(float, (x, y, z, h))
        if asset.startswith("tile:"):
            stem = asset.split(":")[1]
            if asset not in self.lib.cache:
                self.lib.cache[asset] = tablet(self.work / "tiles" / stem)
            p = self.lib.cache[asset]
        else:
            p = self.lib.get(asset)
        q = p.place([x, y, z, h], k)
        dz = self.add(k, q, host, z)
        self.placements.append(
            {
                "key": k,
                "source": asset,
                "host": host,
                "xyz": [x, y, z + dz],
                "degrees": h,
            }
        )

    def figure(self, j, mode, host, x, y, z, h, seat):
        if mode not in ("stand", "sit"):
            raise ValueError(mode)
        x, y, z, h, seat = map(float, (x, y, z, h, seat))
        name = "gauge" + str(j)
        sitting = mode == "sit"
        limbs = []
        zz = []
        notes = []

        def place(part, tag, level=None, support="room"):
            q = part.place([x, y, 0, h], name + "." + tag)
            delta = 0.0
            if level is not None:
                stat = settle(self.parts[support], q, level)
                notes.append(
                    dict(
                        scene=self.name, key=q.name, host=support, operation=tag, **stat
                    )
                )
                delta = stat["shift_mm"] / 1000
            for p in self.parts.values():
                contacts(p, q)
            limbs.append(q)
            return delta

        for s in [-1, 1]:
            sole = shoe(s, 0.373 if sitting else 0)
            sole.offset([0, 0, z])
            zz.append(z + place(sole, "foot" + str(s), z))
        hip = seat if sitting else max(zz) + 0.806
        hip += place(core(hip, sitting), "body", hip if sitting else None, host)
        if sitting and not 0.36 <= hip - max(zz) <= 0.49:
            raise ValueError(("seat", hip, zz))
        place(legs(hip, zz, sitting), "legs")
        self.checks.extend(notes)
        for q in limbs:
            self.parts[q.name] = q
        self.actors.append(
            {
                "name": name,
                "pose": mode,
                "base": [x, y, z],
                "degrees": h,
                "soles": zz,
                "seat": hip if sitting else None,
                "standing_m": 1.70,
                "top": hip + 0.894,
            }
        )

    def describe(self):
        return {
            "name": self.name,
            "room": self.room.name,
            "placements": self.placements,
            "actors": self.actors,
            "lamps": self.lamps,
            "nodes": {k: list(v.nodes) for k, v in self.parts.items()},
            "camera": {
                "eye": list(self.eye),
                "look": list(self.look),
                "lens": float(self.row["lens"]),
            },
            "checks": self.checks,
        }
