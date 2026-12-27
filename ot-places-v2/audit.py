"""Read the emitted pieces, including draped lengths and body circumferences.
Render data is Z up. GLB reorders the axes. Measurements below precede that step.
"""

import csv
import hashlib
import io
import json
import struct
import tempfile
from pathlib import Path
import numpy as np
from build import SCENES, build, GLB

ROOT = Path(__file__).resolve().parent
DEFAULT = 0.4572


def check(ok, message):
    if not ok:
        raise ValueError(message)


def pathlen(x):
    return np.linalg.norm(np.diff(x, axis=0), axis=1).sum()


def measure(scene, name):
    u = scene.cubit

    def parts(key):
        return [p.p.astype(float) / u for p in scene.parts if p.node == key]

    def span(key, axis):
        return np.ptp(np.concatenate(parts(key)), axis=0)[axis]

    def dims(p):
        return np.ptp(p, axis=0)

    rows = []

    def add(ref, what, target, actual, units="cubit"):
        error = 100 * abs(float(actual) / target - 1)
        check(error <= 1.0, (name, u, what, target, actual))
        rows.append(
            [
                name,
                u if name in ("tent", "temple") else "",
                ref,
                what,
                units,
                target,
                f"{actual:.6f}",
                f"{error:.6f}",
            ]
        )

    def count(ref, key, n):
        add(ref, key, n, scene.counts.get(key, 0), "count")

    def three(ref, label, values, sizes):
        for key, target, value in zip("幅奥高", values, sizes):
            if target:
                add(ref, label + key, target, value)

    add("ours", "物差し人形", 1.70, span("scale-1700mm", 2) * u, "m")
    if name == "tent":
        for ref, key, x, goal, n in [
            ("9", "side-south", 1, 100, 20),
            ("11", "side-north", 1, 100, 20),
            ("12", "west", 0, 50, 10),
            ("14", "east-left", 0, 15, 3),
            ("15", "east-right", 0, 15, 3),
            ("16", "east-entry", 0, 20, 4),
        ]:
            add("Ex 27." + ref, key, goal, span("cloth-" + key, x))
            add("Ex 27.18", key + " 高", 5, span("cloth-" + key, 2))
            add(
                "Ex 27." + ref,
                key + " 柱",
                n,
                sum(p.mat == "acacia" and p.node == "post-" + key for p in scene.parts),
                "count",
            )
        count("Ex 27.9–16", "court-posts", 60)
        for ref, key, n, x in [
            ("18", "south", 20, 1),
            ("20", "north", 20, 1),
            ("22–25", "rear", 8, 0),
        ]:
            group = "boards-" + key if x else "rear-boards"
            boards = parts(group)
            add("Ex 26." + ref, key + " 板数", n, len(boards) / 11, "count")
            for i in range(n):
                size = dims(np.concatenate(boards[i * 11 : i * 11 + 11]))
                add("Ex 26.16", key + str(i + 1) + " 板幅", 1.5, size[x])
                add("Ex 26.16", key + str(i + 1) + " 板高", 10, size[2])
        count("Ex 26.19–25", "sockets", 96)
        count("Ex 26.26–28", "bars", 15)
        count("Ex 26.32", "veil-posts", 4)
        count("Ex 26.37", "front-posts", 5)
        for layer, ref, n, length in [(1, "1–6", 10, 28), (2, "7–11", 11, 30)]:
            tag = "Ex 26." + ref
            count(tag, "layer-" + str(layer), n)
            count(tag, "fasteners-" + str(layer), 50)
            # Centre paths avoid shortening projected onto the floor.
            for j, part in enumerate(
                p for p in scene.parts if p.node == "canopy-" + str(layer)
            ):
                grid = part.p.astype(float).reshape(part.weave_shape) / u
                label = ("亜麻" if layer == 1 else "山羊") + str(j + 1)
                lengths = [pathlen(row) for row in grid]
                add(
                    tag,
                    label + " 横断裁長",
                    length,
                    max(lengths, key=lambda q: abs(q - length)),
                )
                add(tag, label + " 幅", 4, pathlen(grid[:, grid.shape[1] // 2]))
        for i in [3, 4]:
            count("Ex 26.14", "layer-" + str(i), 1)
        for ref, key, goal in [
            ("25.10", "ark", (2.5, 1.5, 1.5)),
            ("25.17", "cover", (2.5, 1.5, 0)),
            ("25.23", "table", (2, 1, 1.5)),
            ("27.1", "bronze-altar", (5, 5, 3)),
            ("30.2", "incense", (1, 1, 2)),
        ]:
            three("Ex " + ref, key, goal, dims(np.concatenate(parts(key))))
        count("Ex 25.37", "lights", 7)
        add(
            "Ex 27.5",
            "火格子上端",
            1.5,
            max(p[:, 2].max() for p in parts("bronze-altar")[4:]),
        )
        count("ours", "camp", 44)
    elif name == "temple":
        house = parts("house")
        # Main lining, inner face of the portal, screen and rear wall.
        w, d, _ = dims(house[0])
        add("1 Kgs 6.2", "本体内幅", 20, w)
        add("1 Kgs 6.2", "本体内奥行", 60, d)
        add("1 Kgs 6.2", "屋根下面", 30, house[8][:, 2].min())
        three("1 Kgs 6.3", "玄関", (20, 10, 0), dims(parts("porch")[0]))
        for j in range(3):
            a = parts("chambers-" + str(j))
            add("1 Kgs 6.6", str(j + 1) + "階脇室幅", 5 + j, dims(a[0])[0])
            add("1 Kgs 6.10", str(j + 1) + "階高さ", 5, dims(a[1])[2])
        middle = house[4][:, 1].mean()
        add("1 Kgs 6.17", "手前の部屋", 40, middle)
        three(
            "1 Kgs 6.20",
            "奥の部屋",
            (20, 20, 20),
            (dims(house[9])[0], d - middle, house[9][:, 2].min()),
        )
        for i in (0, 1):
            h = dims(np.concatenate(parts("great-figures")[i * 16 : i * 16 + 16]))
            add("1 Kgs 6.23", "像の高さ" + str(i), 10, h[2])
            add("1 Kgs 6.24", "翼端間" + str(i), 10, h[0])
            add("1 Kgs 6.24", "片翼" + str(i), 5, h[0] / 2)
            p = parts("shaft")[i].reshape(-1, 65, 3)
            add("1 Kgs 7.15", "青銅柱高" + str(i), 18, dims(p.reshape(-1, 3))[2])
            add("1 Kgs 7.15", "青銅柱周" + str(i), 12, pathlen(p[1]))
            add("1 Kgs 7.16", "柱頭高" + str(i), 5, dims(parts("capital")[24 * i])[2])
            add(
                "1 Kgs 7.19",
                "花弁高" + str(i),
                4,
                dims(parts("capital")[24 * i + 8])[2],
            )
        grid = parts("sea")[0].reshape(-1, 81, 3)
        add("1 Kgs 7.23", "大水盤の外径", 10, dims(grid[9])[0])
        add("1 Kgs 7.23", "大水盤の高", 5, span("sea", 2))
        add("1 Kgs 7.23", "大水盤の胴周", 30, pathlen(grid[7]))
        add(
            "1 Kgs 7.26",
            "縁厚（手幅を1/6と仮定）",
            1 / 6,
            np.linalg.norm(grid[9, 0] - grid[10, 0]),
        )
        for i in range(10):
            cart = parts("carts")[26 * i : 26 * i + 26]
            three(
                "1 Kgs 7.27",
                "台" + str(i + 1),
                (4, 4, 3),
                dims(np.concatenate(cart[:4] + [cart[5]])),
            )
            add("1 Kgs 7.32", "車輪径" + str(i + 1), 1.5, dims(cart[5])[2])
            add("1 Kgs 7.35", "上枠高" + str(i + 1), 0.5, dims(cart[3])[2])
            add("1 Kgs 7.38", "小水盤径" + str(i + 1), 4, dims(parts("basins")[i])[0])
        for k, r, v in [
            ("pillars", 15, 2),
            ("chains", 17, 14),
            ("fruit", 42, 400),
            ("oxen", 25, 12),
            ("stands", 27, 10),
            ("wheels", 30, 40),
            ("basins", 38, 10),
            ("stands-light", 49, 10),
        ]:
            count("1 Kgs 7." + str(r), k, v)
    elif name == "susa":
        add(
            "Iranica III",
            "柱頂",
            20,
            np.concatenate(
                [
                    p.p
                    for p in scene.parts
                    if p.node == "central-36" and p.mat != "cedar"
                ]
            )[:, 2].max(),
        )
        count("Iranica III", "columns", 72)
        count("ours", "texts", 7)
    elif name == "babylon":
        for key, n in [("texts", 2), ("bulls", 8), ("lions", 32), ("dragons", 4)]:
            count("ours", key, n)
    else:
        for key, n in [
            ("columns", 36),
            ("granaries", 28),
            ("bricks", 182),
            ("texts", 7),
        ]:
            count("ours", key, n)
    return rows


def verify_asset(s, name):
    path = ROOT / "assets" / (name + ".glb")
    data = path.read_bytes()
    magic, v, n, j, t = struct.unpack_from("<4s4I", data)
    check(magic == b"glTF" and v == 2 and n == len(data) and n <= 30000000, name)
    doc = json.loads(data[20 : 20 + j])
    check(all("uri" not in d for d in doc["buffers"] + doc["images"]), "external link")
    for m in doc["materials"]:
        k = m["name"]
        p = m["pbrMetallicRoughness"]
        if k in ["gold", "bronze", "silver", "lapis"]:
            check(p["roughnessFactor"] < 0.30 and "normalTexture" in m, k)
            check((p["metallicFactor"] > 0.8) == (k != "lapis"), k)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        clone = Path(temp) / path.name
        GLB(s).write(clone)
        check(data == clone.read_bytes(), "byte comparison " + name)
    return [
        name,
        n,
        len(doc["nodes"]),
        len(doc["materials"]),
        hashlib.sha256(data).hexdigest(),
    ]


def compare(filename, header, rows, save):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(header.split())
    w.writerows(rows)
    path = ROOT / filename
    if save:
        with path.open("x", encoding="utf-8") as fp:
            fp.write(f.getvalue())
    else:
        check(path.read_text(encoding="utf-8") == f.getvalue(), filename + " differs")


def main(save=False):
    rows = []
    checks = []
    for key in SCENES:
        for u in [0.445, DEFAULT, 0.525] if key in ("tent", "temple") else [DEFAULT]:
            s = build(key, u)
            rows.extend(measure(s, key))
            if u == DEFAULT:
                checks.append(verify_asset(s, key))
    compare(
        "dimensions.csv",
        "scene cubit_m source element unit target measured error_percent",
        rows,
        save,
    )
    compare("checks.csv", "scene bytes nodes materials sha256", checks, save)
    print(
        len(rows),
        "measurements. Maximum deviation",
        max(float(r[-1]) for r in rows),
        "percent",
    )


if __name__ == "__main__":
    main()
