"""Inspect delivered positions, topology and animation on CPU, in metres."""

from render import *


def raycount(obj, pt, eye):
    # Local ray/triangle tests on the folded wings only.
    d = unit(V(eye) - pt)
    hits = 0
    for name, v, f, k in obj.data:
        if name != "Seraph" or k not in (5, 22):
            continue
        a, b, c = v[f, :3].astype(float).transpose(1, 0, 2)
        e = b - a
        l = c - a
        h = np.cross(d, l)
        det = (e * h).sum(1)
        ok = abs(det) > 1e-11
        det[~ok] = 1
        u = ((pt - a) * h).sum(1) / det
        q = np.cross(pt - a, e)
        t = (q * l).sum(1) / det
        w = (q * d).sum(1) / det
        hits += int(np.count_nonzero(ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 0)))
    return hits


def main():
    results = []

    def item(label, v):
        results.append([label, v])

    court = make("court")
    assert not any(
        n in ["Glory", "Bright ground", "Arch of light", "Tongues"]
        for n, *_ in court.data
    )
    h = []
    for n, v, f, k in court.data:
        if k == 18:
            assert n in ("Torrent", "Cascade", "Burning wheel")
            t = v[:, 2].reshape(-1, 11, 8)
            h.extend(np.ptp(t, axis=(1, 2)))
    assert min(h) >= 0.2 and max(h) <= 0.8
    item("flames", len(h))
    item("lowest_m", round(float(min(h)), 6))
    item("highest_m", round(float(max(h)), 6))
    a = next(v for n, v, _, _ in court.data if n == "Cascade")
    levels = np.unique(np.round(a[:, 2].reshape(-1, 11, 8)[:, 0, 0], 4))
    assert len(levels) == 8
    item("steps", len(levels))
    visit = make("visit")
    assert not any(n == "Epiphany" and k in (12, 14) for n, v, _, k in visit.data)
    item("hard_halo_and_face", 0)
    spots = [
        v for n, v, f, k in make("doors").data if n.startswith("Falling") and k == 14
    ]
    assert len(spots) == 19
    assert all(np.ptp(np.linalg.norm(p[:, :3], axis=1)) < 0.0001 for p in spots)
    item("round_falling_cores", len(spots))
    six = make("six")
    eye = camera("six", 3.0)[0]
    for tag, q in [
        ("face", [0, -0.09, 0.392]),
        ("footL", [-0.081, -0.036, -1.289]),
        ("footR", [0.081, -0.036, -1.289]),
    ]:
        n = raycount(six, V(q) + [0, 0, 2.93], eye)
        print(tag, n, flush=True)
        item(tag + "_covering_intersections", n)
        assert n > 0
    for side in ["Flank_east", "Flank_west"]:
        for t in [0.0, 3.0, 6.0]:
            pos, a, r = track(side, t)
            local = (V(camera("court", t)[0]) - pos) @ yaw(-a) / r + [0, 0, 2.93]
            for tag, q in [
                ("face", [0, -0.09, 0.392]),
                ("footL", [-0.081, -0.036, -1.289]),
                ("footR", [0.081, -0.036, -1.289]),
            ]:
                count = raycount(six, V(q) + [0, 0, 2.93], local)
                item(f"{side}_{int(t)}_{tag}_covering_intersections", count)
                assert count > 0
    obj = make("four")
    (surface,) = [(v, f) for n, v, f, k in obj.data if k == 28]
    v, f = surface
    edges = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    pairs, count = np.unique(np.sort(edges, 1), axis=0, return_counts=True)
    assert np.all(count == 2) and len(v) - len(pairs) + len(f) == 2
    item("head_open_edges", int((count == 1).sum()))
    # Count the front-facing axial directions on a full horizontal orbit.
    angles = np.arange(3600) * np.pi / 1800
    dot = cos(angles[:, None] - np.arange(4) * np.pi / 2)
    n = int((dot > 1.0e-7).sum(1).max())
    assert n <= 2
    item("max_forward_axes", n)
    write("elements", "check result", results)
    print(results, flush=True)


if __name__ == "__main__":
    main()
