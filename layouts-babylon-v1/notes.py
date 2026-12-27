"""Editorial choices for twelve independent studies. Reference numbers are museum accessions."""

title = "門から川辺へ"
subtitle = "大きな建物と小さな身振り"
picks = [1, 1, 1, 4, 2, 2, 4, 5, 4, 2, 3, 1]
sources = [
    ("1958.306", "La Petite Tombe"),
    ("1926.482", "大判の裁判図"),
    ("1968.22", "Adoration of the Shepherds"),
    ("1924.512", "Supper at Emmaus"),
    ("1958.409", "受難連作の裁判図"),
    ("1968.100", "Adoration of the Shepherds"),
    ("1997.179", "Two Boatmen in a Marsh near a Cluster of Trees"),
    ("1989.87", "Boating in Moonlight"),
    ("1930.180", "Mountain and River on the Kiso Road"),
    ("1977.122", "Village Festival"),
    ("2008.356", "The Apple Market at Landerneau"),
    ("1971.1", "Interior of a Church"),
    ("1990.120", "Street in the Arab Quarter, Jerusalem"),
    ("1998.157", "エルサレムの井戸"),
    ("1996.337", "The Small Cloister of the Monastery at Pavia"),
    ("1975.37", "Gloucester Cathedral - Cloisters, South and West Alleys"),
]


sources.extend(
    [
        ["2024.5.44", "Futheypoor Sikre Guard Gate of the Fort"],
        ["2022.58.28", "Gate of the Hoosseinabad Bazar, Lucknow"],
        ["1977.121", "View of Saint-Cloud, Near the Seine"],
        ["1924.30", "Pantheon from the Terrace of the Luxembourg Gardens"],
        [
            "1962.279.239.b",
            "The king dreams of a lady, the personification of wealth, departing from him",
        ],
        ["1924.913", "The Royal Banquet"],
        ["2013.66", "The Furnace"],
        ["1923.18", "Nocturne Furnace"],
        ["1968.69", "Vesuvius and the Bay of Naples from a Cave"],
        [
            "1962.279.215.a",
            "The tale of the three men trapped in a cave by a rolling boulder",
        ],
        ["1934.123", "Ruins by Moonlight"],
        ["1946.283", "The Contemplator"],
        ["1978.68", "Boats at Anchor on West Lake at the City Gate"],
        ["1922.461", "Nocturne, Palaces"],
        ["1964.361", "Gray and Silver, A Nocturne"],
        ["1986.74", "Oh, that I had wings like a Dove!"],
    ]
)


def reference(i, text):
    code, name = sources[i]
    return dict(
        title=name,
        url="https://www.clevelandart.org/art/" + code,
        accession=code,
        learned=text,
    )


# Name | intention | choice | action | source | lesson | source | lesson
lines = """青い門|自分よりはるかに大きい町へ入る不安|低い位置から門の高さを残し、列を外れた白い背が入口の光を横切る。|白い背が一歩進み、後ろの肩が少し遅れて動く。|16|手前の壁と奥の門の高さを一度に読ませる。|17|通りに沿って縮む人の大きさを門の物差しにする。
遠い庭|普通の家の上に木が重なる不思議|下端の小さな人と、明るい段の上に続く葉の高さが比べられる。|上段の葉が先に揺れ、水面に細いさざ波が走る。|18|家並みを挟んで手前の緑と遠い空の層を作る。|19|段の縁に小さな姿を置いて遠景の大きさを測る。
夢の名残|目を覚ましても気持ちが戻らない朝|寝台の横線を一人の身体だけが越え、手を上げた方の頬が照らされる。|こめかみの指がほどけ、寝台の方へ顔が少し戻る。|20|寝台と壁の直角で落ち着かない身体の方向を強調する。|2|周りの広い暗部から小さく明るい手を浮かせる。
答えのない列|言葉を待つ間が長く続く|伏せた顔の向きを明るい先頭から暗い列の端まで順に追える。|先頭が少し肩を落とし、二人目もゆっくり目を伏せる。|1|下を向く首と直立する人を並べる。|21|柱の間隔と人の間隔を少しずらして列の長さを出す。
炉の前の三人|近づけない場所を遠くから見守る|低い赤に三人の隙間を抜き、周囲の空き地で距離を示す。|５秒かけて赤い反射がごく弱く一度だけ増し、三人の袖は静止する。|23|光の口を小さく残し人を影で示す。|22|暗い量感を周りの小さい形と対比する。
宴席の向こうの字|全員の注意が突然一つに集まる|背を低く重ね、壁の明るい横一列に目が上がる余白を残した。|一人の肩が上がり、隣の人が杯を置こうとして止まる。|21|手前に背を集めて広い壁に視線を移す。|3|席の高さをそろえ、違う身振りを一枚の中に置く。
開いた窓|遠い町を思いながら静かに祈る|開口の明るい四角と重なる肩に手を寄せ、外への向きを読ませる。|胸に寄せた手が呼吸で少し上がり、肩が戻る。|31|身体の傾きの先に遠い空を残す。|12|明るい出口を暗い左右の縁で挟む。
穴の口|底が見通せない怖さ|月を受ける石の輪の横に人を置き、穴の内側は暗いまま残した。|のぞく人の頭が前に動き、石を横切る影が少し伸びる。|24|開口と周囲の質量の差で奥行きを表す。|25|石に囲まれた人の小ささで空間の狭さを出す。
二つの封泥|開かないようにされた重さ|丸いふたを横切る影の端で朱と褐色の印を数えられる。|立ち会う人が半歩下がり、ふたの上から袖の影が退く。|26|石の上の小さい形を斜めの明暗の境に置く。|15|均質な床を横切る影を太い線として使う。
長い夜|横になれず夜が過ぎる|月の光が片腕だけにかかり、空いた寝台と人が離れて見える。|顎に置いた手が一度緩み、窓へ顔が向く。|29|暗い垂直の縁で奥の薄明かりを囲う。|30|色数を絞って明るさの小さな差を見せる。
夜明けの回廊|急ぐ足の早さ|止まった柱の列に対して、明るい衣の斜めの裾が先へ抜ける。|王が二歩踏み出し、遅れて従う人が袖を引く。|9|群れから横へ抜ける一人に動きを集める。|14|柱の繰り返しで移動距離を見せる。
川風の中で|見上げたまま動かなくなる瞬間|水面より上にあごが出て、視線の先に広い空が残る。|ひげの先が風で動き、空に向けたあごがわずかに上がる。|27|顔の傾きに沿って空を大きくあける。|28|低い舟の縁を水平に置き、岸と水を分ける。"""


def notes():
    for n, line in enumerate(lines.splitlines(), 1):
        name, aim, reason, action, i, a, j, b = line.split("|")
        yield dict(
            id=f"{n:02}",
            name=name,
            aim=aim,
            selection=f"{n:02}-{picks[n - 1]}",
            reason=reason,
            motion_5s=action,
            references=[reference(int(i), a), reference(int(j), b)],
        )
