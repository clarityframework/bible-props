"""Test every exported sample of each moving mesh against the fixed meshes."""

from surface import soup, contacts
from readback import decode
from mesh import ROOT
from freeze import keys
import json
import numpy as np


def sweep(k):
    path = ROOT / "models" / (k + ".glb")
    document, tracks, _ = keys(path)
    moving = {document["nodes"][idx]["name"] for idx in tracks}
    nodes = decode(path, 0, library=True)[0]
    assert contacts(nodes) == 0
    # The check on the initial pose covers each pair that shares one transform.
    # The independent track test checks that these rotations really coincide.
    fixed = {}
    for group in ("Body", "Robe", "World"):
        fixed[group] = soup(
            nodes,
            lambda n: (
                n not in moving
                and (
                    ("_" + group + "_") in n
                    if group != "World"
                    else not n.startswith("Actor_")
                )
            ),
        )[0]
    scans = 0
    for i in range(121):
        src = decode(path, i / 24, library=True)[0]
        for tag, other in (("Body", "Robe"), ("Robe", "Body")):
            actor = soup(src, lambda n: n in moving and ("_" + tag + "_") in n)[0]
            for obj in (other, "World"):
                hit = actor.hits(fixed[obj])[0]
                assert hit == 0, (k, i, tag, obj, hit)
                scans += 1
    print(k, scans, "sampled pairs", flush=True)
    return scans


if __name__ == "__main__":
    for k in ("cell", "well"):
        assert sweep(k) == 484
