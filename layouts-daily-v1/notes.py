"""Editorial choices for twelve independent studies. Reference numbers are museum accessions."""

title = "一日の手仕事"
subtitle = "火・食卓・畑・水辺"
picks = [3, 4, 2, 2, 1, 2, 3, 1, 4, 1, 3, 4]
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
        ["1983.97", "Still Life with Fish, Bread, and Kettle"],
        ["1926.288", "The Bread Carrier"],
        ["2009.314", "A Seated Shepherdess"],
        ["1916.1116", "Net Fishing at Night on the Sumida River"],
        ["2025.209", "Sewing near the Window"],
        ["1930.2084", "Girl Sewing"],
        ["1987.162", "Weaving and Spinning"],
        ["1915.688", "Harvest on the Roman Campagna"],
        ["1999.49", "End of the Harvest"],
        ["1939.234", "Harvest Time"],
        ["1918.112", "The Gleaners"],
        ["1915.721", "The Tired Gleaner"],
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
lines = """朝のかまど|空がまだ青いうちに手だけが温まる|低い光が鉢と袖に届き、かまどの縁が床に長い影を描く。|炎が片側へ傾いて戻り、座った人の袖に火の色が上る。|2|一番低い光に目線を下ろし、闇を上に残す。|16|火に近い器のふちだけを光らせて深さを出す。
取り分けるパン|同じひとつを待つ食卓|俯角をつけると、両手とパンの間を器が遮らず、隣からの手も残る。|片手がパンの縁へ降り、受け取る側がそっと手を開く。|3|天板の上下で手と衣の色面を分ける。|16|小さな焼き目の明暗を、輪郭と同じくらい大事にする。
繕いの網|黙ったまま呼吸の合う二人|網目の奥に舟を低く置き、明るい袖から手元へ目を下ろせる。|地面の網端が手幅だけ引かれ、もう一人の肘が上がる。|19|二人の仕事を網の対角線で結ぶ。|6|低い舟の上に広い空を残して水辺を示す。
風を待つ箕|風の切れ目を読む緊張|地平線を手より高くして、明るい穀粒と腕の間に風の通り道を残す。|麦が一方向になびき、手が箕の縁へ下がる。|23|横に長い平地を小さな手の動きの後ろに置く。|27|広い空に腕の先が出る角度を探す。
水を上げた後|腕に残っている重み|井戸の石と背を同じ高さで切らず、桶の取っ手が空く角度にした。|息を一度吐いて肩が落ち、桶の取っ手が小さく戻る。|13|石の幅で人との大きさの差を示す。|17|肩から手首までの線に重さを預ける。
市の値段|二人とも譲らない間合い|明と暗で二人を分け、手の間から奥の道が見える。|売り手の指が一度開き、買い手が手のひらを少し返す。|10|賑わいを端へ逃がし、やり取りを囲う。|9|群れを小さなかたまりにして明るい道を残す。
針を休める|外から入る声で手が止まる|袖の光を斜めにたどると、低い開口に小さな二人が見える。|指が止まり、庭の子が半歩近づき、縫い手が顔を上げる。|20|明るい外と近い手の色を響かせる。|21|座る背の傾きで針先までの距離を読ませる。
夕べの数|歩く群れを追う静かな集中|指の向く先に羊の背を並べ、長い影を横切らせて遠さを出す。|指が一頭ずつ左へ送り出すように動き、羊が一歩ずつ進む。|18|視線だけで画面の外に群れを想像させる。|24|遠い反復の間隔を縮め、数が奥へ続くようにする。
木くずに射す光|削る音がふと途切れる|手元の板から足元の木くずまで、斜めの光が一続きになる。|指が板の面をなぞり、足先の木くずが一片ずれる。|22|道具の長い線を手の方向へ収束させる。|15|柱の影と床の光を交互に置いて奥行きを作る。
久しぶりの戸外|明るさに目が慣れるまでの不安|一歩出た衣に日が当たり、戸の内の濃い人影と距離ができる。|前足に少しずつ体重を移し、支えを探す手が止まる。|12|小さな通り抜けの明るさで人の行き先を示す。|11|建物の中で動かない垂直線と人の傾きを比べる。
最後の穂|拾う一粒のために何度も腰を折る|明るい背と奥の暗い背をずらし、指先の先に穂だけを残した。|膝が緩み、指が地面に近づき、奥の一人が先に体を起こす。|26|同じ姿勢の繰り返しに一人だけ高い背を加える。|25|広い畑に暗い帯を作って近景の明るさを際立たせる。
安息の灯|一日の手を休める合図|灯芯とパンの距離が見え、器の影が炎の小ささを伝える。|炎がわずかに伸び、器の影が動き、後ろの両手が下がる。|5|暖色を一点に凝縮し、周囲の衣に余韻を残す。|7|広い寒色の中に短い明るい輪郭を置く。"""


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
