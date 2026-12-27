"""Stroke forms in a six by eight writing square. Lunate sigma."""

from form import ROOT
from PIL import Image, ImageDraw
import numpy as np, unicodedata

D = {
    "Α": "083068 1555",
    "Β": "0800405162534303 034364674808",
    "Γ": "080060",
    "Δ": "08306808",
    "Ε": "601001071868 0343",
    "Ζ": "00600868",
    "Η": "0008 6068 0464",
    "Θ": "10204051626557482817050210 1454",
    "Ι": "1050 3038 1858",
    "Κ": "0008 6005 2368",
    "Λ": "083068",
    "Μ": "0800366068",
    "Ν": "08006860",
    "Ξ": "0060 1454 0868",
    "Ο": "10204051626557482817050210",
    "Π": "08006068",
    "Ρ": "0800405162634404",
    "Σ": "61402011020517284867",
    "Τ": "0060 3038",
    "Υ": "003460 3438",
    "Φ": "3038 124253654616050312",
    "Χ": "0068 0860",
    "Ψ": "3038 000314546360",
    "Ω": "0828180702112040516267584868",
}


def letters(year):
    text = (ROOT / f"greek/{year}.txt").read_text()
    return "".join(x.upper() for x in unicodedata.normalize("NFD", text) if x.isalpha())


def write():
    n = 1536
    y, x = np.mgrid[:n, :n].astype("f")
    for k in ("leaf", "draft"):
        r = np.random.default_rng(452 + (k == "draft"))
        grain = (
            1
            + r.normal(0, 0.027, x.shape)
            + 0.014 * np.sin(0.657 * y + 0.008 * x)
            + 0.015 * np.cos(y * 0.016 + np.sin(x * 0.018))
        )
        grain -= 0.088 * ((x / n - 0.43) ** 2 + (y / n - 0.53) ** 2)
        img = Image.fromarray((grain[..., None] * [246, 225, 186]).clip(0, 255).astype("B"))
        draw = ImageDraw.Draw(img)

        def glyph(ch, x0, y0, step, col):
            w = r.uniform(0.871, 1.03) * step
            h = r.uniform(0.949, 1.033) * step
            for line in D[ch].split():
                dots = [
                    (x0 + w * int(a) + r.normal(0, 0.42), y0 + h * int(b) + r.normal(0, 0.41))
                    for a, b in zip(line[::2], line[1::2])
                ]
                for (a, b), (c, d) in zip(dots, dots[1:]):
                    thickness = step * (0.47 + 0.445 * abs(d - b) / max(1, np.hypot(d - b, c - a)))
                    draw.line([a, b, c, d], fill=col, width=max(2, round(thickness)))
                for a, b in [dots[0], dots[-1]]:
                    draw.line(
                        [a - step * 0.51, b, a + step * 0.51, b], width=round(0.44 * step), fill=col
                    )

        source = letters(325)
        # Dittography in the working copy. Strike only the extra word.
        place = source.index("ΠΑΤΕΡΑ")
        if k == "draft":
            source = source[:place] + "ΘΕΟΝ" + source[place:]
        for j, ch in enumerate(source[: 24 * 14]):
            row, i = divmod(j, 24)
            a, b = 111 + 55 * i, 91 + 97 * row
            b += r.normal(0, 1.38) + 3 * np.sin(0.31 * i + row)
            shade = int(r.integers(0, 25))
            glyph(ch, a, b, 6.78, (51 + shade, 31 + shade, 20 + shade))
            if k == "draft" and place <= j < place + 4:
                draw.line([a - 6, b + 22, a + 51, b + 31], (124, 39, 21), 5)
                draw.line([a - 7, b + 42, a + 53, b + 36], (135, 45, 33), 3)
        img.save(ROOT / f"textures/{k}_base.jpg", quality=97, subsampling=0)
        Image.new("RGB", (n, n), (128, 128, 255)).save(ROOT / f"textures/{k}_normal.jpg", quality=94)


if __name__ == "__main__":
    write()
