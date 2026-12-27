"""Compare the exported geometry with the unedited release, including placements."""

import hashlib
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

from check import require
from fronts import houses, yaw
from parts import LABELS, ROOT, Geometry

ref = ROOT / "baseline.json"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def summary(g):
    groups = {}
    for name, mat, v, f in g.meshes:
        sig = digest(
            np.round(v * 1e6).astype("<i8").tobytes() + f.astype("<u4").tobytes()
        )
        groups.setdefault(name, []).append(sig)
    return {
        "nodes": g.nodes,
        "tris": g.tris,
        "dims": g.size.round(6).tolist(),
        "file": digest(g.path.read_bytes()),
        "shapes": groups,
    }


def freeze(base):
    snap = {
        p.stem: summary(Geometry(p.stem, base))
        for p in sorted((base / "scenes").glob("*.glb"))
    }
    with zipfile.ZipFile(base / "preview/print.zip") as z:
        movie = digest(z.read(next(n for n in z.namelist() if n.endswith("pull.mp4"))))
    data = {
        "models": snap,
        "movie": movie,
        "tracks": {
            k: digest((base / k).read_bytes()) for k in ["grips.csv", "motion.csv"]
        },
    }
    ref.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def changed(a, b):
    return sorted(
        k for k in a.keys() | b.keys() if Counter(a.get(k, [])) != Counter(b.get(k, []))
    )


BOOKS = "binding boss edge fillet foil fore-edge leaves raised-bands spine text tooled "
POST = "cord crease die ferrule flower fold handle lap rolled-edge stamp turn-in wax "
STREET = "diagonals facade fascia knob ridge-board tiles "
ALLOW = {
    "tower": BOOKS + POST + "bridge frame lens rivet wire",
    "cell": BOOKS + "stool",
    "shop": BOOKS + "binding-string case-back paper-stack ream shelf-return stock",
    "market": BOOKS + STREET + "awning stall-tie",
    "wharf": BOOKS
    + STREET
    + "bale bolt cord crease flap linen overlap padding selvage tucked turned-edge",
    "lecture": BOOKS
    + "board-field board-trim bulb disc inlay lettering orbits orbs post rule sand",
    "supper": BOOKS + "bowl lip shelf-return",
    "pocket": BOOKS,
    "chain": BOOKS,
    "letter": POST,
    "seal": POST,
}


def near(x, y):
    return abs(x - y) < 0.000005


def points(g, k):
    return np.vstack([v for n, _, v, _ in g.meshes if n == k])


def supports(g):
    raw = g.name
    stack = []
    for name, _, v, _ in g.meshes:
        if name in ("board", "stock", "type-shelf", "shelf", "ledge"):
            stack.extend(v.reshape(-1, 24, 3))

    def hit(base, top):
        # Flat bearing surfaces. Reject a coincident level with disjoint plan footprints.
        if not near(base[:, 2].min(), top[:, 2].max()):
            return False
        from scipy.spatial import ConvexHull

        a = top[top[:, 2] > top[:, 2].max() - 1e-6, :2]
        hull = ConvexHull(a).equations
        p = base[base[:, 2] < base[:, 2].min() + 1e-6, :2]
        # Rotated sheets may share a face without a corner inside the lower sheet.
        if np.linalg.matrix_rank(p - p[0]) < 2:
            return np.any(np.all(p @ hull[:, :2].T + hull[:, 2] <= 0.000005, axis=1))
        axes = np.vstack([hull, ConvexHull(p).equations])[:, :2]
        x = a @ axes.T
        y = p @ axes.T
        return bool(
            np.all(
                np.minimum(x.max(0), y.max(0))
                >= np.maximum(x.min(0), y.min(0)) - 0.000005
            )
        )

    def check(base):
        require(
            any(hit(base, x) for x in stack), raw, "support", base.min(0), base.max(0)
        )
        stack.append(base)

    count = 0
    for n in ["padding", "bale"] if raw == "wharf" else []:
        check(points(g, n))
        count += 1
    for v in points(g, "binding").reshape(-1, 972, 3):
        check(v)
        count += 1
    if raw == "wharf":
        v = points(g, "flap")
        centre = v[(abs(v[:, 0] - 0.485) < 0.101) & (abs(v[:, 1] - 1.305) < 0.137)]
        require(near(centre[:, 2].min(), points(g, "binding")[:, 2].max()), "cloth gap")
        count += 1
    if raw in {"cell", "tower", "lecture"}:
        z = 1.4325 if raw == "lecture" else 0.81
        v = points(g, "edge")
        require(
            near(points(g, "binding")[:972, 2].min(), z)
            and v[:, 2].min() > z + 0.01
            and points(g, "text")[:, 2].min() > z + 0.01,
            raw,
        )
        # Seven interior and one outer leaf per half. Verify the exposed edges meet the stitched sides.
        sides = points(g, "leaves")[:3136]
        from scipy.spatial import cKDTree

        tree = cKDTree(sides)
        for data in [v, points(g, "text")]:
            for leaf in data.reshape(-1, 20, 29, 3):
                rim = np.vstack([leaf[0], leaf[-1], leaf[:, 0], leaf[:, -1]])
                require(tree.query(rim)[0].max() < 0.000005, raw, "leaf")
    if raw == "tower":
        for n in sorted(
            {
                x.split("_")[0] + "_" + x.split("_")[1] + "_"
                for x, _, _, _ in g.meshes
                if x.startswith("row")
            }
        ):
            check(np.vstack([v for k, _, v, _ in g.meshes if k.startswith(n)]))
            count += 1
        for n in ["fold", "die", "lens"]:
            check(points(g, n))
            count += 1
    if raw == "shop":
        for q in points(g, "ream").reshape(-1, 24, 3):
            check(q)
            count += 1
    return count


def verify():
    old = json.loads(ref.read_text())
    require(digest((ROOT / "preview/pull.mp4").read_bytes()) == old["movie"], "movie")
    for k, d in old["tracks"].items():
        require(digest((ROOT / k).read_bytes()) == d, k)
    require(set(old["models"]) == set(LABELS) - {"parcel"}, "baseline")
    rows = [
        "# 旧版との形状比較",
        "",
        "単位 m。表示順は作図の幅 X、奥行 Y、高さ Z。キー0の配置。ノードと三角形は複製分も数える。保持数は同名で位置・面が一致した旧形状の数。",
        "",
        "|GLB|ノード 旧→新|三角形 旧→新|旧 XYZ|新 XYZ|保持数|ファイル一致|",
        "|---|---:|---:|---|---|---:|---|",
    ]
    fac = []
    hits = kept = matched = 0
    for name in sorted(LABELS):
        a = old["models"].get(
            name, {"nodes": 0, "tris": 0, "dims": [], "file": "", "shapes": {}}
        )
        g = Geometry(name)
        b = summary(g)
        diff = changed(a["shapes"], b["shapes"])
        same = a["file"] == b["file"]
        if name in ALLOW:
            allowed = ALLOW[name].split()
            prefix = {"tower": "row", "wharf": "wharf", "market": "market"}.get(
                name, "#"
            )
            for key in diff:
                require(key in allowed or key.startswith(prefix), name, key)
        elif name != "parcel":
            require(same, name)
        if name in ("wharf", "market"):
            ha = list(houses(name))
            require(5 * sum(h["painted"] for h in ha) <= len(ha), name)
            for h in ha:
                panels = points(g, h["key"] + "_render").reshape(-1, 24, 3)
                panels = (panels - [h["x"], h["y"], 0]) @ yaw(-h["yaw_rad"])
                front = panels[:, :, 1].min(1)
                require(np.allclose(-np.diff(front), h["jetty"], atol=0.000003), h)
                require(
                    np.allclose(
                        np.ptp(panels[:, :, 2], axis=1), h["heights"], atol=0.000003
                    ),
                    h,
                )
                require(
                    np.allclose(
                        np.ptp(panels[:, :, 0], axis=1) + 0.079,
                        h["width"],
                        atol=0.000003,
                    ),
                    h,
                )
                require(
                    4 <= h["width"] <= 8 and all(0.30 <= q <= 0.50 for q in h["jetty"]),
                    h,
                )
                fac.append(h)
        if name in ("cell", "tower", "lecture", "shop", "market", "wharf", "supper"):
            count = supports(g)
            hits += count
            print(name, count, "bearings")
        if name == "letter":
            require(np.allclose(g.size[:2], [0.12, 0.08], atol=0.002), name)
        kept += int(same)
        common = sum(
            sum((Counter(v) & Counter(b["shapes"].get(k, []))).values())
            for k, v in a["shapes"].items()
        )
        matched += common

        def dims(t):
            return " × ".join(f"{v:.5f}" for v in t["dims"]) or "—"

        rows.append(
            f"|{name}|{a['nodes']} → {b['nodes']}|{a['tris']} → {b['tris']}|{dims(a)}|{dims(b)}|{common}|{('一致' if same else '追加' if name == 'parcel' else '改訂')}|"
        )
    require(
        len(fac)
        == len({h["width"] for h in fac})
        == len({tuple(h["heights"]) for h in fac})
        == 17,
        "street",
    )
    rows += [
        "",
        f"ファイル全体で {kept} 点一致。形状は {matched} 件を保持。印刷機動画、手の位置、運動記録の SHA-256 が旧版と一致。",
        "",
        f"支持の確認 {hits} 件。机、棚、表紙、紙束、荷の底と上面を対象に、底と支持面の高さ差 0.005 mm 未満、平面上の重なりを検査。開いた本は別途、各葉の縁と側面を照合。部屋全体の剛体計算ではありません。",
        "",
        "## 家ごとの値（m）",
        "",
        "|位置|間口|下からの階高|各階の区画数|木組み型|張り出し|塗り木|",
        "|---|---:|---|---|---:|---|---|",
    ]
    for h in fac:
        rows.append(
            "|{}|{}|{}|{}|{}|{}|{}|".format(
                *(h[x] for x in ("key", "width", "heights", "bays", "braces", "jetty")),
                ("有" if h["painted"] else "無"),
            )
        )
    (ROOT / "比較.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(kept, matched, hits)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--record":
        freeze(Path(sys.argv[2]))
    verify()
