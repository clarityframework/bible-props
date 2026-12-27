"""Generate the scene and record its placement table from one set of measurements."""

import argparse
from pathlib import Path
from buildings import *
import views
import time

SITES = dict(zip(views.NAMES, [cloister, scriptorium, nave, gate, ward, tower]))


def build(k, v=3, root=ROOT):
    init(27 + views.NAMES.index(k))
    start = time.perf_counter()
    SITES[k](v)
    folder = root / "models"
    folder.mkdir(exist_ok=True, parents=True)
    meta = root / "layouts"
    meta.mkdir(exist_ok=True)
    save(folder / (k + ".glb"), LAMPS)
    size = (folder / (k + ".glb")).stat().st_size
    assert size <= 30_000_000, (k, size)
    _, eye, look, lens, _ = views.setup(v)[k]
    keys = "sun key sky_fill horizon oil ember glow exposure haze cloud glare seconds edition".split()
    data = dict(
        name=k,
        metres_per_unit=1,
        up="Z",
        version=v,
        placement=PLACED,
        people=PEOPLE,
        camera=dict(eye=eye, look=look, lens=lens, sensor_width=36),
        lamps=LAMPS,
        lighting=[
            dict(zip(keys, views.lights(k, v, j / 24)))
            for j in (range(121) if k in ("cloister", "nave") else [84])
        ],
    )
    if k == "cloister":
        from motion import delta

        for key in data["lighting"]:
            shift = delta("Point_000", key["seconds"])
            key["candle_xyz_m"] = (shift + LAMPS[0]["xyz"]).tolist()
        data["travel_xyz_m"] = [
            delta("Hips_Walker", j / 24).tolist() for j in range(121)
        ]
    if k == "ward":
        bed = next(x for x in PLACED if x["part"] == "Occupied")
        patient = [n for n in bed["nodes"] if n.startswith("Patient")]
        bed["nodes"] = [n for n in bed["nodes"] if n not in patient]
        PLACED.append(
            dict(
                part="Patient",
                xyz_m=[0, 0.703, 0.766],
                yaw_deg=0,
                scale=[1, 1, 1],
                nodes=patient,
            )
        )
        data["resting_people"] = ["Patient"]
    (meta / (k + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    print(k, "build seconds", round(time.perf_counter() - start, 3))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--version", default=3, type=int, choices=(1, 2, 3))
    p.add_argument("--root", default=ROOT, type=Path)
    p.add_argument("names", nargs="*")
    a = p.parse_args()
    for k in a.names or SITES:
        build(k, a.version, a.root)
