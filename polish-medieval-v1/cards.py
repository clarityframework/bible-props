"""Generate one card per assembled scene using only measured values."""

from parts import *

sites = {
    "cloister": (
        [0.823, -3.181, 180],
        "夜の祈り 手燭 修道院 歩行 cloister candle monk",
        "night",
    ),
    "scriptorium": (
        [-0.625, -1.662, 180],
        "冬 朝 写本 羽根ペン 窓 scriptorium desk book quill",
        "day",
    ),
    "nave": (
        [0.326, 4.351, 180],
        "教会 身廊 床 彩色ガラス ゴシック stained glass nave",
        "day",
    ),
    "gate": ([1.056, -4.567, 180], "旅人 巡礼 城門 石造 木組み gate traveller", "day"),
    "ward": ([1.48, -0.858, 123], "病室 病人 寝台 看護 infirmary sick bed care", "day"),
    "tower": (
        [0.568, -3.265, 180],
        "石工 足場 工事 建設中 tower scaffold building mason",
        "day",
    ),
}


def card(k):
    s = load(k)
    point, words, h = sites[k]
    label = CAP[NAMES.index(k)]
    cam = s.meta["camera"]
    light = s.meta["lighting"]
    return dict(
        name=k,
        kind="place",
        ja=label,
        words=[label] + words.split(),
        module="parts.py",
        call=f"load('{k}', seconds=3.5)",
        world="medieval",
        hours=[h],
        size_m=s.size(),
        ground="ground(x,y) -> z",
        stand=[point],
        views=[
            dict(eye=cam["eye"], look=cam["look"], lens=cam["lens"], hour=h, says=label)
        ],
        light=dict(
            sun=light[84 if len(light) > 1 else 0]["sun"],
            lamps=[list(map(float, x[:3])) for x in s.lights],
        ),
        never=["実測された遺構としては使えない", "顔を正面から大きく写さない"],
        **{"from": "Metric reconstruction • MIT • 資料.md"},
    )


if __name__ == "__main__":
    for k in sites:
        (ROOT / (k + ".part.json")).write_text(
            json.dumps(card(k), indent=2, ensure_ascii=False) + "\n"
        )
