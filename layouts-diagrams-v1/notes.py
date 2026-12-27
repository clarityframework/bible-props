"""Editorial choices for twelve independent studies. Reference numbers are museum accessions."""

title = "光と物で数える"
subtitle = "順序、境目、つながり"
picks = [4, 2, 4, 1, 4, 4, 3, 2, 4, 2, 3, 4]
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
        ["2023.38", "Strandgade, Sunshine"],
        ["2024.85", "The Holy Family in an Interior"],
        ["1967.16", "An Elderly Man in Prayer"],
        ["1931.269", "At the Window II"],
        ["1962.292", "Wineglass and a Bowl of Fruit"],
        ["1992.71", "Ghost and Oil Lamp"],
        ["1949.565", "View of Venice"],
        ["2020.276.15", "Nuova pianta di Roma（索引）"],
        ["1926.504", "Vaulted Staircase"],
        ["1962.114", "Monumental Vaulted Hall with Staircase"],
        ["1977.5", "Sericulture (The Process of Making Silk)"],
        ["1987.162", "Weaving and Spinning"],
        ["1994.186", "Temple at Naveshera, Kashmir, India"],
        ["1994.18", "Avenue of the Banian Trees, Seringham, India"],
        ["1989.27", "View of the Small Grotto toward the Deer Pond, Bois de Boulogne"],
        [
            "2020.213",
            "South Façade of the Quadrangle of the Nayak Darbar Hall, Thanjavur",
        ],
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
lines = """時を刻む六つの石|一つの節目を挟む時間の長短|赤い石の左右に広い間があり、二つと三つの小石も数えられる。|奥の人が体重を移して、机の向こうの影が少し短くなる。|20|色を一点に集め、隣の小物との間を暗く落とす。|7|細い水平線に沿う人影を間隔の違いで分ける。
足を止める境|越えるか迷う細い国境|光が手前から二人の間を抜け、どちらの側にいるか足元で読める。|手前の人がかかとを上げ、光の手前でまた下ろす。|16|開口から離れた床に窓の明るさをもう一度置く。|29|暗い両脇が明るい道の行き先を決める。
三つと五つ|同じ器で量の差を測る|全ての口が見え、列の中より二組の間が広い。|奥で数える人の片袖が動き、影の先が一度伸びる。|10|まとまりごとに違う大きさの空地を挟む。|31|同じ幅の柱を重ねず、間の暗さを揃える。
背丈を映す壁|同じ形が二倍になる驚き|低い光で大小の影が台のすぐ上から立ち上がり、壺の輪郭と離れる。|雲が薄くなり、二つの影の縁が一緒に濃くなる。|28|明るい壁面と暗い屋根で建物の高さを比べさせる。|15|壁の切れ目に落ちる暗部で同じ形の奥行きを測る。
四人をつなぐ糸|間の一人で関係がつながる緊張|手前と奥の駒が交互に並び、糸とその影を別々にたどれる。|中央の糸だけがかすかにたわみ、影が遅れずに揺れる。|27|離れた道具の斜線を二人の手元に向ける。|26|工程の変化を横へ読む向きで揃える。
砂の渡し場|道と川を指先でたどる近さ|斜め上から三つの輪を一度に見せ、川と点の道の太さを分けた。|風で溝の縁の細かな砂が奥へ流れる。|22|水の帯を太く保ち、小道と見分けられるようにする。|8|岸の屈曲に合わせて川の幅を変える。
巻物から開いた本へ|三つの時代を目で上る感覚|上の頁、中央の背、下の丸い巻物が同時に見えている。|開いた本の右の角が空気を含んで少し浮き、戻る。|14|高さごとに違う間隔で形を並べる。|18|手元の紙を小さく明るく残して目線を導く。
釣り合う二皿|わずかな偏りにも気づく静けさ|明るい支点を壁に抜き、二枚の皿と台の分銅に間を置いた。|左の皿がわずかに下がり、左右が同じ高さに戻る。|25|建物の水平線を目安にし、左右の高さを比べさせる。|3|卓の縁を通して左右の手の位置を読ませる。
七つの灯|違う場所に同じ明かりがともる安心感|七つの火が浅い弧を描き、隣の火と重ならず奥に暗さが残る。|火先が順に少し傾き、机に落ちた光の縁も揺れる。|21|小さな炎だけで長い縦線の先へ視線を誘う。|5|下からの明かりは近くの手までに絞る。
二人の窓|同じ部屋から別の景色を選ぶ隔たり|一本の柱を挟み、木を見る白い背と空を見る濃い背が分かれる。|窓の外の葉だけが動き、反対側の人は少し顎を上げる。|17|窓辺の狭い明部に人の肩を重ねる。|19|頭の向きの違いで同じ窓の内側を分ける。
段ごとの出来事|今が六つの出来事のどこにあるか|影で六本の段鼻を区切り、下から四つ目の赤だけに色を集めた。|横の人が一歩近づき、最下段に袖の影がかかる。|24|明るい段と暗い奥で昇る方向を伝える。|11|大きな柱の間に小さな目印を置く。
つながる言葉|割れ目を越えて読める瞬間|文字の溝にも割れ目にも陰が残り、左右の端まで行を追える。|薄い雲が動き、刻んだ文字の内側が少しずつ暗くなる。|23|狭い欄をまたいでも行の高さを揃えて読む方向を保つ。|13|斜めの光が石と石の境を残す。"""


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
