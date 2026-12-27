"""Generate the place cards from the actual, loaded scene."""

from parts import *

terms = {
    "well": "水ため 空井戸 荒れ野 のぞく 綱 cistern dry well rope",
    "cell": "高窓 座る 牢 監房 足かせ prison cell bars light",
    "yard": "穀倉 すり切り 升 麦 列 grain bins queue measure",
}


def card(k):
    s = load(k, 0)
    return dict(
        name=k,
        kind="place",
        ja=CAP[k],
        words=terms[k].split(),
        module="parts.py",
        call=f"load('{k}', seconds=0.0)",
        world="bible",
        hours=["day"],
        size_m=s.size(),
        ground="ground(x,y) -> z",
        stand=s.meta["stand"],
        views=[s.meta["camera"]],
        clear_m=0.3,
        light=dict(sun=s.meta["sun"], lamps=[]),
        never=["遺構の実測値には使えない", "顔の正面接写には使えない"],
        **{"from": "使った部品.csv • MIT + CMU 22_04 • 背景倉は指定再利用 • LICENSE"},
    )


if __name__ == "__main__":
    for k in NAMES:
        (ROOT / (k + ".part.json")).write_text(
            json.dumps(card(k), indent=2, ensure_ascii=False) + "\n"
        )
