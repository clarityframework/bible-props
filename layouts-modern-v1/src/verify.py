"""Test actual triangle contacts, light, camera and floor fit in public layout files."""

from publish import *

sys.path.insert(0, str(ROOT))
import reader
from test_reader import tests


def rooted():
    for k in ("grass", "pine"):
        v = library[k + "_v"]
        f = library[k + "_f"]
        seen = v[:, 2] == 0
        while True:
            previous = seen.sum()
            seen[f[seen[f].any(1)]] = True
            if previous == seen.sum():
                break
        assert seen.all(), (k, int((~seen).sum()))
        print(k, seen.sum(), "rooted")


def seat_test(objects):
    from check import Surface

    count = 0
    for m, v, f in objects:
        if m.get("pose") != "seated":
            continue
        seat = next(
            (w, g)
            for n, w, g in objects
            if n["kind"] in ("car", "cutcar") or n["role"] == "座面の前縁"
        )
        fixed = Surface(seat[1]).update(seat[0][:, :3])
        actor = Surface(f)
        assert fixed.hits(actor.update(v[:, :3]))[0] == 0
        # Verify contact at the hips without counting contact at the soles.
        n, ids = fixed.hits(actor.update(v[:, :3] - Z * 0.001), 500)
        h = v[f[ids[:, 1]], 2].mean(1)
        assert n > 0 and np.any((h > 0.385) & (h < 0.613)), (m["id"], n)
        count += 1
    return count


def verify():
    tests()
    rooted()
    records = reader.records()
    region = json.loads((ROOT / "measurements.json").read_text())
    maxfoot = 0
    maxgap = 0
    allpairs = 0
    nlamps = 0
    grips = 0
    near = 1.0e10
    for i, (shot, met) in enumerate(zip(records, region, strict=True)):
        assert (
            met["id"] == shot["id"]
            and min(met["layers"]) > 0
            and met["layers"][0] <= 1 / 3
        )
        q = build(i // 5, i % 5)
        q["title_safe"] = shot["title_safe"]
        assert q == shot, shot["id"]
        c = shot["camera"]
        a = shot["light"]
        p = parts(shot, True)
        n = len(p)
        allpairs += n * (n - 1) // 2
        grips += seat_test(p)
        nlamps += len(a["locals"])
        errors, gap = audit(shot)
        assert not errors, (shot["id"], errors)
        maxgap = max(gap, maxgap)
        m, v, f = p[-1]
        assert abs(np.ptp(v[:, 2]) - 1.7) < 0.00001
        if shot["chosen"]:
            data = json.loads(
                (ROOT / ("modern-" + shot["id"] + ".part.json")).read_text()
            )
            assert card(shot) == data
            for x, y, yaw in data["stand"]:
                assert [x, y] == m["at_m"][:2] and yaw == m["yaw_deg"]
                for side in [-1, 1]:
                    foot = v[(v[:, 0] - x) * side > 0, :3]
                    idx = np.argmin(foot[:, 2])
                    xx, yy, z = map(float, foot[idx])
                    g = abs(z - reader.level(shot, xx, yy))
                    assert g <= 0.01, (shot["id"], g)
                    maxfoot = max(g, maxfoot)
            assert data["views"][0]["eye"] == c["eye"]
        # Check projection, actual centre ray and short rays within the gate.
        forward = V(c["forward"])
        right = unit(np.cross(forward, Z))
        d = V(c["focus_m"]) - V(c["eye"])
        gate = d * c["lens_mm"] / 36 / (d @ forward)
        uv = [0.5 + right @ gate, 0.5 - V(c["up"]) @ gate * 16 / 9]
        assert np.max(np.abs(V(uv) - c["focus_uv"])) < 0.00004, (shot["id"], uv)
        cam, hold = prepare(shot)
        eye = np.float32(c["eye"])
        for u in [-0.12, 0, 0.12]:
            for t in [-0.07, 0, 0.07]:
                dir = np.float32(
                    unit(forward * c["lens_mm"] / 36 + u * right + t * V(c["up"]))
                )
                assert lib.visible(eye.ctypes.data, dir.ctypes.data, 0.344), (
                    shot["id"],
                    "blocked",
                )
        im = draw(shot, 160, 1)
        l = stats(shot, im)
        assert min(l) > 0 and l[0] <= 1 / 3, (shot["id"], l)
        depth = im[45, 80, 5]
        center = int(im[45, 80, 4])
        assert center < 0 or p[center][0]["layer"] != "front", (
            shot["id"],
            "foreground",
        )
        near = min(near, float(depth))
        print(
            shot["id"],
            round(float(depth), 2),
            "sky" if center < 0 else p[center][0]["kind"],
            round(float(np.linalg.norm(d)), 3),
            flush=True,
        )
    assert grips == 15
    print(
        "pairs",
        allpairs,
        "foot mm",
        maxfoot * 1000,
        "support mm",
        maxgap * 1000,
        "seated",
        grips,
        "lamps",
        nlamps,
        "centre depth",
        near,
    )


if __name__ == "__main__":
    verify()
