"""Two flaked faces around a thick core. Irregular shoulders leave pointing visible."""

from mason import np, V, pos
from stone import hull_faces
from mesh import unit

CORNERS = V(
    [
        [-1, -0.45],
        [-0.72, -0.95],
        [0.19, -1],
        [0.82, -0.88],
        [1, -0.37],
        [0.942, 0.53],
        [0.584, 0.98],
        [-0.164, 1],
        [-0.771, 0.866],
        [-0.98, 0.33],
    ]
)


def flake(s, along, left, width, axis, base, height, d):
    rnd = s.field.uniform
    drift = rnd(-0.127, 0.127)
    ring = CORNERS * rnd(0.831, 1.071, CORNERS.shape)
    ring[:, 1] += drift * ring[:, 0]
    ring /= np.max(abs(ring), axis=0)
    shape = []
    for sign in [-1, 1]:
        edge = ring * rnd(0.942, 1.0, (10, 1))
        core = ring * rnd(0.55, 0.81, (10, 1))
        layer = np.vstack([edge, core])
        depths = np.r_[rnd(0.017, 0.033, 10), rnd(0.0005, 0.009, 10)]
        layer[:, 0] = left + width * (0.5 + 0.501 * layer[:, 0])
        layer[:, 1] = base + height * (0.5 + 0.497 * layer[:, 1])
        shape.extend(pos(along, x, axis + sign * (d * 0.5 - v), z) for (x, z), v in zip(layer, depths))
    q = V(shape)
    f = hull_faces(q)
    p = s.parts[-1]
    p.p = q.astype("f")
    p.f = f.astype("i")
    # Use face-aligned normals on the split centre, turning at each shoulder.
    c = pos(along, left + width / 2, axis, base + height / 2)
    r = pos(along, width, d, height)
    dirs = (q - c) / r
    a = int(not along)
    dirs[:, a] *= np.where(np.arange(len(q)) % 20 >= 10, 14.0, 2.38)
    p.n = unit(dirs).astype("f")
