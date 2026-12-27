from pathlib import Path
import sys, numpy as np

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from orbit import midnight
from radiance import Sky

for k, lat, hour, c, d in [
    ("galilee", 32.8, 6.39, 0.255, 0.216),
    ("jordan", 31.9, 9.23, 0.361, 0.193),
    ("desert", 31.6, 12.72, 0.123, 0.285),
]:
    jd = midnight("0030-04-07") + (hour - 35.45 / 15) / 24
    with Sky(jd, lat, 35.45, "mixed", c, d, 5) as s:
        # Render only daylight radiances. No stellar data exported.
        assert s.info["sun"]["alt_deg"] > 0
        dome = s.draw(1536, 768, None, 32, False)
        l = s.integrate(dome)
        Y = np.array([0.2126, 0.7152, 0.0722])
        sun = l["sun"]
        b = np.array(sun["beam_rgb"])
        a = np.array(l["diffuse_rgb"])
        z = l["total_horizontal_lux"]
        rgb = sun["beam_normal_lux"] * b / (b @ Y) / z
        ambient = l["diffuse_horizontal_lux"] * a / (a @ Y) / z
        light = np.array([sun["toward"][i] for i in (0, 2, 1)])
        print(k, light, rgb, ambient, flush=True)
        np.savez_compressed(
            "sources/" + k + "-sky.npz",
            dome=(dome * np.pi / z).astype("f2"),
            direction=light,
            rgb=rgb,
            ambient=ambient,
            hour=hour,
            latitude=lat,
            lux=z,
        )
