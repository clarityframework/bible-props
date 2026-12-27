"""Generate one manifest per source revision. Placement consumes these manifests and no meshes."""

import sys

sys.path.insert(0, "src")
from base import *
from pathlib import Path


def revision(row):
    s = root(row)
    return dict(
        branch=row["branch"],
        commit=row["commit"],
        repository=row["repository"],
        license=(
            "MIT + Apache-2.0 (modified GNM surface, rights/NOTICE.md)"
            if s.startswith("clothes-modern")
            else "MIT"
            if row["repository"] == "morphstage" or s.startswith(("nicaea", "polish"))
            else "Source owner grants reuse and adaptation in this collection. See SOURCES.md."
        ),
        unit="m",
        assets={},
    )


def dim(key, kind):
    from library import load_asset, pixels, bounds

    c, skip, count = load_asset(key)
    low, high = bounds(c)
    mat = []
    for role, m, tag, v, f in c:
        col = v[:, 8:11].mean(0, dtype="d")
        if tag["base"]:
            a = pixels(tag["base"])[::3, ::3, :3].astype("f") / 255
            col *= (a * a * (0.71 + 0.29 * a)).mean((0, 1), dtype="d")
        col = np.clip(col, 0, 1)
        mat.append(
            dict(
                source=m,
                code=role + "_" + m,
                rgb=col.round(6),
                brightness=round(float(col @ [0.2126, 0.7152, 0.0722]), 6),
                **tag,
            )
        )
    return dict(
        mesh_points=count,
        placed_points=sum(len(v) for *_, v, f in c),
        box_m=[low, high],
        size_m=(high - low).round(5),
        materials=mat,
        omit=skip,
    )


def manifests():
    out = {}
    for row in rows():
        b = root(row)
        d = out.setdefault(b, revision(row))
        i = int(row["番号"])
        k = row["kind"]
        if k in ("attachment", "fit", "wave"):
            continue
        names_here = ["speech0", "speech1"] if k == "pair" else [ref(row)]
        for key in names_here:
            if key in d["assets"]:
                continue
            kind = "person" if k == "pair" else k
            item = dict(
                kind=kind,
                file=row["input"],
                up="+Z" if k in ("pair", "act", "sky") else "+Y",
                front="+Y" if k in ("pair", "act") else "+Z",
                seconds=0,
                fps=0,
                floor_m=0,
                correction=[],
            )
            if k == "sky":
                a = np.load(ROOT / "sources/galilee-sky.npz")
                item.update(
                    front="azimuth 0 at +Y",
                    floor_m=None,
                    direction=a["direction"],
                    brightness=np.clip(a["ambient"], 0, 1),
                )
            elif k == "act":
                item.update(
                    seconds=10,
                    fps=24,
                    source_samples=240,
                    use_seconds=5,
                    correction=[
                        "stateの傾きと旋回、呼吸、体重移動だけを同じ二人の順で転写。足は支持面に固定。"
                    ],
                )
            else:
                item.update(dim(key, kind))
                if k != "pair":
                    item["correction"].append(
                        "glTF (x,y,z) → (x,−z,y)。法線と接線にも軸変換。頂点色と係数を線形で乗算。"
                    )
                if b.startswith("robe"):
                    item["correction"].append("同じ型名・標準寸法・立位のBody群をsrc/assemble.pyから追加。")
                if k == "pair":
                    item["correction"].append(
                        "生成結果はZ上・Y前。人物ごとに72番の形を読み、鉛直軸で180度補正。"
                    )
                if item["omit"]:
                    item["correction"].append("縮尺用人形、配置済み人物を外す。詳細はomit。")
                if key in ("garden", "susa", "babylon"):
                    item["correction"].append("反復する草木・遠景の浮彫・牛像を軽量化。")
                if kind == "place":
                    scene = read(ROOT / f"scenes/{i:02}.json")
                    item.update(
                        attachments=[r["input"] for r in seq(i) if r["kind"] == "attachment"],
                        floor_m=[a["position_m"][2] for a in scene["actors"]],
                        assembly={k: v for k, v in scene.items() if k != "actors"},
                        slots=[
                            dict(
                                key=a["key"], xyz_m=a["position_m"], yaw_deg=a["yaw_deg"], scale=a["scale"]
                            )
                            for a in scene["actors"]
                        ],
                    )
                    item["correction"].append(
                        "配置原点をassembly.originだけ引く。床高は各立ち位置の靴底標本中央値。靴底は最大26mm、靴底から160mmまで補正。"
                    )
                    if key == "garden":
                        item.update(source_seconds=4, source_fps=24)
                    if key == "galilee":
                        item.update(source_seconds=5, source_fps=24, reflection_waves="sources/waves.txt")
            if kind == "place":
                if i in [1, 2, 3, 4, 5, 10]:
                    item["correction"].append("開いた地形に側面と底を追加。環状の斜面には平行な裏を追加。")
                if i in [2, 3, 4, 5]:
                    item["correction"].append(f"孤立した飾り・葉片の除外表 sources/loose{i}.npz。")
                if i in [14, 15, 18, 19]:
                    item["correction"].append(f"重なる面の厚みを個別調整。座標差 sources/panels{i}.npz。")
                if i == 10:
                    item["correction"].append("遠岸の端を下げ、水域の南の縁を延長。")
                item["material_offset_m"] = read(ROOT / "sources/spacing.json").get(f"{i:02}", {})
                from repairs import repair
                from plan import cut
                from library import load_asset

                world = repair(cut(load_asset(key)[0], scene["origin"]), i, 3)
                item["assembled_points"] = sum(len(v) for *_, v, f in world)
                item["motion"] = {
                    "seconds": scene["seconds"],
                    "fps": scene["fps"],
                    "input": scene["act"],
                    "start": (i * 7) % 110,
                }
            if k == "pair":
                item["correction"].append(
                    "長衣の裾を膝下から絞り、立ち位置ごとの光に合わせて染色を変更。第一話者の右肘に元の手首の仰角差を移す。"
                )
            d["assets"][key] = item
    for b, d in out.items():
        save(ROOT / "cards" / (b + ".json"), d)


def arrange(folder, index):
    a = {}
    for card in Path(folder).glob("*.json"):
        d = read(card)
        if d["unit"] != "m":
            raise ValueError("unit")
        a.update(d["assets"])
    room = next(p for p in a.values() if p.get("assembly", {}).get("id") == index)
    d = room["assembly"]
    if room["up"] != "+Y" or room["front"] != "+Z":
        raise ValueError("unexpected axes")
    d["actors"] = []
    for slot, h in zip(room["slots"], room["floor_m"]):
        person = a[slot["key"]]
        offset = {("+Y", "+Z"): 0, ("+Z", "+Y"): 180}[person["up"], person["front"]]
        d["actors"].append(
            dict(
                key=slot["key"],
                yaw_deg=slot["yaw_deg"],
                axis_offset=offset,
                scale=slot["scale"],
                position_m=[*slot["xyz_m"][:2], h - person["floor_m"]],
            )
        )
    return d


if __name__ == "__main__":
    manifests()
