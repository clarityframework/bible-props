"""Independent file check at 320 pixels. This measurement is not a human vote."""

import numpy as np
from PIL import Image
from export import names, ROOT, save_json


def features(path):
    with Image.open(path) as image:
        assert image.size == (1920, 1080)
        y = np.array(image.convert("L").resize((320, 180), Image.Resampling.BOX), float)
    gy, gx = np.gradient(y)
    w = np.hypot(gx, gy)
    a = np.rint(np.arctan2(gy, gx) * 8 / np.pi).astype(int) % 8
    hist = np.stack(
        [np.where(a == i, w, 0).reshape(9, 20, 16, 20).sum((1, 3)) for i in range(8)], 2
    )
    return np.sqrt(hist)


def compare():
    x = np.stack(
        [
            [features(ROOT / "preview" / f"{key}-{kind}.jpg").ravel() for key in names]
            for kind in ["then", "now"]
        ]
    )
    x /= np.maximum(np.linalg.norm(x, axis=2, keepdims=True), 1.0e-8)
    scores = x[0] @ x[1].T
    best = np.argmax(scores, axis=1)
    save_json(
        ROOT / "checks" / "pairs.json",
        dict(
            rows_then_columns_now=names,
            orientation_cosine=scores.round(5).tolist(),
            best=[names[i] for i in best],
            agreements=int((best == np.arange(len(names))).sum()),
        ),
    )
    print(np.round(scores, 3), best)


if __name__ == "__main__":
    compare()
