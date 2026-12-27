"""Use the matching body generator from the wardrobe at the pinned revision."""

from pathlib import Path
import os, sys, json
import numpy as np

root = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(os.environ["WEAR"]) / "src"))
import assemble, mesh, fit

out = root / "out" / "cast"
out.mkdir(exist_ok=True, parents=True)
for name in ("crook", "wool", "pasture", "caravan", "linen"):
    m = assemble.build(
        name, "sit" if name == "wool" else "stand", 12 if name == "wool" else 0
    )
    assert fit.Audit().contact(True) == 0
    mesh.save(out / (name + ".glb"))
    (out / (name + ".json")).write_text(
        json.dumps(
            dict(
                hands={k: (np.array(h) * m.scale).tolist() for k, h in m.hands.items()},
                joints=(m.p * m.scale).tolist(),
            ),
            allow_nan=False,
        )
    )
