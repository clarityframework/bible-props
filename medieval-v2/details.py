"""Extra photographs. Each pair uses exactly the same metric camera and season."""

from pathlib import Path
import sys

# kind, name, year override, eye, centre, horizontal FOV, daylight profile
SHOTS = [
    ("scriptorium", "east", None, [-14.21, 6.4, 7.24], [0.1, 3.51, 2.01], 65, 0.0),
    ("market", "basket", None, [2.899, 2.689, 1.689], [4.005, 4.052, 0.863], 71, -0.318),
    ("scriptorium", "round", 1100, [-2.263, 1.582, 1.779], [-2.269, 1.824, 0.959], 48, 0.567),
    ("scriptorium", "broken", 1250, [-2.263, 1.582, 1.779], [-2.269, 1.824, 0.959], 48, 0.567),
    ("cloister", "abbey", None, [-27.563, -46.964, 39.21], [-1.24, 5.391, 1.337], 55, 0.0),
    ("cloister", "garth", None, [5.281, -5.392, 1.535], [-1.525, 2.039, 3.048], 93, 0.0),
    ("cloister", "chapel", None, [1.233, 10.336, 1.48], [0, 21.045, 2.851], 83, 0.116),
    ("ward", "altar", None, [0.36, 5.243, 1.404], [0, 11.432, 1.458], 78, -0.874),
    ("parish", "rubble", None, [-4.968, -2.437, 1.126], [-3.38, 0.766, 1.511], 55, 0.0),
    ("bridge", "cut", None, [0.64, 23.836, 0.564], [1.841, 26.463, 0.708], 57, 0.0),
    ("gothic", "joint", None, [-2.541, 3.014, 1.19], [-3.941, 5.266, 1.337], 61, 0.18),
    ("lane", "staves", None, [0.132, 0.023, 0.494], [1.661, 1.604, 0.348], 56, 0.0),
    ("school", "roof", None, [-10.759, -15.145, 8.5], [0, 3.711, 2.814], 56, 0.0),
]


def extras(base, out, w=1920, chosen=()):
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    sys.path.insert(0, str(Path(base).resolve()))
    from build import make, check
    from view import pack, draw

    prev = None
    for kind, key, year, eye, aim, fov, lamp in SHOTS:
        if chosen and key not in chosen:
            continue
        if prev != (kind, year):
            s = make(kind, when=year)
            p = pack(s)
            check(s, p)
            prev = kind, year
        im, t = draw(p, (eye, aim, fov, lamp), 0, w, 2 if w >= 960 else 1, 4, s.lights)
        im.save(out / (key + ".jpg"), quality=94, subsampling=0)
        print(key, round(t, 2), flush=True)


if __name__ == "__main__":
    extras(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:])
