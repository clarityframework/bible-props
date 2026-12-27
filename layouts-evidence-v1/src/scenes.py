from math3d import *

titles = [
    "開いた本と欠けた皿",
    "掘り出した壺",
    "二枚の写本の一字",
    "銀貨三十枚",
    "地図の上の小石",
    "封を切った手紙",
    "すり切れたサンダル",
    "名を削った石",
    "巻物のない一区画",
    "印石と粘土の跡",
    "二つに割れた冠",
    "一行にだけ差す光",
]
purpose = [
    "読みかけの場所に生活の跡を残す",
    "土を払うと口が現れる驚き",
    "一致していた行が一か所だけ違う不安",
    "一枚ずつ数える重み",
    "石の位置で行き先が定まる",
    "開けたあとには戻せない",
    "足を止めた後に旅の長さを感じる",
    "読める文字が残るほど消した所が気にかかる",
    "一本の欠落を暗さで示す",
    "左右が逆になることに気付く",
    "権威の輪が閉じなくなる",
    "数の列から一件を探し当てる",
]
moves = [
    "窓布が揺れ、欠けた縁の影が紙の隅を往復する。",
    "土埃が壺の肩を横切り一度だけ光る。",
    "二枚の上で窓の光がゆっくり右へ移り、朱の字で止まる。",
    "戸がわずかに開き、手前の銀から順に光が走る。",
    "細い雲の影が海から陸へ移り、小石だけが明るく残る。",
    "風で紙の隅だけが一度上がり、二つの印片は動かない。",
    "通り過ぎる影が踵で細くなり、つま先から抜ける。",
    "斜めの光が少し下がり、削り跡の影が長くなる。",
    "すきまの奥を横切る光が次の巻物で止まる。",
    "窓布を少し引くと、石の反射が消え粘土の花が浮かぶ。",
    "雲が切れ、二つの縁の光が割れ目の両端で止まる。",
    "桟の影が一行分だけ寄って止まり、赤い一段が残る。",
]
labels = {
    "jar": "水がめ",
    "flask": "油壺",
    "dish": "欠けた皿",
    "cup": "片手杯",
    "lamp": "土の灯",
    "chisel": "たがね",
    "shoe": "すり切れた履物",
    "bag": "革袋",
    "weight": "金属の分銅",
    "spoon": "木の匙",
    "codex": "開いた冊子",
    "letter": "開いた手紙",
    "coin": "銀貨",
    "stamp": "花の印石",
    "print": "粘土に残る花",
    "soil": "掘り口の土",
    "pageA": "写本の丸い字",
    "pageB": "写本の開いた字",
    "seal": "赤い封の破片",
    "waxbit": "封の小片",
    "halfseal": "割れた片割れ",
    "scroll": "巻物",
    "crown": "冠の半分",
    "chip": "小石",
    "chalk": "白い石",
    "clod": "土塊",
    "strip": "細い筆軸",
    "stone": "字を削った石板",
    "register": "長い表",
    "map": "海岸の略図",
    "wood": "卓",
    "slate": "石台",
    "felt": "布張りの台",
    "earth": "地面",
    "tile": "石床",
    "rail": "棚板",
}
surfaces = "wood earth wood felt wood wood tile slate wood wood felt wood".split()
levels = [0.743, 0.028, 0.771, 0.724, 0.758, 0.732, 0.018, 0.061, 1.17, 0.786, 0.092, 0.765]


def prop(key, x, y, z, angle=0, scale=1, role="主役", depth="中", on=0, tint=(1, 1, 1)):
    q = scale_info(key)[1] * scale
    return dict(
        asset=key,
        kind=labels[key],
        role=role,
        plane=depth,
        base_m=V([x, y, z], float),
        yaw_deg=angle,
        size_m=q,
        support=on,
        tint=tint,
    )


def main_items(n, k):
    h = levels[n - 1]
    items = [
        prop(surfaces[n - 1], 0, 0, 0, 0, [3.4, 3.4, h] if n == 2 else [2.16, 1.68, h], "支え", "奥", None)
    ]

    def add(key, x=0, y=0, r=0, s=1, role="主役", on=0, tint=(1, 1, 1)):
        z = h if not on else items[on]["base_m"][2] + items[on]["size_m"][2]
        items.append(prop(key, x, y, z, r, s, role, "中", on, tint))

    if n == 1:
        add("codex", -0.091, 0.014)
        add("dish", 0.211, -0.014, [0, 30, -40, -15, 36][k], 1, tint=[1.32, 0.96, 0.64])
    if n == 2:
        add("jar", r=k * 57, tint=[1.16, 0.91, 0.64])
        add("soil", *scale_info("soil")[0][:2], role="掘り口")
    if n == 3:
        add("pageA", -0.088, 0.003, -1.4)
        add("pageB", 0.089, -0.004, [1, 5, 0, -2, 3][k])
    if n == 4:
        rng = np.random.default_rng(87 + k)
        rows = [[6] * 5, [10] * 3, [4, 5, 6, 7, 8], [5, 5, 5, 5, 5, 5], [8, 8, 8, 6]][k]
        for j, m in enumerate(rows):
            for i in range(m):
                dx = 0.0233 * i - 0.0233 * (m - 1) / 2
                dy = 0.023 * (j - (len(rows) - 1) / 2)
                if k == 3:
                    dx -= 0.0065 * (j - 2.5)
                if k == 4 and j == 3 and i == 5:
                    dx += 0.029
                    dy += 0.006
                add(
                    "coin",
                    dx + rng.uniform(-0.0016, 0.0016),
                    dy + rng.uniform(-0.0016, 0.0016),
                    rng.uniform(-175, 175),
                    tint=[rng.uniform(0.77, 1.05)] * 3,
                )
    if n == 5:
        add("map", tint=[0.83, 0.81, 0.68])
        add("chip", 0, 0, k * 35, 1.24, on=1, tint=[0.48, 0.49, 0.54])
    if n == 6:
        add("letter", r=1)
        add("seal", 0.051, -0.106, -18, 1.03)
        add("halfseal", 0.077, -0.104, 11)
    if n == 7:
        add("shoe", r=[-12, 0, 14, 45, -27][k], tint=[1.33, 1.10, 0.77])
    if n == 8:
        add("stone", tint=[0.86, 0.87, 1])
    if n == 9:
        for j in [-3, -2, -1, 1, 2, 3]:
            add(
                "scroll",
                j * 0.078,
                (0.006 * (abs(j) % 3) - 0.012),
                0,
                [0.90 + 0.022 * (j % 4), 0.87 + 0.029 * (j % 5), 0.9 + 0.021 * (j % 5)],
                tint=[1, 0.86 + 0.04 * (j % 4), 0.76],
            )
        # Solid parts of a low open cabinet
        items[0]["size_m"] = V([0.67, 0.4, h])
        items[0]["base_m"][1] = 0.038
        add("rail", 0, 0.208, 0, [0.67, 0.033, 0.238], role="背板")
        for d in [-1, 1]:
            add("rail", d * 0.317, 0.017, 0, [0.034, 0.34, 0.228], role="側板")
    if n == 10:
        add("stamp", -0.0175, 0.001, 14 + 4 * k, 1, tint=[0.74, 0.84, 0.91])
        add("print", 0.0107, -0.001, -7, tint=[1.38, 1.3, 1.28])
    if n == 11:
        add("crown", -0.015, 0.087, 0)
        add("crown", 0.022, -0.073, 180, tint=[0.8, 0.73, 0.69])
    if n == 12:
        add("register")
    return items
