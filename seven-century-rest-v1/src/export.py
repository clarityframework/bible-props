"""Write one camera and light preset to a portable GLB. Python stdlib only."""

import argparse
import json
import math
import struct
from pathlib import Path

from views import ANGLES, HOURS, OIL, SHOTS

ROOT = Path(__file__).resolve().parent.parent


def gltf(v):
    x, y, z = v
    return [x, z, -y]


def unit(v):
    length = math.hypot(*v)
    return [x / length for x in v]


def cross(a, b):
    return [a[i - 2] * b[i - 1] - a[i - 1] * b[i - 2] for i in range(3)]


def matrix(origin, forward):
    # glTF camera and directional light both look down the local -Z axis.
    f = unit(forward)
    r = unit(cross(f, [0, 0, 1]))
    u = cross(r, f)
    return [*gltf(r), 0, *gltf(u), 0, *gltf([-t for t in f]), 0, *gltf(origin), 1]


def swing(doc, tail, seconds):
    # One complete open/close cycle in the local hinge frame.
    frames = max(3, round(24 * seconds) + 1)

    def accessor(values, fmt, field):
        raw = b"".join(struct.pack("<" + fmt, *row) for row in values)
        off = len(tail) - 8
        tail.extend(raw)
        doc["bufferViews"].append(dict(buffer=0, byteOffset=off, byteLength=len(raw)))
        entry = dict(
            bufferView=len(doc["bufferViews"]) - 1, componentType=5126, count=frames, type=field
        )
        if field == "SCALAR":
            entry.update(min=[0], max=[seconds])
        doc["accessors"].append(entry)
        return len(doc["accessors"]) - 1

    times = accessor([[seconds * j / (frames - 1)] for j in range(frames)], "f", "SCALAR")
    animation = dict(name="OpenClose", channels=[], samplers=[])
    for i, n in enumerate(doc["nodes"]):
        if "hingeDegrees" not in n.get("extras", {}):
            continue
        hand = n["extras"]["hand"]
        quats = []
        for j in range(frames):
            a = hand * math.radians(27.5 * (1 - math.cos(2 * math.pi * j / (frames - 1))))
            quats.append([0, math.sin(a), 0, math.cos(a)])
        rotations = accessor(quats, "4f", "VEC4")
        animation["channels"].append(
            dict(sampler=len(animation["samplers"]), target=dict(node=i, path="rotation"))
        )
        animation["samplers"].append(dict(input=times, output=rotations, interpolation="LINEAR"))
        n["rotation"] = quats[0]
    assert animation["channels"]
    doc["animations"] = [animation]
    doc["buffers"][0]["byteLength"] = len(tail) - 8
    struct.pack_into("<I", tail, 0, len(tail) - 8)


def export(shot, animated=False):
    place, eye, target, lens, hour = SHOTS[shot]
    direction, key, fill, sky, oil, _, _, exposure, fog = HOURS[hour]
    data = (ROOT / "models" / (place + ".glb")).read_bytes()
    n = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + n])
    scene = doc["scenes"][doc["scene"]]
    tail = bytearray(data[20 + n :])
    ext = "KHR_lights_punctual"
    lights = doc.setdefault("extensions", {}).setdefault(ext, dict(lights=[]))["lights"]
    if ext not in doc.setdefault("extensionsUsed", []):
        doc["extensionsUsed"].append(ext)
    for i, lamp in enumerate(lights):
        lamp["intensity"] *= oil * math.pi / 2
        if shot in OIL:
            lamp["intensity"] *= OIL[shot][i]
    for mat in doc["materials"]:
        if mat["name"] == "WickLight":
            mat["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] = 12 * oil
    for n in doc["nodes"]:
        if "rotation" in n and shot in ANGLES:
            a = math.radians(ANGLES[shot] * n["extras"]["hand"])
            n["rotation"] = [0, math.sin(a / 2), 0, math.cos(a / 2)]
    scene["extras"] = {
        "preset": shot,
        "valleyFog": fog,
        "ambientLinearRGB": fill,
        "skyLinearRGB": sky,
        "exposureScale": exposure,
    }

    def node(name, **fields):
        scene["nodes"].append(len(doc["nodes"]))
        doc["nodes"].append(dict(name=name, **fields))

    doc["cameras"] = [
        dict(
            name=shot,
            type="perspective",
            perspective=dict(
                aspectRatio=16 / 9, yfov=2 * math.atan(36 * 9 / 32 / lens), znear=0.015, zfar=550
            ),
        )
    ]
    node("Camera_" + shot, camera=0, matrix=matrix(eye, [a - b for a, b in zip(target, eye)]))

    def light(name, color, energy, **pose):
        k = max(color)
        if k * energy <= 0:
            return
        index = len(lights)
        lights.append(
            dict(
                name=name,
                type="directional" if "matrix" in pose else "point",
                color=[c / k for c in color],
                intensity=k * energy * math.pi,
            )
        )
        node(name, extensions={ext: {"light": index}}, **pose)

    light("Key", key, 1, matrix=matrix([0, 0, 10], [-v for v in direction]))
    if animated:
        swing(doc, tail, 4)
    raw = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    raw += b" " * (-len(raw) % 4)
    total = 20 + len(raw) + len(tail)
    assert total < 30_000_000
    dest = ROOT / "out" / (shot + ".glb")
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, total, len(raw), b"JSON") + raw + tail)
    print(dest.name, total, "bytes", len(lights), "lights")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("shots", nargs="+")
    parser.add_argument("--swing", action="store_true")
    args = parser.parse_args()
    for shot in args.shots:
        export(shot, args.swing)
