import numpy as np
from src.intersection import Surface
from build import height


def triangle_check(stage):
    meshes = stage.mesh

    def tree(parts):
        vs = []
        fs = []
        p = 0
        for n, m, v, f in parts:
            vs.append(v[:, :3])
            fs.append(f + p)
            p += len(v)
        return Surface(np.vstack(fs)).update(np.vstack(vs))

    body = tree(q for q in meshes if q[0].startswith("Body."))
    clothes = tree(q for q in meshes if q[0].startswith("robe."))
    scenery = tree(q for q in meshes if not q[0].startswith(("robe.", "Body.")))
    hits = [a.hits(b)[0] for a, b in [(body, clothes), (body, scenery), (clothes, scenery)]]
    base = dict(storm="wharf.paving", tomb="ground", candle="room.planks")[stage.key]
    _, _, v, f = next(q for q in meshes if q[0].startswith(base))
    _, _, s, _ = next(q for q in meshes if q[0].startswith("robe.Soles"))
    errors = []
    for sign in [-1, 1]:
        feet = s[(s[:, 0] - stage.data["foot"][0]) * sign > 0, :3]
        low = feet[feet[:, 2] < feet[:, 2].min() + 0.0006]
        dy = [(z - height(v, f, x, y)) * 1000 for x, y, z in low]
        errors += dy
    return [*hits, len(errors), round(float(np.min(errors)), 5), round(float(np.max(errors)), 5)]


if __name__ == "__main__":
    from stage import make, keys

    for k in keys:
        print(k, triangle_check(make(k)), flush=True)
