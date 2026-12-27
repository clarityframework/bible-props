"""Bake selected exact samples of the delivered, rigid-node glTF animation."""

import argparse
import json
import struct
from pathlib import Path
import numpy as np
from materials import ROOT


def keys(path):
    data = path.read_bytes()
    (size,) = struct.unpack_from("<I", data, 12)
    asset = json.loads(data[20 : 20 + size])
    binary = data[20 + size :]

    def raw(j):
        acc = asset["accessors"][j]
        buf = asset["bufferViews"][acc["bufferView"]]
        assert acc["componentType"] == 5126
        return np.frombuffer(
            binary[8 + buf.get("byteOffset", 0) :][: buf["byteLength"]], "<f4"
        ).reshape(acc["count"], -1)

    tracks = {}
    (sequencer,) = asset.pop("animations")
    for ch in sequencer["channels"]:
        pair = sequencer["samplers"][ch["sampler"]]
        target = ch["target"]
        a = raw(pair["input"])
        assert np.allclose(a[:, 0], np.arange(121) / 24)
        tracks[target["node"]] = target["path"], raw(pair["output"])
    return asset, tracks, binary


def frames(dst, src):
    dst.mkdir(parents=True, exist_ok=True)
    for name in ("cloister", "nave"):
        scene, tracks, binary = keys(src / "models" / (name + ".glb"))
        for i in [0, 17, 34, 51, 68, 85, 102, 119]:
            for node, (field, sequence) in tracks.items():
                scene["nodes"][node][field] = sequence[i].tolist()
            blob = json.dumps(scene, separators=(",", ":")).encode()
            blob += b" " * (-len(blob) % 4)
            header = struct.pack(
                "<4sIII4s", b"glTF", 2, 20 + len(blob) + len(binary), len(blob), b"JSON"
            )
            (dst / f"{name}-{i:03d}.glb").write_bytes(header + blob + binary)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--root", type=Path, default=ROOT)
    a = p.parse_args()
    frames(a.folder, a.root)
