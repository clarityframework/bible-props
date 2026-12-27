import sys

sys.path.insert(0, "src")
from scenes import *

decisions = "BBBDCBDDDABD"
reasons = [
    "持ち手の影と杯の足が離れ、前と違う場所に置かれたことを卓の筋で追える。",
    "柱に残る暗さが、床から奥の壁へ上がる光を一続きに見せる。",
    "足元に伸びる長い影が、去っていく人と旅袋の間をつなぐ。",
    "閉じた本の角の先に戸口と空が見え、視線だけが部屋を出る。",
    "斜めの道を木の影が横切り、朝の光が手前から遠くへ続く。",
    "指先の間に壁の暗さが残り、手が離れた瞬間を一目で拾える。",
    "赤い敷物の上で新しい人だけが光を受け、前にいた背中は影に残る。",
    "屋根の高さから家の間を見通せる。近い窓と遠い窓を順に追いやすい。",
    "腰と座面が重なる線を横から見せ、まだ空いている奥の席と比べられる。",
    "水の反射で縁を残し、薄い対岸を手前の岩から離して見せる。",
    "暗い入口に明るい円盤と水がめが並び、日常の大きさを測れる。",
    "低く残した稜線の上に雲の切れ目が広がり、文字がゆっくり読める。",
]
if __name__ == "__main__":
    path = Path("data/zones.json")
    zones = json.loads(path.read_text()) if path.exists() else {}
    groups = []
    for n in range(1, 13):
        group = dict(
            number=n,
            name=titles[n - 1],
            intent=intent[n - 1],
            selected=decisions[n - 1],
            reason=reasons[n - 1],
            options=[place(n, j) for j in range(5)],
        )
        for take in group["options"]:
            k = f"{n:02}" + take["variant"]
            if k in zones:
                take["caption_xywh"] = zones[k]
        groups.append(group)
    save("layouts.json", dict(unit_m=1, up="+Z", floor=0, scenes=groups))
