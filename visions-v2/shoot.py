from movie import *

# Each line is a pair of views. Tuple format is seconds, eye, target, horizontal FOV and exposure.
plans = {
    "visit": {
        "room": [0.0, 5.966],
        "appear": [1.16, 1.819],
        "depart": [4.216, 4.792],
        "messenger": [
            (3.2, [-2.33, -7, 2.181], [0, 1.64, 3.51], 51, 0.578),
            (3.1, [1.461, -6.4, 2.84], [0, 1.64, 3.57], 62, 0.649),
        ],
        "backlit": [3.0, (2.87, [4.281, -5.65, 1.08], [0.461, 1.739, 3.83], 58, 0.493)],
        "feather": [
            (3.0, [1.65, -1.826, 4.72], [1.85, 1.861, 4.775], 41, 0.474),
            (2.711, [-1.976, -0.76, 4.996], [-1.965, 2.21, 4.815], 44, 0.426),
        ],
    },
    "court": {
        "throne": [3.0, (4.2, [5.281, -9.5, 3.91], [0, 3, 5.722], 68, 0.526)],
        "gold": [
            (1.16, [-3.246, -6.016, 3.759], [0.0, 3.14, 6.792], 58, 0.491),
            (3.63, [4.22, -5.782, 4.263], [6.08, 1.74, 5.011], 57, 0.713),
        ],
        "lamps": [
            (1.526, [0.0, -9.743, 1.67], [0.0, 0.08, 1.039], 54, 0.494),
            (2.71, [4.687, -4.816, 1.87], [1.91, 0, 0.88], 51, 0.544),
        ],
        "river": [
            (4.07, [1.94, -16.94, 3.423], [0.3, -9.18, 0], 56, 0.394),
            (2.88, [3.15, -6.16, 3.022], [0.2, -4.57, 0.022], 58, 0.432),
        ],
        "glass": [
            (2.99, [3.421, -13.46, 1.12], [2.861, -5.139, 0], 61, 0.561),
            (4.361, [-5.151, -9.32, 1.37], [-3.829, -3.24, 0.16], 58, 0.596),
        ],
    },
    "deep": {
        "sea": [0.0, (0.43, [-3.61, -11.12, 2.047], [1.0, 18.0, 0.871], 53, 0.911)],
        "emerge": [2.731, 5.51],
    },
    "doors": {
        "gate": [0.0, 5.236],
        "cloud": [
            (0.92, [-2.0, -16.3, 2.27], [0.0, 1.948, 7.88], 91, 0.781),
            (4.13, [0.0, -12.18, 3.17], [0.0, 2.54, 7.11], 98, 0.618),
        ],
        "stars": [
            (0.83, [-8.0, -5.0, 6.231], [-8.0, 6.0, 11.385], 61, 0.625),
            (3.06, [7.0, -5.1, 4.471], [7.164, 6.084, 6.592], 58, 0.714),
        ],
    },
    "six": {
        "seraph": [3.0, (3.42, [3.458, -5.356, 3.845], [0, 0, 3.131], 66, 0.538)],
        "veil": [
            (3.0, [0.0, -3.85, 2.63], [0.0, -0.706, 3.55], 54, 0.516),
            (3.0, [-2.519, -2.673, 2.485], [-0.016, -0.6, 2.63], 49, 0.639),
        ],
    },
    "four": {
        "creature": [3.0, (3.0, [3.328, -9.631, 3.42], [0.0, 0.0, 2.629], 53, 0.696)],
        "faces": [
            (3.0, [-6.48, -9.81, 2.846], [0.0, 0.0, 3.192], 49, 0.51),
            (3.0, [7.55, 10.68, 3.92], [0.0, 0.16, 3.01], 42, 0.68),
        ],
    },
}
for j, name in enumerate(["lion", "bear", "leopard", "iron"]):
    p, ang, r = track("Wild" + str(j), 5.482)

    def view(dir, targ, angle, exp):
        return (
            5.482,
            p + r * V(dir) @ yaw(ang),
            p + r * V(targ) @ yaw(ang),
            angle,
            exp,
        )

    plans["deep"][name] = [
        view([-0.456, -12.161, 3.32], [0, 0, 3.173], 62, 0.924),
        view([3.17, -9.241, 3.18], [0.0, -1.747, 3.12], 57, 0.852),
    ]


def shoot():
    draft = "--draft" in sys.argv
    dst = ROOT / "work" / "draft" if draft else OUT
    dst.mkdir(exist_ok=True, parents=True)
    rows = []
    for key, groups in plans.items():
        obj = World(key)
        for item, views in groups.items():
            for i, view in enumerate(views):
                path = dst / (item + str(i + 1) + ".jpg")
                t, eye, look, fov, gain = (
                    (view, *camera(key, view)) if isinstance(view, float) else view
                )
                if "--missing" not in sys.argv or not path.exists():
                    a = obj.render(
                        t,
                        eye,
                        look,
                        fov,
                        gain,
                        w=512 if draft else 1152,
                        aa=1 if draft else 3,
                    )
                    Image.fromarray(a).save(path, quality=91)
                rows.append([path.name, key, t, *eye, *look, fov, gain])
            print(item, flush=True)
    if not draft:
        write("views", "image scene second x y z look_x look_y look_z hfov gain", rows)


if __name__ == "__main__":
    shoot()
