"""Check explicit calls, real GLB triangles, proxy soles, cameras and motion."""

import sys, json, math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from match import *
from export import save_json
from scene import load, ground


def visible(o, d, limit):
    p = np.ascontiguousarray(o, "f")
    q = np.ascontiguousarray(unit(d), "f")
    return engine().visible(p.ctypes.data, q.ctypes.data, limit) == 1


def first(o, d):
    lo = 0.0
    hi = 1e4
    for j in range(32):
        mid = (lo + hi) * 0.5
        if visible(o, d, mid):
            lo = mid
        else:
            hi = mid
    return hi


def mannequin(x, y, z, yaw):
    """1.70 m solid of revolution sections and two foot pads in world coordinates."""
    mode = spin(yaw * pi / 180).T
    O = V([x, y, z])
    feet = []
    for sign in [-1, 1]:
        xy = V([sign * 0.107, 0.021, 0.0])
        for off in [
            [0.0, 0.0, 0],
            [-0.047, -0.098, 0],
            [0.047, -0.098, 0],
            [-0.047, 0.115, 0],
            [0.047, 0.115, 0],
        ]:
            feet.append(O + (xy + off) @ mode)
    sections = []
    for h in np.linspace(0.035, 1.7, 51):
        w, d = (
            np.interp(
                h,
                [0, 0.17, 0.51, 0.89, 1.16, 1.4, 1.51, 1.63, 1.7],
                [0.166, 0.16, 0.17, 0.19, 0.2, 0.219, 0.087, 0.084, 0.037],
            ),
            0.115,
        )
        ring = O + V([0, 0, h]) + np.c_[circle(12) * [w, d], np.zeros(12)] @ mode
        sections.append(ring)
    return V(feet), V(sections)


def parts(b, i, t):
    key = names[i] + "-" + ["then", "now"][t]
    meta = json.loads((ROOT / (key + ".part.json")).read_text())
    assert (
        meta["module"] == "scene.py"
        and meta["call"] == f'load("{key}")'
        and meta["kind"] == "place"
    )
    part = load(json.loads(meta["call"][5:-1]))
    # These are the triangles in the saved file, not the designer's bounding boxes.
    m = part["meta"]
    v = np.vstack([x for _, x in part["triangles"]]).reshape((-1, 3))
    assert part["path"].stat().st_size < 30000000
    # Require identical positions and order after unpacking every material. This
    # also catches any stale GLB that happens to have the same extents.
    pose, live = b.pose(t)
    tags = b.tri.view("i")
    group = b.mode[b.fpart]
    offset = 0
    for mode in np.unique(group[live[b.fpart]]):
        for known in [0, 1]:
            mask = (group == mode) & (tags[:, 7] == known)
            for mat in np.unique(tags[mask, 6]):
                pts = pose[tags[mask & (tags[:, 6] == mat), :3]].reshape((-1, 3))
                assert np.array_equal(pts, v[offset : offset + len(pts)]), key
                offset += len(pts)
    assert offset == len(v)
    assert abs(np.ptp(v, axis=0) - meta["size_m"]).max() < 0.003
    assert np.allclose(meta["light"]["sun"], light(i, t))
    cam = camera(i, t)
    inv = V(m["nodes"][-1]["matrix"]).reshape(4, 4)[:, :3][:, [0, 2, 1]] * [1, -1, 1]
    assert np.allclose(
        inv, np.stack([cam[6:9], cam[9:12], -cam[3:6], cam[:3]]), atol=1.0e-6
    )
    vf = m["cameras"][0]["perspective"]["yfov"]
    assert abs(0.5 * 9 / 16 / math.tan(vf * 0.5) - cam[15]) < 1.0e-6
    # Feed the actual GLB back to the same ray tests.
    tri = np.zeros((len(v) // 3, 8), dtype="i")
    tri[:, :3] = np.arange(len(v)).reshape(-1, 3)
    v = np.ascontiguousarray(v, "f")
    engine().setup(len(v), v.ctypes.data, len(tri), tri.ctypes.data)
    maxgap = 0
    for x, y, yaw in meta["stand"]:
        z = ground(part, x, y)
        feet, human = mannequin(x, y, z, yaw)
        assert abs(np.ptp(np.vstack([feet, human.reshape(-1, 3)])[:, 2]) - 1.7) < 1.0e-6
        for pt in feet:
            diff = abs(first(pt + 0.28 * Z, -Z) - 0.28)
            maxgap = max(maxgap, diff)
            assert diff <= 0.01, (key, pt, diff)
        for r in human:
            centre = r.mean(0)
            for d in r - centre:
                assert visible(centre, d, np.linalg.norm(d)), (key, centre, d)
        for p in human[0]:
            assert visible(p, Z, 1.665), (key, p)
    clear = []
    for view in meta["views"]:
        o = V(view["eye"])
        d = unit(V(view["look"]) - o)
        assert (
            np.allclose(o, cam[:3])
            and np.allclose(d, cam[3:6])
            and abs(view["lens"] / 36 - cam[15]) < 1e-6
        )
        for x in [-0.15, 0, 0.15]:
            for y in [-0.08, 0, 0.08]:
                ray = unit(d + (x * cam[6:9] + y * cam[9:12]) / cam[15])
                length = first(o, ray)
                assert length > max(
                    meta["clear_m"], 0.179 * np.linalg.norm(V(view["look"]) - o)
                ), (key, x, y, length)
                clear.append(length)
        assert clear[4] < 9000, (key, clear)
    return dict(
        file=key,
        bytes=part["path"].stat().st_size,
        triangles=len(tri),
        foot_mm=round(1000 * maxgap, 4),
        view_min_m=round(min(clear), 4),
    )


def mark(b, i):
    eye = V(views[i][0])
    cam = camera(i, 0)
    fixed = (b.mode == KEEP)[b.vpart]
    material = np.asarray([p[5] in (STONE, BRICK, MARBLE) for p in b.items])[b.vpart]
    ids = np.nonzero(fixed & material)[0]
    xy = projection(i, b.p0[ids])
    r = b.p0[ids] - eye
    ids = ids[(np.abs(xy - [960, 540]) < [920, 514]).all(1) & (r @ cam[3:6] > 0)]
    ids = np.random.default_rng(764 + i).permutation(ids)[:3800]
    for t in [0.0, 1.0, 0.32, 0.64, 0.82]:
        b.set(t)
        visible_ids = []
        for idx in ids:
            d = b.p0[idx] - eye
            if visible(eye, d, np.linalg.norm(d) - 0.002):
                visible_ids.append(idx)
        ids = np.int32(visible_ids)
    assert len(ids) >= 3, (i, len(ids))
    # Farthest-point sampling avoids placing every marker on one block.
    selected = [ids[0]]
    pixels = projection(i, b.p0[ids])
    dist = np.full(len(ids), 1.0e8)
    for k in range(15):
        pix = projection(i, b.p0[selected[-1]])
        dist = np.minimum(dist, np.linalg.norm(pixels - pix, axis=1))
        if np.max(dist) < 12:
            break
        selected.append(ids[np.argmax(dist)])
    assert len(selected) >= 3, (i, len(selected))
    fixed_ids = np.flatnonzero(fixed & material)
    assert np.array_equal(b.pose(1)[0][fixed_ids], b.p0[fixed_ids])
    ref = projection(i, b.p0[selected])
    worst = 0
    sun = []
    for n in range(168):
        t = n / 167
        assert np.array_equal(camera(i, t)[:12], cam[:12])
        p, m = b.pose(t)
        assert m[b.vpart[selected]].all()
        assert np.array_equal(p[fixed_ids], b.p0[fixed_ids])
        worst = max(
            worst, float(np.linalg.norm(ref - projection(i, p[selected]), axis=1).max())
        )
        q = light(i, t)
        sun.append(math.atan2(q[1], q[0]))
    assert worst <= 3 and (np.diff(np.unwrap(sun)) < 0).all()
    return dict(
        site=names[i],
        frames=168,
        stone_vertices=len(fixed_ids),
        max_px=worst,
        sun_arc_deg=round(float(np.ptp(np.unwrap(sun)) * 180 / pi), 5),
        corners_m=b.p0[selected].round(5).astype(float).round(5).tolist(),
        pixels=ref.round(2).tolist(),
    )


if __name__ == "__main__":
    for k in sys.argv[1] if len(sys.argv) > 1 else "1234567":
        i = int(k) - 1
        b = Match(i)
        result = [parts(b, i, t) for t in [0, 1]]
        print(result, flush=True)
        motion = mark(b, i)
        print(names[i], len(motion["corners_m"]), motion["max_px"], flush=True)
        save_json(
            ROOT / "checks" / (names[i] + ".json"),
            dict(parts=result, registration=motion),
        )
