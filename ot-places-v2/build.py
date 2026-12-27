"""Export local GLB or render a single view. Run this file from its directory."""

import argparse
from pathlib import Path
from io import BytesIO
from tents import tent
from temple import temple
from rivers import foreign
from export import GLB

SCENES = {"tent": tent, "temple": temple, **foreign}


def build(name, cubit=0.4572, seed=8, revision=2):
    if not 0.40 <= cubit <= 0.56:
        raise ValueError("cubit must be in [0.40,0.56] m")
    result = SCENES[name](
        seed=seed, **({"cubit": cubit} if name in ("tent", "temple") else {})
    )

    result.revision = revision
    from shots import add_views

    add_views(result)
    if revision == 1:
        return result
    if revision != 2:
        raise ValueError("revision")
    from revise import upgrade

    return upgrade(result)


def save(image, path):
    for q in (95, 94, 93, 91, 89, 86, 81, 77):
        out = BytesIO()
        image.save(out, "JPEG", quality=q, optimize=True, subsampling=0)
        if out.tell() < 1000000:
            path.write_bytes(out.getvalue())
            return
    raise ValueError("image larger than 1 MB")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name", choices=SCENES)
    p.add_argument("--cubit", type=float, default=0.4572)
    p.add_argument("--seed", type=int, default=8)
    p.add_argument("--shot")
    p.add_argument("--time", choices=["day", "evening", "night"], default="day")
    p.add_argument("--width", type=int, choices=[768, 1280, 1920, 2560], default=1920)
    args = p.parse_args()
    model = build(args.name, args.cubit, args.seed)
    print("Cameras", *model.shots)
    base = Path(__file__).resolve().parent / "output"
    base.mkdir(exist_ok=True)
    if not args.shot:
        GLB(model).write(base / (args.name + ".glb"))
        return
    if args.shot not in model.shots:
        p.error("unknown camera")
    from view import pack, draw

    im, t = draw(
        pack(model),
        model.shots[args.shot],
        ["day", "evening", "night"].index(args.time),
        args.width,
        2,
        4,
        model.lights,
    )
    save(im, base / (args.name + "_" + args.shot + "_" + args.time + ".jpg"))
    print(f"{t:.2f} seconds")


if __name__ == "__main__":
    main()
