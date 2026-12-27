"""Site builder for medieval Europe, with three church periods."""

from pathlib import Path
import argparse, json, time, csv
from mason import *
from export import GLB
from churches import nave, parish
from view import pack, draw

YEARS = dict(
    parish=1070,
    romanesque=1100,
    gothic=1250,
    construction=1240,
    cloister=1160,
    scriptorium=1160,
    refectory=1160,
    dormitory=1160,
    farm=1240,
    merchant=1290,
    ward=1280,
    school=1240,
    lane=1280,
    market=1280,
    bridge=1275,
)
PREVIEW = dict(
    parish=["outside", "inside"],
    romanesque=["inside", "outside"],
    gothic=["inside", "outside", "floor"],
    construction=["outside", "crane", "lodge", "scaffold"],
    cloister=["walk", "well", "herbs", "gate"],
    lane=["street", "alley"],
    market=["square", "stalls"],
    bridge=["river", "passage", "gate"],
)
DETAILS = dict(
    gothic=["glass", "written"],
    romanesque=["capitals"],
    scriptorium=["folio"],
    construction=["gear"],
    market=["produce"],
)


def make(kind, where="europe", when=None, rich=0.52, age=0.65, seed=33, lod=0, refit=False):
    if where != "europe":
        raise ValueError("This period uses where=europe")
    when = when or YEARS.get(kind, 1250)
    if not 1000 <= when <= 1350 or not 0 <= rich <= 1 or not 0 <= age <= 1 or lod not in (0, 1, 2):
        raise ValueError("Check when, rich, age and lod")
    if kind == "church":
        kind = "parish" if when < 1080 else "romanesque" if when < 1170 else "gothic"
    if kind not in YEARS:
        raise KeyError(kind)
    s = Scene(kind, when, seed, age, rich, lod)
    if kind in ("gothic", "romanesque"):
        if (kind == "gothic") != (when >= 1170):
            raise ValueError("Use church for automatic selection")
        nave(s)
    elif kind == "parish":
        parish(s)
    elif kind in ("cloister", "scriptorium", "refectory", "dormitory"):
        from abbey import monastery

        monastery(s)
    elif kind == "construction":
        from precinct import precinct

        precinct(s)
    elif kind in ("lane", "market", "bridge"):
        from borough import borough

        borough(s)
    else:
        from rooms import room

        room(s)
    for part in s.parts:
        if age != 0.65 and part.mat in MASON | WOOD:
            part.tint *= 1 - (age - 0.65) * (0.155 + 0.131 * np.exp(-abs(float(part.p[:, 2].mean()))))
        if rich != 0.52 and part.mat in ("brass", "gold", "rouge", "ivory", "blue"):
            part.tint *= 1 + 0.312 * (rich - 0.52)
    from joints import finish

    s.adjustments = finish(s, write=refit)
    return s


def check(s, geo):
    v, f, m = geo
    assert np.isfinite(v).all() and f.min() >= 0 and f.max() < len(v)
    pts = v[f, :3]
    lo, hi = pts.min(1), pts.max(1)
    for name, role, along, c, axis, z, width, clear in s.portals:
        if role != "door":
            continue
        assert width > 0.522 and clear >= 1.7
        a = pos(along, c - 0.261, axis - 0.203, z + 0.005)
        b = pos(along, c + 0.261, axis + 0.203, z + 1.7)
        bad = ((hi > a) & (lo < b)).all(axis=1)
        if bad.any():
            i = np.flatnonzero(bad)[0]
            raise ValueError((name, role, a, b, int(bad.sum()), pts[i]))
    for n, rise, going, width, *rest in s.stairs:
        assert n > 0 and 0 < rise <= 0.197 and going >= 0.232 and width >= 0.622
        c, axis, along, *normal = rest
        direction = normal[0] if normal else 1
        for j in range(n):
            z = -j * rise
            bottom = pos(
                along,
                c - 0.261,
                axis - direction * going * (j + (0.75 if direction > 0 else 0.25)),
                z + 0.005,
            )
            top = pos(
                along,
                c + 0.261,
                axis - direction * going * (j + (0.25 if direction > 0 else 0.75)),
                z + 1.7,
            )
            assert not ((hi > bottom) & (lo < top)).all(axis=1).any(), (s.root, j)
    for tag, b, c, d in s.rests:
        assert c > b and abs(c - d) < 0.001
    # Seat at spring level must touch a pier, block or cap below it.
    if s.springs:
        boxes = V([(p.p.min(0), p.p.max(0)) for p in s.parts])
        for name, at in s.springs:
            bottom, top = boxes[:, 0], boxes[:, 1]
            below = (bottom[:, 2] < at[2] - 0.015) & (top[:, 2] >= at[2] - 0.013)
            hit = ((bottom[:, :2] < at[:2] + 0.008) & (top[:, :2] > at[:2] - 0.008)).all(axis=1)
            if not (hit & below).any():
                raise ValueError(("Spring", name, at))
    return len(f)


def path_in_project(folder):
    path = Path(folder).resolve()
    if not path.is_relative_to(Path(__file__).resolve().parent):
        raise ValueError("Choose an output directory inside this folder")
    path.mkdir(parents=True, exist_ok=True)
    return path


def build(s, folder, shots=True, quality=2):
    folder = path_in_project(folder)
    name = s.root
    t = time.perf_counter()
    geo = pack(s)
    count = check(s, geo)
    entry = dict(
        kind=name,
        when=s.when,
        seed=s.seed,
        triangles=count,
        components=len(s.parts),
        openings=s.portals,
        stairs=s.stairs,
        bearings=s.rests,
        lights=s.lights,
        cameras=s.shots,
    )
    if hasattr(s, "registration"):
        entry["registration"] = s.registration
    glb = folder / (name + ".glb")
    GLB(s).write(glb)
    entry.update(bytes=glb.stat().st_size, export_s=round(time.perf_counter() - t, 3))
    print(name, count, entry["bytes"], flush=True)
    if shots:
        entry["images"] = {}
        targets = [("gallery", view, 0) for view in PREVIEW.get(name, ["inside", "outside"])]
        targets.extend(("detail", view, 0) for view in DETAILS.get(name, []))
        if name == "gothic":
            targets.extend([("light", "inside", h) for h in [1, 2]])
        for category, view, hour in targets:
            key = (
                category
                + "/"
                + name
                + "_"
                + view
                + ("_" + ["day", "winter", "night"][hour] if category == "light" else "")
                + ".jpg"
            )
            path = folder / key
            path.parent.mkdir(parents=True, exist_ok=True)
            img, secs = draw(geo, s.shots[view], hour, 1920, quality, 4, s.lights)
            img.save(path, quality=92, optimize=True)
            entry["images"][key] = round(secs, 3)
            print(key, round(secs, 2), flush=True)
    (folder / (name + ".json")).write_text(json.dumps(entry, indent=1) + "\n")
    return entry


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kinds", nargs="+")
    p.add_argument("--folder", default="out")
    p.add_argument("--where", default="europe")
    p.add_argument("--when", type=int)
    p.add_argument("--seed", type=int, default=33)
    p.add_argument("--age", type=float, default=0.65)
    p.add_argument("--rich", type=float, default=0.52)
    p.add_argument("--lod", default="near", choices=["near", "normal", "far"])
    p.add_argument("--geometry", action="store_true")
    a = p.parse_args()
    for k in YEARS if a.kinds == ["all"] else a.kinds:
        s = make(k, a.where, a.when, a.rich, a.age, a.seed, ["near", "normal", "far"].index(a.lod))
        build(s, a.folder, not a.geometry)


if __name__ == "__main__":
    main()
