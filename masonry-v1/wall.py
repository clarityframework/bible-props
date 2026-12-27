"""Solid, watertight, metric wall from a shared mortar relief field. glTF uses Y up."""

from bond import Wall, kinds
from surfaces import bake, encode
import json, struct, argparse
from pathlib import Path
import numpy as np


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1.0e-15)


def panels(c, height):
    w, h, t = c.w, c.h, c.thick
    H, W = height.shape
    far = c.lod == "far"
    count = 900 if far else 32700
    n = int(np.sqrt(count * w / h))
    m = int(np.sqrt(count * h / w))
    bands = [(0, h)] if not c.span else [(0, c.sill), (c.sill, c.spring), (c.spring, h)]
    x0 = [0, w] if not c.span else [0, c.l, c.u, w]

    def field(x, z):
        u = (x + t) / (w + 2 * t)
        v = 1 - z / h
        i = np.clip((u * W).astype(int), 0, W - 1)
        j = np.clip((v * H).astype(int), 0, H - 1)
        d = height[j, i]
        return d, np.stack((u, v), axis=-1)

    # Assemble both exposed faces on identical XZ coordinates. Only the depth changes.
    V = []
    F = []
    UV = []
    offset = 0
    for col, (left, right) in enumerate(zip(x0, x0[1:])):
        for a, b in bands:
            if b - a < 1.0e-5 or col == 1 and a == c.sill:
                continue
            nx = max(1, round(n * (right - left) / w))
            nz = max(1, round(m * (b - a) / h))
            if col == 1 and c.arch and a == c.spring:
                nx = max(10, nx)
            u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1))
            x = left + u * (right - left)
            z = a + (b - a) * v
            if col == 1 and c.arch and a == c.spring:
                # Insert a semicircular constraint in a regular bed. Keep the projected
                # triangles close to isotropic so that the grazing light follows the bond.
                from scipy.spatial import Delaunay

                theta = np.linspace(0, np.pi, nx + 1)
                arc = np.column_stack((c.mid + c.r * np.cos(theta), a + c.r * np.sin(theta)))
                pts = np.column_stack([x.ravel(), z.ravel()])
                keep = np.linalg.norm(pts - [c.mid, a], axis=1) > c.r + 0.31 * min(
                    (b - a) / nz, c.span / nx
                )
                keep |= (pts[:, 1] > a) & ((pts[:, 0] == left) | (pts[:, 0] == right))
                pts = np.vstack([arc, pts[keep]]).round(9)
                idx = Delaunay(pts).simplices
                # Only triangles on the void side have three arc vertices.
                idx = idx[(idx > nx).any(1)]
                assert np.all(np.bincount(idx.ravel(), minlength=len(pts)))
                F.append(offset + idx)
                offset += len(pts)
                V.append(pts)
                continue
            # Rounding welds independently evaluated seam positions before sampling.
            x = x.round(9)
            z = z.round(9)
            V.append(np.stack([x, z], axis=-1).reshape(-1, 2))
            idx = offset + np.arange(u.size).reshape(u.shape)
            offset += u.size
            p, q, r, s = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
            F.extend(
                [np.stack([p, q, r], axis=-1).reshape(-1, 3), np.stack([r, s, p], axis=-1).reshape(-1, 3)]
            )
    xz, inv = np.unique(np.vstack(V), axis=0, return_inverse=True)
    f = inv.ravel()[np.vstack(F)]
    x, z = xz.T
    d, uv = field(x, z)
    if far:
        d = 0.28 * d
    else:
        # Integrate physical depth over the mesh footprint. Optical grain is stored separately.
        accum = d.astype(float)
        for j in range(19):
            r = 0.012 * np.sqrt((j + 0.5) / 19)
            a = j * 2.39996323
            accum += field(x + r * np.cos(a), z + r * np.sin(a))[0]
        d = (accum / 20) * 0.83
    front = np.column_stack((x, -d, z))
    back = np.column_stack((x, t + d * 0.7, z))
    A = xz[f[:, 1]] - xz[f[:, 0]]
    B = xz[f[:, 2]] - xz[f[:, 0]]
    assert np.all(A[:, 0] * B[:, 1] > A[:, 1] * B[:, 0]), "fold in face"
    yield front, uv, f
    yield back, uv, f[:, ::-1]
    # Each unmatched directed edge is the rim of an opening or the outer boundary.
    edge = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    _, ind, sizes = np.unique(np.sort(edge, axis=1), axis=0, return_counts=True, return_index=True)
    assert sizes.max() == 2
    rim = edge[ind[sizes == 1]]
    p = front[rim]
    q = back[rim]
    verts = np.stack((p[:, 0], q[:, 0], q[:, 1], p[:, 1]), axis=1)
    xx = verts[:, :, 0]
    zz = verts[:, :, 2]
    X = xx.copy()
    Z = zz.copy()
    Y = np.array([0, 1, 1, 0])[None, :]

    def put(mask, x, z):
        X[mask] = np.broadcast_to(x, X.shape)[mask]
        Z[mask] = np.broadcast_to(z, Z.shape)[mask]

    def eq(v, a):
        return np.max(np.abs(v - a), axis=1) < 0.00001

    put(eq(xx, 0), -t * Y, zz)
    put(eq(xx, w), w + t * Y, zz)
    put(eq(zz, 0), xx, 0.4 * t * Y)
    put(eq(zz, h), xx, h - t * 0.43 * Y)
    if c.span:
        face = (zz.max(1) <= c.spring + 1.0e-5) & (zz.min(1) >= c.sill - 1.0e-5)
        inset = c.bed * (0.08 + 0.74 * Y)
        put(face & eq(xx, c.l), c.l - inset, zz)
        put(face & eq(xx, c.u), c.u + inset, zz)
        if c.window:
            put(eq(zz, c.sill), xx, c.sill - 0.016 - Y * 0.104)
        if not c.arch:
            put(eq(zz, c.spring), xx, c.spring + 0.02 + Y * 0.162)
        else:
            mask = (
                (zz.mean(1) > c.spring) & (zz.max(1) < h - 1.0e-6) & (xx.mean(1) > c.l) & (xx.mean(1) < c.u)
            )
            scale = 1 + inset / c.r
            put(mask, (xx - c.mid) * scale + c.mid, (zz - c.spring) * scale + c.spring)
    _, UV = field(X, Z)
    idx = np.arange(len(verts) * 4).reshape(-1, 4)
    yield verts.reshape(-1, 3), UV.reshape(-1, 2), np.vstack([idx[:, [0, 1, 2]], idx[:, [0, 2, 3]]])


def frame(v, uv, f):
    a, b, c = v[f].transpose(1, 0, 2)
    u, t, s = uv[f].transpose(1, 0, 2)
    e, h = b - a, c - a
    face = np.cross(e, h)
    N = np.zeros_like(v)
    T = np.zeros_like(v)
    B = np.zeros_like(v)
    d = t - u
    l = s - u
    den = d[:, 0] * l[:, 1] - d[:, 1] * l[:, 0]
    if np.any(np.abs(den) < 1.0e-14):
        raise ValueError("degenerate UV")
    tangent = (e * l[:, 1:] - h * d[:, 1:]) / den[:, None]
    bitan = (h * d[:, :1] - e * l[:, :1]) / den[:, None]
    for ix in f.T:
        np.add.at(N, ix, face)
        np.add.at(T, ix, tangent)
        np.add.at(B, ix, bitan)
    N = unit(N)
    T = unit(T - N * np.sum(N * T, axis=1, keepdims=True))
    sign = np.where((np.cross(N, T) * B).sum(1) < 0, -1.0, 1.0)
    return N, T, sign


def export(c, path, data):
    color, nmap, height = data[:3]
    buf = bytearray()
    parts = []
    access = []
    prims = []
    images = []

    def block(s):
        buf.extend(bytes(-len(buf) % 4))
        parts.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(s)))
        buf.extend(s)
        return len(parts) - 1

    def put(a, pos=False):
        idx = a.ndim == 1
        a = a.astype("<u4" if idx else "<f4")
        meta = dict(
            bufferView=block(a.tobytes()),
            componentType=5125 if idx else 5126,
            count=len(a),
            type="SCALAR" if idx else "VEC" + str(a.shape[1]),
        )
        parts[-1]["target"] = 34963 if idx else 34962
        if pos:
            meta.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        access.append(meta)
        return len(access) - 1

    def up(x):
        return x[:, [0, 2, 1]] * [1, 1, -1]

    tris = 0
    for v, uv, f in panels(c, height):
        n, t, s = frame(v, uv, f)
        attrs = dict(
            POSITION=put(up(v), True),
            NORMAL=put(up(n)),
            TEXCOORD_0=put(uv),
            TANGENT=put(np.column_stack([up(t), s])),
        )
        prims.append(dict(attributes=attrs, indices=put(f.ravel()), material=0))
        tris += len(f)
    if tris > (5000 if c.lod == "far" else 150000):
        raise ValueError(("face limit", tris))
    for im, name, q in [(color, "face", 94), (nmap, "normal", 92)]:
        images.append(dict(bufferView=block(encode(im, q)), name=name, mimeType="image/jpeg"))
    mat = dict(
        name=c.kind,
        pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=0.91),
        normalTexture=dict(index=1),
    )
    head = dict(
        asset=dict(version="2.0", generator="Bond / metric masonry"),
        buffers=[dict(byteLength=len(buf))],
        bufferViews=parts,
        accessors=access,
        materials=[mat],
        images=images,
        samplers=[dict(wrapS=33071, wrapT=33071, minFilter=9987, magFilter=9729)],
        textures=[dict(source=i, sampler=0) for i in range(2)],
        meshes=[dict(primitives=prims, name=c.kind)],
        nodes=[dict(mesh=0)],
        scenes=[dict(nodes=[0])],
        scene=0,
    )
    s = json.dumps(head, separators=(",", ":")).encode()
    s += b" " * (-len(s) % 4)
    buf.extend(bytes(-len(buf) % 4))
    size = len(s) + len(buf) + 28
    if size > 30000000:
        raise ValueError(("byte limit", size))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(
        struct.pack("<4sIII4s", b"glTF", 2, size, len(s), b"JSON")
        + s
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )
    return tris, size


def resolution(c):
    scale = 1 if c.lod == "near" else 0.2
    return round(scale * min(6360, 5560 * np.sqrt(0.5 * (c.w + 2 * c.thick) / c.h)))


def build(c, path):
    return export(c, path, bake(c, resolution(c)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kind", choices=kinds, default=kinds[0])
    for k in ("w", "h", "thick", "age", "door", "window"):
        p.add_argument("--" + k, type=float, default=getattr(Wall, k))
    p.add_argument("--seed", type=int, default=5)
    p.add_argument("--arch", action="store_true")
    p.add_argument("--finish", choices=["bare", "lime", "earth"], default="bare")
    p.add_argument("--lod", choices=["near", "far"], default="near")
    p.add_argument("path", type=Path)
    a = vars(p.parse_args())
    dest = a.pop("path")
    try:
        c = Wall(**a)
        tri, size = build(c, dest)
    except ValueError as e:
        p.error(str(e))
    print(dest, tri, "triangles", size, "bytes")


if __name__ == "__main__":
    main()
