"""Measure the rendered frames, allocate title space and write the public records."""

from paint import *
from collections import Counter
from pathlib import Path


def encode(x):
    return json.dumps(x, ensure_ascii=False, allow_nan=False, indent=2) + "\n"


def margin(img, l):
    # Four strips or one quarter at a corner. Prefer low texture AND low contrast.
    h, w = img.shape[:2]
    y = img[:, :, :3] @ np.array([0.2126, 0.7152, 0.0722])
    grad = np.hypot(*np.gradient(y))
    hero = np.isin(img[:, :, 4], [int(q[1:]) for q in l["hero"]])
    u, v = l["camera"]["focus_uv"]
    opts = [[0, 0, 0.25, 1], [0.75, 0, 0.25, 1], [0, 0, 1, 0.25], [0, 0.75, 1, 0.25]]
    opts += [[a, b, 0.5, 0.5] for a in [0, 0.5] for b in [0, 0.5]]
    choices = []
    for x, t, dx, dy in opts:
        if x - 0.037 < u < x + dx + 0.037 and t - 0.04 < v < t + dy + 0.04:
            continue
        s = np.s_[int(h * t) : int(h * (t + dy)), int(w * x) : int(w * (x + dx))]
        contrast = np.std(y[s])
        texture = np.quantile(grad[s], 0.97)
        hot = np.mean(y[s] > 0.81)
        score = contrast + 1.87 * texture + 0.23 * hot + 2.1 * np.mean(hero[s])
        choices.append(
            (
                score,
                [x, t, dx, dy],
                float(contrast * 255),
                float(texture * 255),
                float(hot),
            )
        )
    _, box, std, texture, hot = min(choices)
    return box, round(std, 3), round(texture, 3), round(hot, 6)


def measure(l, img):
    box, spread, edge, hot = margin(img, l)
    l["title_safe"] = box
    layers = stats(l, img)
    assert 0 < layers[0] <= 1 / 3 and min(layers) > 0, (l["id"], layers)
    return dict(
        id=l["id"],
        layers=layers,
        title_sigma=spread,
        title_edge97=edge,
        title_bright=hot,
    )


def card(l):
    id = l["id"]
    c = l["camera"]
    a = l["light"]
    q = np.vstack([v[:, :3] for m, v, f in parts(l)])
    return dict(
        name="writing-" + id,
        kind="place",
        ja=l["ja"],
        words=[l["ja"], l["scene"], "書く", "writing", l["hour"]],
        module="reader.py",
        call=f'load("{id}")',
        world=l["world"],
        hours=[l["hour"]],
        size_m=vec(np.ptp(q, axis=0)),
        ground=f'level(load("{id}"), x, y) -> z',
        stand=[[*l["check_stand"][:2], 0]],
        views=[
            dict(
                eye=c["eye"],
                look=c["look"],
                lens=c["lens_mm"],
                hour=l["hour"],
                says=l["ja"],
            )
        ],
        light=dict(sun=a["key_to_source"], lamps=[x["at_m"] for x in a["locals"]]),
        never=["実測復元、光量の実測値、時代の確証には使わない"],
        **{
            "from": "Procedural placements under MIT. Models retain their original terms. See LICENSE and 資料.md."
        },
    )


def main(samples=4):
    out = ROOT / "work" / "tiles"
    layouts = []
    metrics = []
    for i in range(len(names)):
        for j in range(5):
            l = build(i, j)
            frame = draw(l, 640, samples)
            savepic(frame, out / (l["id"] + ".jpg"))
            met = measure(l, frame)
            print(met, flush=True)
            layouts.append(l)
            metrics.append(met)
            if l["chosen"]:
                data = card(l)
                (ROOT / (data["name"] + ".part.json")).write_text(encode(data))
    doc = dict(
        version=1,
        unit="metre",
        up="+Z",
        floor=0,
        origin="bottom centre or root",
        front="-Y",
        orientation="degrees about +Z, right handed",
        screen="normalised from top left, title_safe = x,y,w,h",
        lighting="linear RGB. key points from surface toward source. local power divided by distance squared plus 0.086",
        layouts=layouts,
    )
    (ROOT / "layouts.json").write_text(encode(doc))
    (ROOT / "measurements.json").write_text(encode(metrics))


if __name__ == "__main__":
    main()
