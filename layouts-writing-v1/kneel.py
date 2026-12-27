"""Freeze a single posture from the costume library before reducing it."""

import os, sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(os.environ["WEAR"]) / "src"))
import assemble, mesh, fit

(here / "out").mkdir(exist_ok=True)
m = assemble.build("grey_monk_down", "kneel", 60)
assert fit.Audit().contact(True) == 0
mesh.save(here / "out/kneel.glb")
for key in ("worker_1350", "child_1350"):
    m = assemble.build(key, "stand", 0)
    assert fit.Audit().contact(True) == 0
    mesh.save(here / "out" / (key + ".glb"))
