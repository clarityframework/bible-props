"""Score candidate caption fields on the actual miniatures, with a subject veto."""

from pathlib import Path
import numpy as np
from PIL import Image


def integral(a):
    return np.pad(a.astype(float).cumsum(0).cumsum(1), ((1, 0), (1, 0)))


def rects(a, w, h):
    step = 4 if a.shape[1] > 512 else 2
    return a[h::step, w::step] + a[:-h:step, :-w:step] - a[h::step, :-w:step] - a[:-h:step, w::step]


def quiet(gray, protect):
    # All windows cover at least 25% of the sensor, no tray or overpaint.
    H, W = gray.shape
    gx, gy = np.gradient(gray)
    edges = integral(np.hypot(gx, gy))
    mean = integral(gray)
    squares = integral(gray**2)
    body = integral(protect)
    best = None
    area = W * H // 4
    for w in sorted(set(round(W * t / 32) for t in range(8, 33))):
        h = (area + w - 1) // w
        n = h * w
        pixels = rects(body, w, h)
        value = rects(mean, w, h) / n
        sd = np.sqrt(np.maximum(0, rects(squares, w, h) / n - value**2))
        edge = rects(edges, w, h) / n
        score = edge + 0.29 * sd + 2.4 * np.minimum(1, value * (255 - value) / 9000) + pixels * 1000
        y, x = map(int, np.unravel_index(score.argmin(), score.shape))
        if best is None or best[0] > score[y, x]:
            step = 4 if W > 512 else 2
            best = (
                score[y, x],
                dict(
                    xywh_px=[x * step, y * step, w, h],
                    reference_px=[W, H],
                    xywh=[x * step / W, y * step / H, w / W, h / H],
                    area=w * h / (W * H),
                    mean_y=round(float(value[y, x]), 3),
                    sigma_y=round(float(sd[y, x]), 3),
                    gradient_mean=round(float(edge[y, x]), 3),
                    overlaps_px=int(pixels[y, x]),
                    ink="墨" if value[y, x] > 135 else "白",
                ),
            )
    return best[1]


def masks(d, ids, gray):
    def inside(pred):
        return np.isin(ids, [j for j, p in enumerate(d["objects"]) if pred(p)])

    focus = inside(lambda p: p["is_subject"])
    people = inside(lambda p: "pose" in p)
    fore = inside(lambda p: p["layer"] == "手前")
    if d["scene"] == "05":
        c = d["camera"]
        a = np.array(c["axis"])
        side = np.cross(a, [0, 0, 1])
        side /= np.linalg.norm(side)
        up = np.cross(side, a)
        sun = np.array(d["light"]["toward_sun"])
        h, w = gray.shape
        m = w * c["lens_mm"] / 36 / np.dot(sun, a)
        x, y = w / 2 + m * np.dot(side, sun), h / 2 - m * np.dot(up, sun)
        v, u = np.ogrid[:h, :w]
        rr = m * np.radians(d["light"]["eclipse_radius_deg"])
        dist = np.hypot(u + 0.5 - x, v + 0.5 - y)
        assert rr * 1.2 < min(x, w - x, y, h - y) and (ids[dist < rr * 1.19] == -1).all(), (
            d["code"],
            x,
            y,
        )
        focus |= dist < rr * 1.84
    # Protect a compact group of stars instead of reserving every star in the sky.
    h, w = gray.shape
    v, u = np.ogrid[:h, :w]
    if d["scene"] == "10":
        r = round(w * 0.054)
        score = rects(integral((ids == -1) & (gray > 95)), 2 * r, 2 * r)
        y, x = np.unravel_index(score.argmax(), score.shape)
        step = 4 if w > 512 else 2
        assert score.max() > 0
        focus |= (ids == -1) & (np.hypot(u - (x * step + r), v - (y * step + r)) <= r)
    if d["scene"] in {"06", "08", "09"}:
        # Protect the ground detail by the jars and the patch of street below the vanishing point.
        y, x = np.nonzero(focus)
        assert len(x)
        cx = x.mean() if d["scene"] == "08" else w * 0.5
        cy = y.max() + 0.05 * h if d["scene"] == "08" else h * 0.73
        focus |= (ids == 0) & (np.hypot(u - cx, v - cy) < w * 0.072)
    return focus, people, fore


def measure(d, folder=Path("work/mini")):
    key = d["code"]
    v = np.asarray(Image.open(folder / (key + ".jpg"))).astype(float)
    gray = v @ [0.2126, 0.7152, 0.0722]
    with np.load(folder / (key + ".npz")) as f:
        ids = f["ids"]
    focus, people, fore = masks(d, ids, gray)
    assert focus.any(), key
    d["text_area"] = quiet(gray, focus | people)
    y, x = np.nonzero(focus)
    # Difference between lit and unlit sides of a silhouette across 4 pixels.
    pairs = []
    for axis in (0, 1):
        u = gray if axis else gray.T
        f = focus if axis else focus.T
        pairs.extend(np.abs(u[:, 4:] - u[:, :-4])[f[:, 4:] != f[:, :-4]])
    d["view_test"] = dict(
        foreground_pct=round(float(fore.mean() * 100), 4),
        subject_pct=round(float(focus.mean() * 100), 4),
        centroid_uv=[
            round(float(z.mean() + 0.5) / size, 4)
            for z, size in ((x, gray.shape[1]), (y, gray.shape[0]))
        ],
        edge_delta_y95=round(float(np.percentile(pairs, 95)), 3),
        sky_pct=round(float((ids == -1).mean() * 100), 4),
        visible=[p["id"] for i, p in enumerate(d["objects"]) if (ids == i).any()],
    )
    return d
