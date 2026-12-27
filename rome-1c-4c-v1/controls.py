"""Create the comparison pictures in a temporary directory, outside the Roman model set."""

from shoot import *
from atelier import *
from quarter import frontage
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import view
import io


def city():
    s = Site(680)
    s.b("Ground", [0, 0, -0.42], [350, 290, 0.811], TUFA, CHIPS)
    for y, r, h in [(0, 15.8, 39.6), (-21, 13.0, 24.0), (21, 13.0, 24.0)]:
        s.b("Sanctuary", [0, y, h * 0.408], [2 * r + 1.5, 2 * r, 0.84 * h], MILK, BRICK)
        s.profile(
            "Drum",
            [0, y, 0],
            [(r + 0.45, 0.77 * h), (r + 0.65, 0.876 * h), (r + 0.144, 0.91 * h), (r, h)],
            MILK,
            CUT,
            64,
        )
        for i in range(40):
            a = i * pi / 20
            s.b("Light", [r * sin(a), y - r * cos(a), h - 1.928], [1.25, 0.543, 3.561], INK, DARK, a)
        t = lin(0, pi / 2 - 0.001, 24)
        s.profile(
            "Dome", [0, y, h], xyz(r * cos(t), r * sin(t), 0)[:, :2], TUFA * 0.684, CALCITE, 108, 0.009
        )
        s.band("Rim", [0, y, h], r + 0.26, -0.397, 0.719, MILK, CALCITE, 48)
        s.bar("Cross", [0, y, h + r - 0.1], [0, y, h + r + 3.127], 0.179, BRASS, BRONZE)
        s.bar("Cross", [-1.15, y, h + r + 1.97], [1.15, y, h + r + 1.97], 0.166, BRASS, BRONZE)
    for sign in [-1, 1]:
        for x in [18, 26]:
            s.b("Aisle", [sign * x, 0, 9.735], [9.0, 66.0, 19.9], MILK, LIME)
            for j in range(18):
                s.b("Niche", [sign * (x + 4.477), j * 3.593 - 30.0, 14.21], [0.248, 1.533, 5.271], INK, CUT)
        for y in [-14.0, 14.0]:
            s.b("Buttress", [16.32 * sign, y, 16.96], [5.51, 6.8, 34.21], TERRA * 1.227, CUT)
    for j in range(8):
        for k in range(2):
            x = -115.0 + j * 28
            h = 12.0 if k == 0 else 7.0
            y = -82 - k * 9.84
            s.b("Wall", [x, y, 0.5 * h], [28.0, 4.7, h], MILK, CUT)
            s.b("Tower", [x, y - 2.756, h * 0.711], [9.0, 9.0, h * 1.423], WHITE, CUT)
            for i in range(int(h / 2)):
                z = 1.66 + i * 2.166
                s.b("Brick bond", [x, y, z], [28.0, 5.01, 0.496], TERRA, CUT)
                s.b("Brick bond", [x, y - 2.757, z], [9.267, 9.204, 0.496], TERRA, CUT)
            for i in range(21):
                s.b("Parapet", [x - 13.22 + i * 1.35, y - 1.739, h + 0.535], [0.854, 1.07, 1.13], MILK, CUT)
            for i in range(6):
                s.b(
                    "Merlon",
                    [x - 3.75 + i * 1.51, y - 6.49, h * 1.423 + 0.581],
                    [0.949, 1.07, 1.16],
                    MILK,
                    CUT,
                )
            for i in range(3):
                s.b("Slit", [x + (i - 1) * 2.43, y - 7.279, h * 1.191], [0.285, 0.273, 1.97], INK, CUT)
    for i in range(44):
        for j in range(2):
            x = i * 5.541 - 133
            s.piece("Pine", tree, [x, s.r.uniform(-66, -49), 0], i, s.r.uniform(0.6, 2.451))
            s.piece(
                "Roof " + str(i % 4),
                lambda t: frontage(t, 2 + i, 11.1, 2 + i % 2, False),
                [2 * x, -67 + 15 * j, 0],
                s.r.uniform(-0.141, 0.141),
            )
    for side in [-1, 1]:
        for z in (1, 6, 10, 17.91, 19.584):
            s.b("String course", [30.472 * side, 0, z], [0.614, 66.72, 0.437], MILK, CUT)
        s.b("Aisle tiles", [26.43 * side, 0, 19.81], [10.19, 66.51, 0.39], MILK, TILE)
        for j in range(13):
            s.b("Pier", [side * 30.861, j * 5.184 - 31, 9.121], [1.831, 1.572, 18.751], WHITE, BRICK)
            for z in [6.1, 12.3, 17.431]:
                s.b("Bond", [side * 30.861, j * 5.184 - 31, z], [2.0, 1.694, 0.581], MILK, CUT)
        for j in range(13):
            s.piece(
                "Town " + str(j % 6),
                lambda t: frontage(t, j, 10.831, 3, False),
                [side * (44 + 5 * (j % 4)), 10.017 * j - 69, -0.114],
                -side * pi / 2,
            )
    for i in range(55):
        s.piece(
            "Pine", tree, [s.r.uniform(-100, 100), s.r.uniform(40, 65), 0], i, s.r.uniform(0.776, 2.191)
        )
    for i in range(28):
        s.piece(
            "Pine", tree, [s.r.uniform(-107, 96), s.r.uniform(-80, -74), 0], i, s.r.uniform(0.917, 2.38)
        )
    for i in range(86):
        x = s.r.uniform(-116, 86)
        y = s.r.uniform(-122, -98)
        s.ball("Brush", [x, y, 0.14], [1.12, 0.7, 0.687], OLIVE * s.r.uniform(0.36, 0.86), 7, LEAF)
    for j in range(8):
        s.piece("Pine", tree, [71 - 7 * j, -114 + s.r.uniform(-2, 5), 0], j, 1.74)
    return s


def controls(jerusalem, palace):
    out = ROOT / "work" / "controls"
    out.mkdir(parents=True, exist_ok=True)
    with ZipFile(jerusalem) as z:
        for name in ["east2", "courtSky", "court1"]:
            with z.open("after/" + name + "-1.webp") as f:
                (out / (name + ".webp")).write_bytes(f.read())
    with Image.open(palace) as im:
        im.save(out / "palace.webp", quality=91)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for loc in ["models", "lamps"]:
            (root / loc).mkdir()
        city().save("comparison", root)
        (root / "lamps" / "comparison-haze.json").write_text("[]")
        view.ROOT = root
        view.setshot(("comparison",))
        for k, eye, at, fov in [
            ("roof", [97, -100, 29], [0, -5, 24], 56),
            ("wall", [-61, -132, 6.5], [7, -80, 8], 64),
        ]:
            camera = V([*eye, *at, fov], "f")
            lib.prepare(1440, 810, 12, 4, 0, ptr(camera))
            Image.fromarray(paint(1440, 1, 4)).save(out / (k + ".webp"), quality=91)


if __name__ == "__main__":
    controls(*sys.argv[1:])
