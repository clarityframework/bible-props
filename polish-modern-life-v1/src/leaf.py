"""Hand drafted, single-stroke capitals for an open English Psalter."""

from PIL import Image, ImageDraw
import numpy as np
from materials import ROOT

ALPHA = {
    "A": "074087 2565",
    "B": "070060817443 43748707",
    "C": "8160200116276786",
    "D": "0700407285744707",
    "E": "80000787 0363",
    "F": "070080 0363",
    "G": "81602001162767868353",
    "H": "0007 0383 8087",
    "I": "1070 4047 1777",
    "J": "2080 60662706",
    "K": "0007 8005 3387",
    "L": "000787",
    "M": "0700448087",
    "N": "07008780",
    "O": "200116276786816020",
    "P": "07006081836303",
    "Q": "200116276786816020 5687",
    "R": "07006081836303 4387",
    "S": "8160200113236375866706",
    "T": "0080 4047",
    "U": "000627678680",
    "V": "004780",
    "W": "0027446780",
    "X": "0087 8007",
    "Y": "004480 4447",
    "Z": "00800787",
    "2": "01206081830787",
    "3": "00805375866706",
    "4": "7067 700585",
    "5": "80000363858707",
}
TEXT = [
    "THE LORD IS MY SHEPHERD I SHALL NOT WANT HE MAKETH ME TO LIE DOWN IN GREEN PASTURES HE LEADETH ME BESIDE THE STILL WATERS HE RESTORETH MY SOUL HE LEADETH ME IN THE PATHS OF RIGHTEOUSNESS FOR HIS NAMES SAKE YEA THOUGH I WALK THROUGH THE VALLEY OF THE SHADOW OF DEATH I WILL FEAR NO EVIL FOR THOU ART WITH ME THY ROD AND THY STAFF THEY COMFORT ME THOU PREPAREST A TABLE BEFORE ME IN THE PRESENCE OF MINE ENEMIES THOU ANOINTEST MY HEAD WITH OIL MY CUP RUNNETH OVER SURELY GOODNESS AND MERCY SHALL FOLLOW ME ALL THE DAYS OF MY LIFE AND I WILL DWELL IN THE HOUSE OF THE LORD FOR EVER",
    "THE EARTH IS THE LORDS AND THE FULNESS THEREOF THE WORLD AND THEY THAT DWELL THEREIN FOR HE HATH FOUNDED IT UPON THE SEAS AND ESTABLISHED IT UPON THE FLOODS WHO SHALL ASCEND INTO THE HILL OF THE LORD OR WHO SHALL STAND IN HIS HOLY PLACE HE THAT HATH CLEAN HANDS AND A PURE HEART WHO HATH NOT LIFTED UP HIS SOUL UNTO VANITY NOR SWORN DECEITFULLY HE SHALL RECEIVE THE BLESSING FROM THE LORD AND RIGHTEOUSNESS FROM THE GOD OF HIS SALVATION THIS IS THE GENERATION OF THEM THAT SEEK HIM THAT SEEK THY FACE O JACOB SELAH LIFT UP YOUR HEADS O YE GATES AND BE YE LIFT UP YE EVERLASTING DOORS AND THE KING OF GLORY SHALL COME IN",
]


def sheets():
    import textwrap

    n = 2048
    out = Image.new("RGB", (n, n), (238, 226, 195))
    draw = ImageDraw.Draw(out)

    def write(x, y, text, s, color):
        for j, ch in enumerate(text):
            if ch == " ":
                continue
            for v in ALPHA[ch].split():
                draw.line(
                    [
                        (x + s * (j * 11 + int(a)), y + 1.883 * s * int(b))
                        for a, b in zip(v[::2], v[1::2])
                    ],
                    color,
                    width=max(2, round(1.48 * s)),
                    joint="curve",
                )

    for i, text in enumerate(TEXT):
        x = 1024 * i
        draw.line([x + 81, 238, x + 943, 238], fill=(133, 67, 38), width=3)
        write(x + 285, 133, "PSALM " + str(23 + i), 5.51, (134, 37, 23))
        write(x + 384, 311, "HOLY BIBLE", 2.47, (90, 53, 36))
        lines = textwrap.wrap(text, 16)
        split = (len(lines) + 1) // 2
        for j, row in enumerate(lines):
            write(x + 94 + (j // split) * 443, 439 + (j % split) * 61, row, 2.315, (37, 28, 21))
        draw.line([x + 512, 425, x + 512, 1831], fill=(104, 70, 51), width=2)
    out.save(ROOT / "maps/script_color.jpg", quality=97, subsampling=0)
    Image.new("RGB", (n, n), (128, 128, 255)).save(ROOT / "maps/script_normal.jpg", quality=95)


if __name__ == "__main__":
    sheets()
