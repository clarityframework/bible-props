"""Freeze a take without touching any geometry, reading the actual GLB keys."""

import struct, json, sys
from pathlib import Path
import numpy as np
from mesh import ROOT


def poses(folder, root=ROOT):
    folder.mkdir(exist_ok=True, parents=True)
    for job in ("tablet", "seal"):
        raw = (root / "models" / (job + ".glb")).read_bytes()
        n = struct.unpack_from("<I", raw, 12)[0]
        doc = json.loads(raw[20 : 20 + n])
        binary = raw[20 + n :]
        (seq,) = doc.pop("animations")
        (ch,) = seq["channels"]
        assert ch["target"]["path"] == "translation"
        node = doc["nodes"][ch["target"]["node"]]
        assert "KHR_lights_punctual" in node["extensions"]
        sm = seq["samplers"][ch["sampler"]]

        def track(key):
            acc = doc["accessors"][sm[key]]
            b = doc["bufferViews"][acc["bufferView"]]
            return np.frombuffer(
                binary,
                dtype="<f4",
                offset=8 + b.get("byteOffset", 0),
                count=b["byteLength"] // 4,
            ).reshape(acc["count"], -1)

        t = track("input").ravel()
        xyz = track("output")
        decl = json.loads((root / "layouts" / (job + ".json")).read_text())["lamps"][0][
            "path"
        ]
        assert np.allclose(t, np.arange(121) / 24)
        assert np.allclose(xyz[:, [0, 2, 1]] * [1, -1, 1], decl, rtol=0, atol=1.0e-7)
        for i in [0, 16, 33, 51, 68, 85, 102, 119]:
            node["translation"] = xyz[i].tolist()
            chunk = json.dumps(doc, separators=(",", ":")).encode()
            chunk += b" " * (-len(chunk) % 4)
            header = struct.pack(
                "<4sIII4s",
                b"glTF",
                2,
                20 + len(chunk) + len(binary),
                len(chunk),
                b"JSON",
            )
            (folder / f"{job}_{i:03d}.glb").write_bytes(header + chunk + binary)


if __name__ == "__main__":
    poses(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT)
