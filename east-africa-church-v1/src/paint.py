"""Pigment fields and an incised fragment. All paths below are drawn in code."""

from PIL import Image, ImageDraw
from form import *
from scipy.interpolate import CubicSpline

TITLE = "大秦景教流行中國碑"
QUOTE = "粵若常然真寂先先而无元窅然靈虗後後而妙有"
# Sixteen-unit brush coordinates, downward positive. A-F are ten through fifteen.
parts = {
    "中": "25D4DA2B25 818F",
    "元": "24C2 18E6 676A4D1F 979DCEEEEC",
    "先": "433517 44B3 8187 18F6 676A5C3E1F 979DBEEEEC",
    "口": "11E1EE1F11",
    "國": "12E1EE1F12 36C5 3C8B 9297ABCEDEDC CAAC8E B2C3",
    "大": "17E6 8176684C1E 879ABBEDFE",
    "女": "632827A9DE C38A6C2F 078698D5",
    "宀": "6273 2425 2362E2C5",
    "寂": "4448 4665 1867 484E3F 1A0D 5A6C 86D6BC7F 88AACCEE",
    "少": "421627 717951 B4D7 D8AB7D3F",
    "常": "2334 7173 C193 1507 15E4D7 2BDADECE 2B2E 797F",
    "後": "412203 54462708 373F A16594 C58868D7 C6E9 997B5D 8ACBAE6F 8BBDEEFE",
    "教": "1352 3136 0766 6345250708 287749 494E3F 0C7A A186 A5E4 D4BB9D7F 879BBDEEFD",
    "无": "24C2 18E6 7476694B2D0F 879D9ECEEEEC",
    "日": "22D1DE2F22 28D7",
    "景": "7475 16E5 7B7E6F 5B4D2E AACE",
    "有": "14E3 7165492B0C 57D6DECFBF 575F 59D8 5CDC",
    "流": "1233 0426 093A4E A1B3 45E4 84766648D7 B5D8 696C4F 999E C8CDDEFEFC",
    "然": "311507 235335381A0B 2536 3334 67E5 A1A5886B 97A9CCFC C2D3 2C1F 5D6F 9CBE DCFE",
    "目": "22D1DE2F22 26D5 2AD9",
    "真": "23D2 8184 35C4CB3C35 37C6 39C8 3BCA 0DFB 6D3F ACCE",
    "碑": "0161 322506 252C 26555B2C A182 73D2D87873 76D5 A3A6896B 5CFB ABAF",
    "秦": "23D2 35B4 17E6 818465483A0C 97BAED 994B 2DDB 797F 6B4D2F 9BCDEE",
    "窅": "5536 94C6",
    "粵": "8162 32C2C9 3239 A46444 4556 A596 4776B6 7479 7749 87A8 1BD9 5A4DBCCEAF8E",
    "而": "13D2 7466 16E5EDDFBE 161F 565D A6AD",
    "若": "14E3 4146 B1A5 18F7 8165492B0C",
    "虗": "7175 73B2 353A2D1F 35E4D6 57B6 656878B8C7 A94B 4B4E 4CDB 9C9E 3FEE",
    "行": "412203 54462708 373F 83D2 76F5 B5BEAFAE",
    "靈": "22D1 1624D3E5 7376 3554 3655 A4C4 A5C5 0CFA 4C2E 4C6E AC9E ACDD 7B7F 0FFE",
}
glyphs = {
    "景": [("日", 2, 0, 11, 4.7), ("景", 0, 0, 15, 15), ("口", 3.54, 6.61, 8.62, 4.14)],
    "國": [("國", 0, 0, 15, 15), ("口", 3.1, 6.71, 4.67, 4.81)],
    "若": [("若", 0, 0, 15, 15), ("口", 4.12, 8.63, 9.83, 6.18)],
    "常": [("常", 0, 0, 15, 15), ("口", 3.66, 4.9, 7.49, 4.21)],
    "寂": [("宀", 0, 0, 15, 13), ("寂", 0, 1, 15, 14)],
    "窅": [("宀", 0, 0, 15, 13), ("窅", 0, 0, 15, 14), ("目", 2.91, 6.37, 9.1, 8.43)],
    "靈": [("靈", 0, 0, 15, 15), *[("口", 0.63 + i * 4.66, 6.42, 4, 3.86) for i in range(3)]],
    "妙": [("女", 0, 0, 7.33, 15), ("少", 6.2, 0, 8.7, 15)],
}


def brush(d, x, y, w, h, ch):
    for k, l, t, r, b in glyphs.get(ch, [(ch, 0, 0, 15, 15)]):
        for trail in parts[k].split():
            p = np.array(
                [
                    [x + (l + r * int(a, 16) / 15) * w / 15, y + (t + b * int(c, 16) / 15) * h / 15]
                    for a, c in zip(trail[::2], trail[1::2])
                ]
            )
            for a, z in zip(p, p[1:]):
                v = unit(z - a)
                a0 = min(w, h) * (0.021 if abs(v[1]) < 0.28 else 0.028)
                if r < 5:
                    a0 *= 0.76
                n = np.array([-v[1], v[0]]) * a0
                center = (a + z) * 0.5
                poly = [
                    a - n * 0.82 - v * a0 * 0.48,
                    center - n * 0.73,
                    z - n * 1.37,
                    z + v * a0 * 0.85,
                    z + n * 1.06,
                    center + n * 0.81,
                    a + n,
                ]
                d.polygon([tuple(v) for v in poly], 255)


def save(name, base, h):
    def image(k, v):
        Image.fromarray(np.uint8(np.clip(v, 0, 255))).save(
            ROOT / "textures" / (name + "_" + k + ".jpg"), quality=96, subsampling=0
        )

    image("base", base)
    y, x = np.gradient(h)
    image("normal", 127.5 + 127.5 * unit(xyz(-x, -y, 1)))


def plaque():
    n = 2048
    mask = Image.new("L", (n, n))
    d = ImageDraw.Draw(mask)
    for i, ch in enumerate(TITLE):
        brush(d, 1261 - 446 * (i // 3), 49 + 196 * (i % 3), 310, 162, ch)
    for i, ch in enumerate(QUOTE):
        brush(d, 1531 - 438 * (i // 5), 753 + 244 * (i % 5), 352, 186, ch)
    t = np.asarray(mask, "f") / 255
    y, x = np.indices(t.shape, dtype="f")
    r = np.random.default_rng(202)
    g = r.normal(0, 6.5, t.shape).astype("f")
    field = (
        124
        + g
        + 6 * cos(0.0074 * x + 0.0091 * y)
        + 5 * sin(0.02 * x - 0.018 * y)
        + 1.9 * sin(0.59 * x + y * 0.37)
    )
    field = field * (1 - 0.769 * t)
    rgb = field[..., None] * np.float32([1.076, 0.986, 0.882])
    save("writing", rgb, -3.8 * t + 0.012 * g)
    (ROOT / "inscription.txt").write_text(TITLE + "\n" + QUOTE + "\n", encoding="utf8")


def mural():
    # Painted directly at the scale of the 69 by 68.5 cm surviving field.
    n = 1024
    base = Image.new("RGB", (n, n), "#c69469")
    draw = ImageDraw.Draw(base)
    dark = "#382533"
    violet = "#542e46"
    light = "#b88294"
    skin = "#f4cb86"
    rim = "#834045"

    def curve(coords, closed=False):
        p = np.asarray(coords)
        if closed:
            p = np.vstack([p, p[0]])
        v = CubicSpline(np.arange(len(p)), p, bc_type="periodic" if closed else "natural")(
            lin(0, len(p) - 1, len(p) * 13)
        )
        return list(map(tuple, v))

    def stroke(c, w, *p):
        draw.line(curve(p), fill=c, width=w, joint="curve")

    def patch(c, *p, edge=dark, w=8):
        q = curve(p, True)
        draw.polygon(q, c)
        if edge:
            draw.line(q, fill=edge, width=w, joint="curve")

    def oval(x, y, a, b, c):
        draw.ellipse((x - a, y - b, x + a, y + b), fill=c)

    patch(
        violet,
        (2, 1044),
        (95, 789),
        (163, 320),
        (271, 101),
        (455, 56),
        (661, 124),
        (802, 330),
        (858, 697),
        (1023, 1010),
    )
    patch(
        light,
        (142, 938),
        (231, 407),
        (336, 212),
        (450, 108),
        (666, 204),
        (756, 367),
        (748, 619),
        (882, 983),
        (521, 1091),
    )
    patch(
        "#e7bc77",
        (230, 780),
        (265, 449),
        (352, 243),
        (472, 191),
        (677, 289),
        (716, 418),
        (737, 853),
        (547, 967),
    )
    patch(
        skin, (342, 263), (465, 203), (594, 259), (661, 419), (631, 647), (528, 782), (421, 749), (318, 536)
    )
    patch("#c78651", (353, 353), (342, 500), (397, 700), (333, 612), (319, 475), edge=None)
    stroke(dark, 16, (297, 311), (429, 187), (541, 189), (678, 282))
    stroke(rim, 8, (332, 313), (415, 252), (547, 230), (618, 271))
    for mid in [411, 577]:
        patch(
            "#fff0c7",
            (mid - 66, 438),
            (mid - 31, 397),
            (mid + 22, 395),
            (mid + 65, 428),
            (mid + 18, 465),
            (mid - 22, 464),
            w=9,
        )
        oval(mid + 5, 429, 33, 39, violet)
        oval(mid + 6, 425, 23, 33, dark)
        oval(mid + 14, 407, 6, 7, "#f0d5ab")
        stroke(violet, 13, (mid - 68, 392), (mid - 37, 358), (mid + 18, 354), (mid + 58, 374))
        stroke(light, 8, (mid - 55, 466), (mid + 6, 485), (mid + 50, 463))
    stroke(dark, 10, (467, 389), (480, 418), (471, 520), (467, 556), (508, 574), (529, 558))
    stroke(rim, 6, (505, 431), (507, 509), (522, 542))
    patch(
        "#ab493a", (442, 639), (489, 622), (509, 626), (527, 620), (563, 635), (512, 657), (486, 654), w=5
    )
    stroke(dark, 6, (447, 637), (483, 636), (506, 640), (557, 636))
    for j in range(3):
        stroke(
            violet, 14, (175 + j * 32, 817), (229 + j * 29, 606), (251 + j * 27, 354), (362 + j * 30, 158)
        )
        stroke(dark, 9, (765 + j * 33, 971), (721 + j * 26, 738), (725 + j * 31, 511), (689 + j * 36, 294))
    patch(violet, (301, 802), (431, 877), (571, 859), (707, 758), (711, 880), (596, 972), (334, 982))
    stroke("#eca978", 14, (315, 854), (486, 924), (651, 861), (716, 807))
    # The index finger lies over the lips. Hollow edge, nail and joint lines.
    patch(
        skin,
        (259, 1035),
        (295, 853),
        (297, 738),
        (325, 700),
        (372, 720),
        (452, 642),
        (478, 610),
        (498, 617),
        (494, 653),
        (411, 778),
        (399, 913),
        (363, 1054),
    )
    for j in range(3):
        stroke(
            violet,
            7,
            (308 + 24 * j, 742 + 13 * j),
            (335 + 26 * j, 794 + 16 * j),
            (334 + 25 * j, 856 + 14 * j),
        )
    stroke(rim, 6, (450, 691), (469, 694))
    stroke(violet, 6, (475, 641), (483, 622), (493, 630))
    stroke(rim, 5, (297, 926), (338, 941), (373, 927))
    rgb = np.asarray(base, "f")
    y, x = np.indices((n, n), dtype="f")
    r = np.random.default_rng(524)
    grain = r.normal(0, 1, (n, n))
    fleck = (
        sin(x * 0.459 + y * 0.56)
        + sin(y * 0.197 - x * 0.165)
        + 0.71 * sin(y * 0.055 + 0.151 * x)
        + grain * 0.819
        > 2.72
    )
    pigment = (
        rgb * (0.963 + 0.052 * sin(x * 0.013 + y * 0.031) + 0.042 * cos(0.176 * x - 0.011 * y))[..., None]
        + 7.61 * grain[..., None]
    )
    pigment[fleck] = [201, 158, 108]
    save("fresco", pigment, 0.121 * grain - 0.39 * fleck)


if __name__ == "__main__":
    mural()
    plaque()
