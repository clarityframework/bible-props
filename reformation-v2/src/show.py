from view import *
from objects import ITEMS, X

L[3] = [
    [-0.96, 0.29, 0.82],
    [1.25, 1.052, 0.793],
    [0.447, 0.413, 0.389],
    [0.23, 0.315, 0.54],
    [0.75, 0.9, 1.2],
    0.78,
    0.005,
]


def aim(name, eye, at, deg, mode=4, files=None):
    shots[name] = (files or [name.split("-")[0]], eye, at, deg, mode)


for key, z, reach in zip(
    ITEMS,
    [0.005, 0.132, 0.176, 0.152, 0.044, 0.006, 0.03, 0.048],
    [0.136, 0.48, 0.56, 0.512, 0.155, 0.214, 0.336, 0.642],
):
    for i in (0, 1):
        pos = V(
            [
                0.338
                if key == "chain" and not i
                else (0.119 if key == "chain" else 0.0),
                0.013 if key == "spectacles" else 0,
                z,
            ]
        )
        dirs = [[0.42, -1.26, 0.544], [-0.77, -0.601, 1.111]]
        if key in ["letter", "spectacles", "chain", "pocket"]:
            dirs = [[-0.06, -0.76, 1.223], [0.51, -1.133, 0.601]]
        eye = pos + V(dirs[i]) * reach
        a, b = [74, 62] if key == "chain" else [58, 57]
        if key == "chain" and i:
            eye = pos + V(dirs[i]) * 0.421
        if key == "quill":
            eye += X * 0.077 + V([0, 0.053, 0.079])
            pos += X * 0.043
        aim(key + "-" + str(i), eye, pos, [a, b][i], 3, [key, "desk"])
aim("en", [-0.003, -0.09, 0.7], [0, 0, 0], 63, 3, ["pages"])
aim("de", [1.097, -0.09, 0.7], [1.1, 0, 0], 63, 3, ["pages"])
aim("en-detail", [0, -0.112, 0.429], [0, 0.055, 0], 51, 3, ["pages"])
aim("de-detail", [1.101, -0.123, 0.424], [1.1, 0.055, 0], 51, 3, ["pages"])


def plates(path, keys, w=576, aa=2, ao=4):
    path.mkdir(exist_ok=True, parents=True)
    for key in keys:
        a = picture(key, w, aa, ao, frame.get(key, 0))
        Image.fromarray(a).save(path / (key + ".jpg"), quality=95, subsampling=0)
        print(key, flush=True)


aim("shop-0", [-2.81, -3.46, 1.71], [0.12, -0.228, 1.467], 71, 4, ["shop", "press"])
aim("shop-1", [2.93, -2.6, 2.235], [-0.644, 0.05, 1.418], 83, 4, ["shop", "press"])
aim("case", [2.32, -0.673, 1.835], [1.87, 0.307, 0.979], 67, 4, ["shop"])
aim("press-0", [-1.73, -2.96, 1.51], [0, -0.345, 1.211], 82, 4, ["shop", "press"])
aim("press-1", [-0.963, -1.919, 1.427], [0, -0.936, 1.082], 58, 4, ["shop", "press"])
aim("cell-0", [1.38, -2.153, 1.603], [-0.384, 0.471, 1.22], 78)
aim("cell-1", [-1.673, -1.89, 1.32], [0.12, 0.74, 1.186], 80)
aim("lecture-0", [2.694, -3.83, 2.197], [-0.3, 1, 1.214], 71)
aim("lecture-1", [-2.78, -0.455, 1.72], [0.084, 1.707, 1.541], 75)
aim("tower-0", [1.279, -2.36, 1.643], [-0.361, 0.688, 1.228], 74)
aim("tower-1", [-1.363, -0.811, 1.65], [-0.577, 0.458, 0.893], 63)
aim("supper-0", [2.631, -2.93, 1.53], [-0.284, 0.273, 1.181], 78)
aim("supper-1", [-2.84, -1.71, 1.778], [0.46, 0.12, 0.867], 66)
aim("gaol-0", [1.58, -2.12, 1.436], [-0.41, 0.47, 1.118], 85)
aim("gaol-1", [-1.56, -2.094, 1.268], [0.479, 0.84, 0.946], 72)
frame = {"shop-0": 0, "shop-1": 174, "press-0": 163, "press-1": 176}
aim("steps-0", [-3.35, -11.52, 2.593], [0.054, 0, 3.176], 67, 5)
aim("steps-1", [-1.68, -2.016, 2.912], [-0.408, 0, 2.65], 53, 5)
aim("market-0", [1.591, -6.594, 1.625], [-0.729, 3.397, 3.25], 99, 1)
aim("market-1", [-6.238, -3.174, 1.549], [0.433, 3.831, 2.206], 85, 1)
aim("wharf-0", [-4.136, -8.345, 2.813], [-0.189, 0.883, 1.166], 73, 5)
aim("wharf-1", [0.02, 0.088, 1.503], [0.513, 1.314, 1.008], 67, 5)
if __name__ == "__main__":
    plates(ROOT / "work/first", sys.argv[1:] or shots)
