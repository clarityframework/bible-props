"""Measure even sheet contacts against all triangles in the visible meshes."""

import sys, os
from pathlib import Path
import numpy as np
from collections import Counter
from readback import decode

sys.path.append(str(Path(os.environ["WEAR"]) / "src"))
from check import Surface


def soup(nodes, selector):
    pt = []
    faces = []
    labels = []
    offset = 0
    for name, g in nodes.items():
        if selector(name):
            for v, f in g.values():
                pt.append(v[:, :3])
                faces.append(f + offset)
                offset += len(v)
                labels.extend([name] * len(f))
    return Surface(np.vstack(faces)).update(np.vstack(pt)), np.array(labels)


def contacts(nodes):
    world = soup(nodes, lambda n: not n.startswith("Actor_"))
    actors = sorted({n.split("_")[1] for n in nodes if n.startswith("Actor_")})
    players = []
    for a in actors:
        prefix = "Actor_" + a + "_"
        human = soup(nodes, lambda n: n.startswith(prefix + "Body_"))
        dress = soup(nodes, lambda n: n.startswith(prefix + "Robe_"))
        players.append((human, dress))
    hits = 0

    def test(x, y):
        a, al = x
        b, bl = y
        count, idx = a.hits(b, 2000)
        if count:
            for pair, amount in Counter(
                zip(al[idx[:, 0]], bl[idx[:, 1]])
            ).most_common():
                w = np.nonzero((al[idx[:, 0]] == pair[0]) & (bl[idx[:, 1]] == pair[1]))[
                    0
                ]
                p = a.v[a.faces[idx[w, 0]]].reshape(-1, 3)
                print(*pair, amount, np.round(p.min(0), 4), np.round(p.max(0), 4))
        return count

    for i, (a, b) in enumerate(players):
        hits += test(a, b) + test(a, world) + test(b, world)
        for c, d in players[:i]:
            hits += test(a, c) + test(b, c) + test(a, d) + test(b, d)
    return hits


if __name__ == "__main__":
    total = 0
    for arg in sys.argv[1:]:
        hit = contacts(decode(Path(arg))[0])
        total += hit
        print(Path(arg).name, hit, flush=True)
    assert total == 0, total
