"""Use the same geometry for all seasons and both positions of the door."""

from court import *
from view import draw, pack
from pathlib import Path
import json, argparse

SHOTS = {
    "sill": ([3.826, -2.358, 0.41], [-0.538, -0.145, 0.338], 64),
    "room": ([0.631, 5.877, 1.697], [-0.594, 0.312, 1.065], 85),
    "closed": ([0.923, -7.692, 1.611], [0, 0.085, 2.418], 72),
    "open": ([0.923, -7.692, 1.611], [0, 0.085, 2.418], 72),
    "courtyard": ([-0.915, -18.744, 18.567], [0, -7.832, 0.534], 85),
    "chair": ([-7.321, -5.929, 1.613], [-4.332, -1.611, 1.164], 72),
}
NEAR = {
    "ring": ([-0.049, -1.483, 1.552], [-0.412, 0.421, 1.461], 37),
    "chip": ([3.46, -1.324, 1.358], [2.814, 0.033, 1.371], 53),
    "bowl": ([-0.722, 4.275, 1.643], [-1.391, 3.211, 1.14], 54),
    "grooves": ([-6.843, -8.019, 0.412], [-7.603, -6.749, 0.002], 64),
    "back": ([-6.173, -2.714, 1.237], [-5.146, -1.558, 1.093], 61),
}
HOURS = ["0645", "1200", "1700"]


def directory(label):
    path = Path(label).resolve()
    if not path.is_relative_to(Path(__file__).resolve().parent):
        raise ValueError("Output must stay in project")
    path.mkdir(parents=True, exist_ok=True)
    return path


def render(s, path, width, aa, ns, hours, views):
    stats = {}
    for opening in (0, 1):
        geo = pack(s, opening=opening)
        for k, shot in {**SHOTS, **NEAR}.items():
            if (k in ["ring", "closed"]) == bool(opening) or (views and k not in views):
                continue
            for h in hours if k in SHOTS else [dict(ring=2, chip=1, bowl=1, grooves=0, back=1)[k]]:
                name = (HOURS[h] if k in SHOTS else "near") + "_" + k + ".jpg"
                image, t = draw(geo, shot, h, width, aa, ns)
                image.save(path / name, quality=94, optimize=True)
                print(name, round(t, 2), flush=True)
                stats[name] = round(t, 3)
    (path / "seconds.json").write_text(json.dumps(stats, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--folder", default="out")
    p.add_argument("--draft", action="store_true")
    p.add_argument("--hour", type=int, choices=(0, 1, 2))
    p.add_argument("--seed", type=int, default=111)
    p.add_argument("views", nargs="*")
    a = p.parse_args()
    render(
        make(a.seed),
        directory(a.folder),
        *([768, 1, 3] if a.draft else [1920, 2, 5]),
        range(3) if a.hour is None else [a.hour],
        a.views,
    )
