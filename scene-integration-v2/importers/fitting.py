"""Save just the matching body from the same build as the garment."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[1]) / "src"))
import assemble, mesh

for key in sys.argv[2:]:
    assemble.build(key)
    for g in list(mesh.parts):
        if not g.startswith("Body."):
            del mesh.parts[g]
    print(key, list(mesh.parts))
    mesh.save(Path("work") / (key + "_fit.glb"))
