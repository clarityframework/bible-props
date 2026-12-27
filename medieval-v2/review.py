"""Scale witnesses on the same geometry. Static repeat and exposure ramp checks."""

from build import *


def reference(at):
    v = Site("Scale", 5, 0, 0, 1)
    a = V(at)
    m = "figure"
    v.oval(a + 1.578 * Z, [0.086, 0.103, 0.122], m)
    v.rod(a + 1.331 * Z, a + 1.502 * Z, 0.061, m)
    v.oval(a + 1.184 * Z, [0.201, 0.122, 0.287], m, power=0.76)
    v.oval(a + 0.893 * Z, [0.168, 0.116, 0.144], m)
    for s in [-1, 1]:
        k = a + X * s * 0.096
        v.rod(k + 0.083 * Z, k + 0.48 * Z, 0.048, m, 12, 0.067)
        v.rod(k + 0.48 * Z, k + 0.906 * Z, 0.073, m, 12, 0.092)
        v.oval(k + 0.04 * Z + 0.059 * Y, [0.061, 0.143, 0.04], m)
        k = a + X * s * 0.203
        v.rod(k + 1.36 * Z, k + 0.25 * s * X * 0.154 + 0.851 * Z, 0.057, m, 12, 0.039)
        v.oval(k + 0.042 * X * s + 0.805 * Z, [0.041, 0.061, 0.082], m)
    bounds = np.concatenate([p.p for p in v.parts])[:, 2]
    assert abs(np.ptp(bounds) - 1.70) < 0.001
    return v


def scale():
    root = path_in_project("tests")
    for kind, eye, target in [
        ("parish", [1.124, -4.945, 1.391], [0, 0, 1.197]),
        ("gothic", [1.801, -7.735, 1.361], [0, 0.093, 1.518]),
    ]:
        s = make(kind)
        n, rise, going, width, c, axis, along = s.stairs[0]
        a = reference([0, 0, 0])
        b = reference([width * 0.246, axis - going * (n - 0.5), -rise * (n - 1)])
        shot = (eye, target, 58, 0)
        im, t = draw(pack(s, a, b), shot, 0, 1920, 2, 5)
        im.save(root / (kind + "_scale.jpg"), quality=90, optimize=True)
        print(kind, t, flush=True)


def blend(a, b, phase):
    # Display-referred exposure ramp, not a new estimate of solar position.
    t = np.clip(phase, 0.0, 1.0)
    return np.rint(a * (1 - t) + b * t).astype(np.uint8)


def stability():
    root = path_in_project("tests")
    s = make("gothic")
    geo = pack(s)
    frames = []
    results = {}
    for h in (0, 1, 2):

        def one():
            return np.asarray(draw(geo, s.shots["inside"], h, 384, 2, 4, s.lights)[0])

        first = one()
        d = int(np.abs(first.astype(int) - one()).max())
        assert d == 0
        frames.append(first.astype("f"))
        results["static_" + str(h)] = [d, round(float(first.mean()), 3)]
    for h in (0, 1, 2):
        a, b = frames[h], frames[(h + 1) % 3]
        assert np.abs(a - b).mean() > 4
        prev = a
        worst = 0
        for k in range(1, 193):
            frame = blend(a, b, k / 192).astype("f")
            worst = max(worst, int(np.abs(frame - prev).max()))
            prev = frame
        assert worst <= 2
        results["ramp_" + str(h)] = worst
    (root / "light.json").write_text(json.dumps(results, indent=1) + "\n")
    print(results, flush=True)


if __name__ == "__main__":
    stability()
    scale()
