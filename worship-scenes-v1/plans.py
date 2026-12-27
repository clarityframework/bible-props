"""Overhead SVG ground plans from projected, decoded GLB footprints."""

from audit import *
from scipy.spatial import ConvexHull
from html import escape

POSE = dict(stand="立", sit="座", kneel="膝", recline="横")
GROUP = dict(man="男", woman="女", child="子")
FEATURES = {
    "Table top",
    "Altar",
    "Couch",
    "Cushion",
    "Baptism steps",
    "Baptismal water",
    "Rock shelf",
    "Scroll",
    "Reading desk",
    "Lectern",
    "Loculus foot",
    "Dais",
    "Font rim",
    "Font",
    "Ring stand",
    "Pall",
    "Coffin",
    "Shroud",
    "Stream",
    "Ark",
    "Candle holder",
    "Stone water jars",
    "Basin stool",
    "Choir desk",
    "Gravestones",
    "Open codex",
    "Paten",
    "Cup",
    "Column",
    "Columns",
    "Stall",
    "Stair",
}


def diagram(k):
    data = load(k)
    lines = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="940" viewBox="0 0 1080 940">
<rect width="100%" height="100%" fill="#faf7f1"/>
<style>text{font-family:sans-serif;fill:#223436;font-size:17px} .id{font:bold 13px sans-serif;fill:white;text-anchor:middle} .small{font-size:15px;fill:#475c60}</style>
<defs><pattern id="grid" width="64" height="64" patternUnits="userSpaceOnUse" x="388" y="366"><path d="M0 64V0H64" fill="none" stroke="#d6d1c3" stroke-width="1.5"/></pattern>
<clipPath id="view"><rect x="36" y="75" width="704" height="814"/></clipPath></defs>
<rect x="36" y="75" width="704" height="814" fill="url(#grid)" stroke="#b2ac9d"/>"""
    ]

    def add(x):
        lines.append(x)

    def label(x, y, s, style=""):
        add(f'<text x="{x}" y="{y}" {style}>{escape(s)}</text>')

    label(36, 46, data["case"]["name"], 'style="font-size:29px;font-weight:bold"')
    label(525, 43, "上からの配置　＋Y ↑")
    label(767, 43, "位置と役割", 'style="font-size:22px;font-weight:bold"')
    add('<g clip-path="url(#view)">')

    def screen(x, y):
        return round(388 + 64 * x, 2), round(366 - 64 * y, 2)

    def poly(coords, fill, stroke):
        a = " ".join(f"{x},{y}" for x, y in (screen(*v) for v in coords))
        add(f'<polygon points="{a}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')

    shapes = []
    for name, v, f, show, mat in read(k):
        if name not in FEATURES and not (name.startswith("S") and name[1:].isdigit()):
            continue
        if name in ["Cushion"]:
            continue
        # Separate all disconnected primitives before projection. GLB boxes use split face normals.
        ind = np.unique(f)
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components

        _, node = np.unique(np.round(v, 5), axis=0, return_inverse=True)
        index = node[f]
        graph = coo_matrix(
            (np.ones(index.size), (index.ravel(), np.roll(index, 1, axis=1).ravel())),
            shape=[node.max() + 1] * 2,
        )
        ct, links = connected_components(graph, directed=False)
        for group in range(ct):
            p = v[links[node] == group]
            if len(p) < 3 or p[:, 2].min() > 2.4:
                continue
            q = np.unique(p[:, :2], axis=0)
            if len(q) < 3 or np.linalg.matrix_rank(q - q[0], tol=1e-5) < 2:
                continue
            color = "#d4bd96" if show else "#fffaf5"
            if mat == "water":
                color = "#96ced0"
            elif name in ("Columns", "Gravestones", "Font rim", "Rock shelf", "Stair"):
                color = "#bdb8af"
            elif name in ("Paten", "Open codex", "Shroud", "Cup", "Scroll"):
                color = "#fff2cb"
            shapes.append((p[:, 2].max(), q[ConvexHull(q).vertices], color, "#947650" if show else "#b4afa8"))
    for _, p, fill, stroke in sorted(shapes, key=lambda r: r[0]):
        poly(p, fill, stroke)
    for i, a in enumerate(data["people"]):
        x, y = screen(*a["base"][:2])
        theta = -a["yaw_deg"]
        color = ("#11696c" if a["group"] != "child" else "#a85626") if a["default"] else "#788087"
        line = "" if a["default"] else ' stroke-dasharray="4 3"'
        add(
            f'<g transform="translate({x} {y}) rotate({theta})"><path d="M10 -7 25 0 10 7Z" fill="{color}"/><circle r="16" stroke="#fff" stroke-width="2" fill="{color}" {line}/></g>'
        )
        label(x, y + 4, a["id"][1:], 'class="id"')
    add("</g>")
    for i, a in enumerate(data["people"]):
        name = GROUP[a["group"]] + "・" + POSE[a["pose"]]
        at = 98 + i * 32
        label(770, at, a["id"], 'style="font-weight:bold"')
        label(818, at, a["role"] if a["default"] else "増員", 'class="small"')
        label(983, at, name, 'class="small"')
    label(770, 765, "通常 " + str(data["normal"]) + "人　増員時 20人")
    label(770, 805, "灰は増員、茶は子ども", 'class="small"')
    label(770, 836, "三角の向きが顔の正面", 'class="small"')
    label(770, 867, "椅子・主要な道具を投影", 'class="small"')
    add('<path d="M36 910v9h64v-9" stroke="#223436" fill="none" stroke-width="2"/>')
    label(112, 922, "1 m　｜　1マスは1 m")
    label(392, 922, "番号は配置ファイルの P 番号に対応", 'class="small"')
    add("</svg>")
    (ROOT / "plans" / (k + ".svg")).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    (ROOT / "plans").mkdir(exist_ok=True)
    for k in sys.argv[1:] or CATALOG:
        diagram(k)
