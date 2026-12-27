"""Statistics are estimated from the first visibility ray of each pixel."""

import numpy as np


def measure(a, im, mask):
    h, w = mask.shape
    ids = [o["id"] for o in a["objects"]]
    focus = ids.index(a["subject"]) + 1
    y, x = np.nonzero(mask == focus)
    assert len(x) > 0, a["id"]
    density = np.asarray(im.convert("L"), dtype=float) / 255
    dy, dx = np.gradient(density)
    people = np.isin(mask, [i + 1 for i, o in enumerate(a["objects"]) if "pose" in o])
    dids = set(a["diagram"]["order"])
    important = [
        o["id"]
        for o in a["objects"]
        if o["id"] in dids
        or o["model"] in ("stone", "blaze", "token", "scales")
        or (a["id"].startswith("10-") and "pose" in o)
    ]
    diagram = np.isin(mask, [ids.index(j) + 1 for j in important])
    priority = np.stack(
        [mask == focus, people, density, density**2, abs(dx) + abs(dy), diagram], 2
    )
    sums = np.pad(priority.cumsum(1).cumsum(0), ((1, 0), (1, 0), (0, 0)))
    overlap = 0
    best = float("inf")
    for W, H in [
        (w // 2, h // 2),
        (w * 2 // 3 + 1, (3 * h + 7) // 8),
        (w // 3 + 1, h * 3 // 4),
        (w // 4, h),
        (w, h // 4),
    ]:
        values = (sums[H:, W:] + sums[:-H, :-W] - sums[H:, :-W] - sums[:-H, W:]) / (
            H * W
        )
        score = (
            values[:, :, 4] * 3
            + np.sqrt(np.maximum(0, values[:, :, 3] - values[:, :, 2] ** 2))
            + 5.1 * values[:, :, 1]
        )
        score += values[:, :, 5] * 34.0
        score[values[:, :, 0] > 0] = np.inf
        j, i = np.unravel_index(score.argmin(), score.shape)
        if score[j, i] < best:
            best = score[j, i]
            rect = dict(
                x=float(i / w),
                y=float(j / h),
                width=W / w,
                height=H / h,
                ink="light" if values[j, i, 2] < 0.533 else "dark",
            )
            overlap = values[j, i, 5]
            coverage = values[j, i, 1]
    # Scan all widths only when the five standard crops obscure a marker.
    if overlap > 0:
        mask_sums = sums[:, :, 5] + sums[:, :, 0]
        options = []
        for W in range(w // 4, w + 1):
            H = (w * h + 4 * W - 1) // (4 * W)
            if H > h:
                continue
            area = (
                mask_sums[H:, W:]
                + mask_sums[:-H, :-W]
                - mask_sums[H:, :-W]
                - mask_sums[:-H, W:]
            )
            if area.min() != 0:
                continue
            y0, x0 = np.where(area == 0)
            values = (
                sums[y0 + H, x0 + W]
                + sums[y0, x0]
                - sums[y0 + H, x0]
                - sums[y0, x0 + W]
            ) / (H * W)
            scores = (
                3 * values[:, 4]
                + np.sqrt(np.maximum(0, values[:, 3] - values[:, 2] ** 2))
                + 5.1 * values[:, 1]
            )
            pick = np.argmin(scores)
            options.append(
                (
                    scores[pick],
                    values[pick, 1],
                    values[pick, 2],
                    x0[pick] / w,
                    y0[pick] / h,
                    W / w,
                    H / h,
                )
            )
        if options:
            best, coverage, lum, xx, yy, ww, hh = min(options)
            rect = dict(
                x=float(xx),
                y=float(yy),
                width=ww,
                height=hh,
                ink="light" if lum < 0.533 else "dark",
            )
            overlap = 0
    assert np.isfinite(best), a["id"]
    a["text_rect"] = rect
    groups = {}
    for band in ["near", "middle", "far"]:
        indices = [i + 1 for i, o in enumerate(a["objects"]) if o["plane"] == band]
        groups[band] = round(float(np.isin(mask, indices).mean()), 6)
    a["visibility"] = dict(
        width=w,
        height=h,
        occupied=groups,
        subject_area=round(len(x) / mask.size, 6),
        subject_box=[
            float(x.min() / w),
            float(y.min() / h),
            float((x.max() + 1) / w),
            float((y.max() + 1) / h),
        ],
        text_diagram=round(float(overlap), 6),
        text_people=round(float(coverage), 6),
        edge_cost=round(float(best), 5),
    )
    assert groups["near"] < 1 / 3 and min(groups.values()) > 0, a["id"]
    return a["visibility"]
