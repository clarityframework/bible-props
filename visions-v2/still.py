from shoot import *


def draw(out, w, aa, names):
    folder = ROOT / "work" / out
    folder.mkdir(exist_ok=True, parents=True)
    for key, groups in plans.items():
        obj = None
        for item, views in groups.items():
            for i, view in enumerate(views):
                tag = item + str(i + 1)
                if names and not (tag in names or key in names):
                    continue
                if obj is None:
                    obj = World(key)
                t, e, l, f, g = (
                    (view, *camera(key, view)) if isinstance(view, float) else view
                )
                t0 = time.perf_counter()
                im = obj.render(t, e, l, f, g, w=w, aa=aa)
                Image.fromarray(im).save(folder / (tag + ".jpg"), quality=91)
                print(tag, round(time.perf_counter() - t0, 3), flush=True)


if __name__ == "__main__":
    draw(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:])
