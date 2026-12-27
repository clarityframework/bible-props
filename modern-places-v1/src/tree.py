from rooms import *


def window_tree():
    # A forked trunk and arching limbs directly outside the bedroom.
    def branch(a, b, r, k):
        a, b = V(a), V(b)
        name = "Canopy" if k < 2 else "Trunk"
        pole(name, "Oak", a, b, r, R(0.147, 0.315), 6 if k < 2 else 11, r * 0.56)
        if k:
            angle = R(0, 6.28)
            for i in range(3):
                d = angle + i * 2.34
                delta = (
                    V([0.61 * cos(d), sin(d), R(-0.62, 0.757)])
                    * R(0.15, 0.31)
                    * 1.31 ** (k - 1)
                )
                branch(b, b + (b - a) * 0.46 + delta, r * 0.619, k - 1)
        else:
            for i in range(8):
                u = R(0, 6.283)
                base = a + R(0.11, 1.12) * (b - a)
                delta = unit([R(-0.82, 0.92), cos(u), sin(u)]) * R(0.106, 0.206)
                v = unit(np.cross(delta, V([1, 0.19, 0.069]))) * R(0.018, 0.038)
                p = V(
                    [
                        base,
                        base + 0.43 * delta + v,
                        base + 0.47 * delta + [0.016, 0, 0],
                        base + 0.44 * delta - v,
                        base + delta,
                    ]
                )
                add(
                    name,
                    "Leaf",
                    p,
                    [[0, 2, 1], [0, 3, 2], [2, 4, 1], [2, 3, 4]],
                    p[:, 1:],
                    V([0.124, 0.217, 0.098]) * R(0.457, 1.47),
                )

    root = V([-6.154, -1.289, 0.32])
    knee = V([-5.86, -0.978, 1.259])
    bough = V([-5.94, 0.221, 1.948])
    spur = V([-5.79, 0.416, 1.219])
    for a, b, r in [
        ([-6.21, -1.44, -0.194], root, 0.154),
        (root, knee, 0.116),
        (knee, bough, 0.088),
        (knee, spur, 0.066),
        (bough, [-6.02, 0.541, 3.27], 0.061),
    ]:
        pole("Trunk", "Oak", a, b, r, 0.213, 12, r * 0.76)
    for parent, tips in [
        (root, [[-5.86, -0.679, 0.814], [-5.823, -1.621, 1.185]]),
        (
            knee,
            [[-5.753, -0.516, 1.911], [-5.873, -1.277, 2.196], [-5.624, -0.084, 0.969]],
        ),
        (spur, [[-5.86, 1.383, 1.257], [-5.753, 0.865, 0.943], [-5.609, 0.295, 1.622]]),
        (
            bough,
            [[-5.714, 1.432, 1.885], [-5.95, 1.017, 2.383], [-6.029, 2.277, 2.046]],
        ),
    ]:
        for q in tips:
            branch(parent, q, 0.032, 3)
