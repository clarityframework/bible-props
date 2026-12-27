"""Reference figures belong only to the inspection pictures, never to the transferable mesh."""

from render import *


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


def seat_check():
    s = reference(CHAIR - 0.282 * Z)
    # Retain neck, head and torso, turn to face the court. Rebuild the folded limbs.
    s.parts = s.parts[:4]
    for p in s.parts:
        p.p[:, 2] += 0.282 - 0.337
    m = "figure"
    for a in (-1, 1):
        hip = CHAIR + [0.091 * a, 0.011, 0.556]
        knee = CHAIR + [0.114 * a, -0.415, 0.477]
        ankle = CHAIR + [0.121 * a, -0.431, 0.081]
        s.rod(hip, knee, 0.083, m, 12, 0.074)
        s.oval(knee, [0.077, 0.077, 0.083], m)
        s.rod(knee, ankle, 0.074, m, 12, 0.047)
        s.oval(ankle + [0, -0.052, -0.041], [0.06, 0.137, 0.04], m)
        shoulder = CHAIR + [0.186 * a, -0.004, 0.964]
        elbow = CHAIR + [0.171 * a, -0.086, 0.698]
        wrist = CHAIR + [0.133 * a, -0.334, 0.643]
        s.rod(shoulder, elbow, 0.052, m, 12, 0.044)
        s.rod(elbow, wrist, 0.046, m, 12, 0.033)
        s.oval(wrist, [0.036, 0.076, 0.033], m)
    return s


if __name__ == "__main__":
    s = make()
    path = directory("out")
    for label, camera, figures in [
        (
            "portal",
            ([3.412, -6.814, 1.566], [0, 0.047, 1.872], 66),
            [reference([-0.693, 0.032, 0.147]), reference([0.698, -1.247, 0])],
        ),
        (
            "steps",
            ([-2.621, -6.087, 1.596], [-5.272, -2.371, 1.108], 63),
            [reference([-6.039, -3.697, 0.157]), seat_check()],
        ),
    ]:
        image, t = draw(pack(s, *figures), camera, 1, 1920, 2, 4)
        image.save(path / ("scale_" + label + ".jpg"), quality=92, optimize=True)
        print(label, round(t, 3), flush=True)
