"""Generate one card per assembled scene using only measured values."""

from parts import *

sites = {
    "court": ([0.157, -4.044, 0], "朝 役所 石段 空席 裁き bema courtyard", "day"),
    "street": ([-0.476, -1.747, 0], "道 兵士 行列 窓 street procession", "day"),
    "noon": ([-4.24, -12.283, 0], "稜線 闇 真昼 丘 noon hill storm", "day"),
    "veil": ([-0.274, -5.525, 0], "室内 幕 神殿 裂け目 textile sanctuary", "day"),
    "carry": ([-1.927, -0.774, 0], "夕方 搬送 墓 担架 夕日 bearers bier tomb", "dusk"),
    "dusk": ([-4.63, -10.683, 0], "無人 日没 丘 empty hill dusk", "dusk"),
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
        world="bible",
        hours=[h],
        size_m=s.size(),
        ground="ground(x,y) -> z",
        stand=[point],
        views=[
            dict(eye=cam["eye"], look=cam["look"], lens=cam["lens"], hour=h, says=label)
        ],
        light=dict(
            sun=light[84 if len(light) > 1 else 0]["sun"],
            lamps=[x["xyz"] for x in s.meta["lamps"]],
        ),
        never=["実測された遺構としては使えない", "顔を正面から大きく写さない"],
        **{"from": "Metric reconstruction • MIT • 資料.md"},
    )


if __name__ == "__main__":
    for k in sites:
        (ROOT / (k + ".part.json")).write_text(
            json.dumps(card(k), indent=2, ensure_ascii=False) + "\n"
        )
