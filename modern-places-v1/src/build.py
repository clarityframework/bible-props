"""Generate the public sets and machine-readable cards. No downloads."""

from kit import *
from domestic import bedroom, dining
from scale import figure
from views import SHOTS, TEXT, HOURS
import sys
from care import make_corridor, make_lounge, make_recovery
from sanctuary import make_stone, make_timber, make_brick, make_concrete
from rain import carpet
from rain import make_sedan
from learning import make_office, make_classroom, make_library, make_bus
from openair import make_coast, make_meadow, make_yard, make_cemetery, make_memorial

INFO = {
    "coast": ("海辺", "海 波 海辺 ocean coast beach", make_coast),
    "meadow": ("草原", "草原 草地 meadow field", make_meadow),
    "yard": ("家の柵", "柵 庭 玄関 fence yard garden", make_yard),
    "cemetery": ("墓地", "墓石 墓地 cemetery burial ground", make_cemetery),
    "memorial": ("葬儀の部屋", "葬儀 花 式場 funeral memorial", make_memorial),
    "office": ("仕事場", "仕事場 会社 机 office cubicle", make_office),
    "classroom": ("教室", "教室 黒板 学校 school classroom", make_classroom),
    "library": ("図書館", "図書館 蔵書 本 library", make_library),
    "bus": ("路線バス", "通路 バス 車内 bus transit", make_bus),
    "sedan": ("雨の車内", "雨 車内 後席 運転席 car sedan windshield", make_sedan),
    "stone": ("石造りの教会", "石造 礼拝堂 教会 stone church", make_stone),
    "timber": ("木の小さな教会", "木造 礼拝堂 教会 wooden church chapel", make_timber),
    "brick": ("れんがの教会", "れんが 教会 礼拝堂 brick church", make_brick),
    "concrete": ("現代の教会", "現代 教会 礼拝堂 contemporary church", make_concrete),
    "corridor": ("病院の廊下", "病院 廊下 車椅子 hospital corridor", make_corridor),
    "lounge": ("待合室", "病院 待合 待つ椅子 hospital waiting room", make_lounge),
    "recovery": ("病室", "病院 病床 病室 hospital recovery room", make_recovery),
    "north": ("北向きの寝台", "寝室 電話 霜 bedroom nightstand", lambda: bedroom(0)),
    "south": ("南向きの寝台", "寝室 朝 bedroom quilt", lambda: bedroom(1)),
    "west": ("西向きの寝台", "寝室 寝台 bedroom window", lambda: bedroom(2)),
    "dining": ("台所と食卓", "台所 反射 流し kitchen dining sink", dining),
}


def ground(x, y):
    return 0.0


def create(name):
    rng.bit_generator.state = np.random.default_rng(747211).bit_generator.state
    for data in [parts, anchors, stands, seats, lights, details]:
        data.clear()
    if name == "scale":
        figure()
        return
    INFO[name][2]()
    assert len(set(details)) >= 6 and set(details) <= parts.keys(), (
        name,
        set(details) - parts.keys(),
    )
    pos = np.vstack(
        [p for group in parts.values() for batch in group.values() for p, *_ in batch]
    )
    return dict(
        name=name,
        size=np.ptp(pos.astype(float), axis=0).tolist(),
        lamps=lights.copy(),
        stand=stands.copy(),
        seat=seats.copy(),
        small=details.copy(),
    )


def north():
    return create("north")


def south():
    return create("south")


def west():
    return create("west")


def dining_room():
    return create("dining")


def corridor():
    return create("corridor")


def lounge():
    return create("lounge")


def recovery():
    return create("recovery")


def stone():
    return create("stone")


def timber():
    return create("timber")


def brick():
    return create("brick")


def concrete():
    return create("concrete")


def sedan():
    return create("sedan")


def office():
    return create("office")


def classroom():
    return create("classroom")


def library():
    return create("library")


def bus():
    return create("bus")


def coast():
    return create("coast")


def meadow():
    return create("meadow")


def yard():
    return create("yard")


def cemetery():
    return create("cemetery")


def memorial():
    return create("memorial")


def card(name, p):
    views = [
        dict(eye=e, look=t, lens=f, hour=h, says=TEXT[k], preset=k)
        for k, (loc, e, t, f, h) in SHOTS.items()
        if name == loc
    ]
    hours = list(dict.fromkeys(v["hour"] for v in views))
    obj = dict(
        name=name,
        kind="place",
        ja=INFO[name][0],
        words=INFO[name][1].split(),
        module="build.py",
        call=("dining_room" if name == "dining" else name) + "()",
        world="modern",
        hours=hours,
        size_m=p["size"],
        ground=("carpet" if name == "sedan" else "ground") + "(x,y) -> z",
        stand=p["stand"],
        seat=p["seat"],
        views=views,
        light=dict(sun=HOURS[hours[0]][0].tolist(), lamps=[l[:3] for l in p["lamps"]]),
        never=["実在施設の案内・寸法証明"],
        **{
            "from": "Code-generated modern-places-v1. See SOURCES.md for source branches and rights. No third-party image assets."
        },
    )
    return obj


def dump(path, d):
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def build(name):
    p = create(name)
    target = ROOT / "models" / (name + ".glb")
    save(target)
    assert target.stat().st_size <= 30000000, name
    if p:
        dump(target.with_suffix(".json"), p)
        dump(ROOT / "src" / (name + ".part.json"), card(name, p))


if __name__ == "__main__":
    (ROOT / "models").mkdir(exist_ok=True)
    for name in sys.argv[1:] or ["scale", *INFO]:
        build(name)
