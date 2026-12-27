"""Editorial choices for twelve independent studies. Reference numbers are museum accessions."""

title = "光の通る広間"
subtitle = "列柱の間の人と席"
picks = [3, 5, 3, 4, 3, 4, 1, 4, 4, 5, 2, 4]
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
        ["1981.14", "ローマの回廊の眺め"],
        ["1940.560", "Interior of a Cathedral"],
        ["1927.123", "Entrance to the Tombs of the Kings, Jerusalem"],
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
lines = """壇の奥行き|近寄りがたい空席|手前の横切る影をいくつも越えて、赤い背と四段の縁にたどり着く。|奥で控える二人のうち一人だけが顔を上げる。|1|高座と床を階段で切り離す。|17|背の高い開口で奥の小さな物に視線を集める。
両側の席|一人の意見を待つ二つの列|俯瞰で空いた通路と足の向きが読め、光の帯が片方の列だけを拾う。|白い衣の人が片手を上げ、向かいの一人が前へ傾く。|3|向かい合う席の間に卓の面を見せる。|14|対になる柱の列から奥行きを拾う。
柱のすき間|別の人の発言を立ち聞きする距離|左右の暗い縦線の間に、上げた手と座る人の横顔が一緒に収まる。|話し手が指を返し、近い席の肩が少し動く。|11|手前の柱で一部を隠すと見る位置が伝わる。|0|輪の切れ目から手に目を誘導する。
高廊|議場を一望できる遠さ|低く切った笠木の奥に、傾いた席の輪と発言者を同時に見渡せる。|輪の中央で向きが半歩変わり、客の目が順にそちらを追う。|14|高低二つの通路を手前の縁と奥の壁で分ける。|4|小さな頭の向きで群像に中心が生じる。
立ったひとり|場の均衡を変える動き|空いた背もたれと低い頭の列が、ひとりの高さを測る目盛りになる。|膝を伸ばし切って肩を落とし、次の一言をためる。|0|一人の高さを周りの低い頭の列で示す。|16|繰り返す柱の中で一人の立ち姿を抜き出す。
記名の列|順番が迫る緊張|手前の紙から立っている人へ、その肩から奥の列へと視線が流れる。|先頭の人が葦ペンへ右手を伸ばし、次の人がわずかに進む。|4|斜めに並ぶ肩で順番を示す。|3|水平な卓の端に手元の動きを集める。
敷居の影|外から訪れた人の気配|入口の明るさが一人の暗い輪郭を囲み、室内の客を右端に残せる。|立ち止まった人の袖が落ち着き、手前の客が振り向く。|18|小さな人物が門の大きさを伝える。|15|奥の明部と近い柱の陰で通路に方向を与える。
散会|今しがたまで人がいた空洞|向きの違う座面と紙の間で、一つの赤い椅子だけが斜光を受ける。|奥を去る足取りに遅れて、落ちた紙の角が小さく動く。|16|斜めの光を床に残して時間を示す。|15|誰もいない空間で壁の足元と床の継ぎ目を生かす。
梁の下|一人の小ささと天井の遠さ|床から梁まで続く太い柱と、光の中の白い背を同じ画面で測れる。|小さな背がわずかに天井を仰ぎ、奥の人が柱へ進む。|17|人物を下に寄せて上に建物の量を取る。|11|大きな縦線の根元と人の頭を近づけて比べる。
格子の光|床の上を通り過ぎる一瞬|長方形の明暗を見下ろすと、歩く一人の白い肩が模様から浮く。|片足が暗い桟の影を越え、細い光が背を横切る。|16|窓の区切りを床の光でも繰り返す。|11|床の長い投影を人物と交わらせる。
声の届かない所|周囲から離れた小声のやりとり|太い柱の足元で二人の肩を寄せ、奥に座る人との距離を見せる。|暗い側の人が耳を寄せ、相手の手が胸元へ戻る。|3|横顔の間隔で声の小ささを表せる。|15|柱の側面で表に出ない場所を区切る。
告知の卓|全員の視線が一人へ移る合図|左右の列の先で、白い両腕と机上の記録が縦に並ぶ。|読み手が紙から目を上げ、片側の列がわずかに動く。|0|語る人の明るさに向けて客の体を回す。|1|上段の人と手前の物を重ねずに関係づける。"""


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
