"""Six call signatures with real scene units and tested lines of sight."""

import ast
import json
import sys
from pathlib import Path

import numpy as np

from mesh import unit
from movie import SECONDS, evaluate, setup
from scene import KEYS

LABELS = {
    "whole": ("裂ける幕の全景", "幕 布 上から 遠景 veil split wide"),
    "threads": ("幕の中景", "ほつれ 裂け目 糸 中景 fabric threads medium"),
    "noon": ("三段階の日中の暗がり", "空 光 影 灯 昼 darkness noon sky"),
    "split": ("石灰岩の破断と砂ぼこり", "岩 小石 亀裂 土ぼこり rock dust fracture"),
    "fixed": (
        "室内の揺れと固定カメラ",
        "灯 水がめ 人 椅子 固定 lamp water tremor locked",
    ),
    "moving": ("室内の揺れと微動カメラ", "灯 水面 椅子 人 微動 camera shake tremor"),
}


def card(name):
    (v, _), shot, h, lights, _ = setup(name, 0)
    eye, look, lens = shot
    ja, words = LABELS[name]
    c = {
        "name": name,
        "kind": "sky" if name == "noon" else "act",
        "ja": ja,
        "words": words.split(),
        "module": "movie.py",
        "call": f"evaluate(name='{name}', t=0.0, level=2, seed=87)",
        "world": "bible",
        "hours": ["day"],
        "size_m": np.ptp(v[:, :3].astype(float), axis=0).tolist(),
        "views": [{"eye": eye, "look": look, "lens": lens, "hour": "day", "says": ja}],
        "light": {"sun": unit(KEYS[h]).tolist(), "lamps": np.asarray(lights).tolist()},
        "never": [
            "現存建物の実測復元や人体の接写に使わない",
            "動いている座面に人を固定しない",
            "時間を短縮せず再編集時は明滅を再計測する",
        ],
    }
    c["from"] = (
        "Procedural set and deterministic motion. Repository terms. See notes/gateway.md."
    )
    return c


def first_hit(geo, shot):
    v, f = geo
    eye, target, _ = shot
    d = unit(np.subtract(target, eye))
    a, b, c = v[f, :3].astype(float).transpose(1, 0, 2)
    e = b - a
    g = c - a
    u = eye - a
    p = np.cross(d, g)
    q = np.cross(u, e)

    def dot(a, b):
        return np.einsum("ij,ij->i", a, b)

    det = dot(e, p)
    with np.errstate(invalid="ignore", divide="ignore"):
        x = dot(u, p) / det
        y = (q @ d) / det
        z = dot(g, q) / det
    hits = (abs(det) > 1e-10) & (x >= 0) & (y >= 0) & (x + y <= 1) & (z > 0)
    return float(np.min(z[hits], initial=np.inf))


def audit(write=False):
    assert set(LABELS) == set(SECONDS)
    for name, duration in SECONDS.items():
        path = Path(name + ".part.json")
        if write:
            path.write_text(
                json.dumps(card(name), ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data == card(name)
        expr = ast.parse(data["call"], mode="eval").body
        assert expr.func.id == "evaluate" and not expr.args
        kwargs = {a.arg: ast.literal_eval(a.value) for a in expr.keywords}
        data3d = evaluate(**kwargs)
        result = ((data3d["vertices"], data3d["faces"]), data3d["camera"])
        assert data3d["seconds"] == duration
        if name == "noon":
            assert evaluate(name, t=duration)["irradiance"] < data3d["irradiance"]
        samples = [result]
        if name != "noon":
            for t in [duration * 0.42, duration]:
                samples.append(setup(name, t))
        # Only motion and sky cards. No walkable planes or seat locations are declared.
        assert "stand" not in data and "seat" not in data
        distance = []
        for geom, shot, *_ in samples:
            assert np.isfinite(geom[0]).all()
            d = first_hit(geom, shot)
            assert (
                max(0.35, 0.34 * np.linalg.norm(np.subtract(shot[1], shot[0])))
                < d
                < 150
            ), (name, d)
            distance.append(round(d, 3))
        print(name, distance, flush=True)


if __name__ == "__main__":
    audit("--write" in sys.argv)
