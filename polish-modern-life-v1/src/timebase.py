"""Read the supplied 24 Hz translation tracks, or freeze one pose as a portable GLB."""

import json, struct
import numpy as np
from materials import ROOT


def split(path):
    raw = path.read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20 : 20 + n]), raw[20 + n :]


def decode(doc, binpart):
    def fetch(i):
        ac = doc["accessors"][i]
        b = doc["bufferViews"][ac["bufferView"]]
        assert ac["componentType"] == 5126
        return np.frombuffer(
            binpart, "<f", offset=8 + b["byteOffset"], count=b["byteLength"] // 4
        ).reshape(ac["count"], -1)

    tracks = {}
    for animation in doc.get("animations", []):
        for c in animation["channels"]:
            assert c["target"]["path"] == "translation"
            s = animation["samplers"][c["sampler"]]
            assert np.max(abs(fetch(s["input"]).ravel() - np.arange(121) / 24)) < 1e-6
            tracks[doc["nodes"][c["target"]["node"]]["name"]] = fetch(s["output"])
    return tracks


def keys(k):
    d, b = split(ROOT / f"models/{k}.glb")
    return {key: v[:, [0, 2, 1]] * [1, -1, 1] for key, v in decode(d, b).items()}


def freeze(name, out, frames=(0, 20, 40, 60, 80, 100, 119)):
    d, b = split(ROOT / f"models/{name}.glb")
    tracks = decode(d, b)
    out.mkdir(parents=True, exist_ok=True)
    d.pop("animations")
    for i in frames:
        for node in d["nodes"]:
            if node["name"] in tracks:
                node["translation"] = tracks[node["name"]][i].tolist()
        j = json.dumps(d, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        (out / f"{name}-{i:03}.glb").write_bytes(
            struct.pack("<4sIII4s", b"glTF", 2, 20 + len(j) + len(b), len(j), b"JSON") + j + b
        )


if __name__ == "__main__":
    import sys
    from pathlib import Path

    for k in ("ward", "rail"):
        freeze(k, Path(sys.argv[1]))
