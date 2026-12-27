from revision import parts2, third
from measure import motion, paths, DYNAMIC
import time, sys
from scenes import *
from views import SHOTS, HOURS
from render import Stage


def compose(k, l=1):
    start = time.perf_counter()
    rng.bit_generator.state = np.random.default_rng(169 + sum(map(ord, k))).bit_generator.state
    for a in (parts, lights, stands, seats, anchors):
        a.clear()
    origin, yaw0, eye, look, lens, hour = LAYOUT[k]
    BUILD[k](l)
    eye, look, lens = parts2(k, l, eye, look, lens)
    if l >= 3:
        eye, look, lens = third(k, eye, look, lens)
    if k == "ward":
        seats.clear()
    if k == "sedan":
        parts.pop("Rain", None)
    joints = actor(k, origin, np.radians(yaw0), l)
    for name in list(parts):
        if not parts[name]:
            del parts[name]
    file = ROOT / f"models/{k}.glb"
    save(file, motion(k, joints))
    data = dict(
        name=k,
        metres=1,
        up="Z",
        eye=eye,
        look=look,
        lens=lens,
        hour=hour,
        person=[origin, yaw0],
        lamps=lights,
        stand=stands,
        seat=seats,
    )
    file.with_suffix(".json").write_text(json.dumps(data, indent=1) + "\n")
    print(k, "build", round(time.perf_counter() - start, 2))


def still(k, w, samples=3, ao=5, folder="work"):
    data = json.loads((ROOT / f"models/{k}.json").read_text())
    SHOTS[k] = [k, *[data[q] for q in ("eye", "look", "lens", "hour")]]
    t = time.perf_counter()
    stage = Stage(k)
    print(k, "open", round(time.perf_counter() - t, 2), flush=True)
    im = stage.render(k, w, samples, ao)
    (ROOT / folder).mkdir(exist_ok=True, parents=True)
    im.save(ROOT / folder / f"{k}.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    for k in sys.argv[1:] or BUILD:
        compose(k)
        still(k, 736, 2, 3)
