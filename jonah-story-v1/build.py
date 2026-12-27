"""Write the parts, JSON cards, offline stills, and two inscription and relief details."""

import json
import sys
import time

import numpy as np

from city import gate
from coast import hold, quay
from depth import abyss, refuge
from east import scorched, shade
from glbout import export
from parts import ROOT
from works import aim

spec = {
    "quay": (
        quay,
        "石の港",
        ["港", "ヨッパ", "海岸", "乗り板", "Joppa", "harbour", "quay"],
        "01",
        1.587,
    ),
    "hold": (
        hold,
        "商船の船倉",
        ["船底", "船倉", "荷", "縄", "寝床", "hold", "cargo"],
        "02",
        0,
    ),
    "abyss": (
        abyss,
        "水中の裂け目",
        ["海草", "深み", "山の根", "水中", "abyss", "weed"],
        "03",
        None,
    ),
    "refuge": (
        refuge,
        "大きな魚の中",
        ["微光", "濡れた壁", "魚", "暗闇", "great fish", "cavity"],
        "03",
        None,
    ),
    "gate": (
        gate,
        "アッシリアの門と灰の庭",
        ["ニネベ", "大路", "王座", "灰", "Nineveh", "palace", "ash"],
        "04",
        0,
    ),
    "shade": (
        shade,
        "小屋と生きた木",
        ["小屋", "とうごま", "木陰", "shelter", "castor bean"],
        "05",
        0,
    ),
    "scorched": (
        scorched,
        "枯れ葉と熱風",
        ["しおれ", "枯れ木", "東風", "砂", "east wind", "withered"],
        "05",
        0,
    ),
}


def ground(x, y, name="hold"):
    """Flat reference surface only near the standing marks."""
    z = spec[name][-1]
    if z is None:
        raise ValueError("No walking surface")
    return z


def bounds(s):
    b = np.stack([p.bounds for p in s.parts.values()])
    return np.round(b[:, 1].max(0).astype(float) - b[:, 0].min(0), 5).tolist()


def card(key, s):
    fun, ja, words, num, z = spec[key]
    res = {
        "name": key,
        "kind": "place",
        "ja": ja,
        "words": words,
        "module": fun.__module__ + ".py",
        "call": key + "()",
        "world": "bible",
        "hours": list(dict.fromkeys(v["hour"] for v in s.views)),
        "size_m": bounds(s),
        "views": s.views,
        "light": {"sun": s.views[0]["sun"], "lamps": s.lamps},
        "never": [
            "復元寸法の証拠として扱わない",
            "水中と暗い内壁には人の立ち位置を設けない"
            if z is None
            else "印から遠い地形へ床関数を延長しない",
        ],
        "from": "Procedural / MIT"
        + (
            " + delivery-ships-v2 trader at rest (existing asset, see SOURCES.md)"
            if key == "quay"
            else ""
        ),
    }
    if z is not None:
        res.update(ground=f"build.ground(x,y,'{key}')", stand=s.stands, clear_m=0.27)
        if s.seats:
            res.update(seat=s.seats)
    return res


def build(key, s):
    models = ROOT / "models"
    models.mkdir(exist_ok=True)
    file = models / (key + ".glb")
    export(aim(s, 0), file)
    assert file.stat().st_size < 30000000
    (ROOT / (key + ".part.json")).write_text(
        json.dumps(card(key, s), ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    print(key, file.stat().st_size, sum(len(p.f) for p in s.parts.values()), flush=True)


def save(im, path):
    for n in (95, 93, 91, 89, 87, 85, 82, 79, 76, 72):
        im.save(path, quality=n, subsampling=0, optimize=True)
        if path.stat().st_size < 1000000:
            return
    raise ValueError(path)


def render(key, s, width=1920):
    from preview import draw

    out = ROOT / "work" / "pictures"
    out.mkdir(exist_ok=True, parents=True)
    num = spec[key][3]
    for i in range(len(s.views)):
        a = aim(s, i)
        im, _ = draw(a, width, 5, 6)
        save(
            im,
            out / (num + ("b" if i or key in ("refuge", "scorched") else "a") + ".jpg"),
        )
    if key == "gate":
        for eye, look, lens, name in [
            ([-6.98, -8.482, 2.248], [-5.708, -2.47, 2.02], 31, "wing"),
            ([1.391, 19.854, 2.889], [1.441, 22.81, 2.911], 59, "sign"),
        ]:
            s.eye = np.array(eye)
            s.look = np.array(look)
            s.row = dict(s.views[0], lens=lens, sun=[-0.766, -0.361, 0.516])
            save(draw(s, width, 6, 7)[0], out / (name + ".jpg"))


def run(keys):
    t = time.monotonic()
    for key in keys or spec:
        s = spec[key][0]()
        if "--pictures" not in sys.argv:
            build(key, s)
        if "--models" not in sys.argv:
            render(key, s)
        print(key, round(time.monotonic() - t, 2), flush=True)


if __name__ == "__main__":
    run([k for k in sys.argv[1:] if not k.startswith("--")])
