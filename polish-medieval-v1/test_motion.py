"""Compare baked tracks with floor contact and projected glazing in world coordinates."""

import parts
from freeze import keys
import numpy as np
import json
from motion import BEAT, STEP, sunlight


def measure():
    from render import ptr

    out = {}
    s = parts.load("cloister", 0)
    doc, tracks, _ = keys(parts.ROOT / "models/cloister.glb")
    names = {node["name"]: i for i, node in enumerate(doc["nodes"])}

    def sequence(name):
        channel, x = tracks[names[name]]
        assert channel == "translation"
        return x[:, [0, 2, 1]] * [1, -1, 1]

    rt = sequence("Hips_Walker")
    length = (rt[-1] - rt[0])[1]
    out["travel_m"] = round(float(length), 5)
    assert abs(length - 5 * 0.5896) < 1e-6
    keep = np.array([label in {"Floor", "Screed"} for label in s.groups])
    floor = np.ascontiguousarray(s.f[keep])
    s.lib.reset()
    s.lib.setup(
        len(s.v), ptr(s.v), len(floor), ptr(floor), ptr(s.materials), 0, ptr(s.lights)
    )
    feet = []
    for j, side in enumerate(["Right", "Left"]):
        n = "WalkerBoot" + side[0]
        sole = s.points(n)
        sole = sole[sole[:, 2] < 0.00001]
        delta = sequence(n)
        anchor = sequence("Walker_" + side + "Ankle")
        assert np.max(np.abs(anchor - anchor[0] - delta)) < 1e-6
        t = np.arange(121) / 24
        samples = []
        slip = []
        for k in range(-1, 5):
            frames = np.where(
                (t >= (2 * k + 1 + j) * BEAT - 1e-7)
                & (t <= (2 * k + 2 + j) * BEAT + 1e-7)
            )[0]
            if not len(frames):
                continue
            slip.append(np.linalg.norm(np.ptp(delta[frames], 0)))
            for i in frames:
                # Use the actual support surface, including the recessed stone joints.
                gaps = np.array([z - s.ground(x, y) for x, y, z in sole + delta[i]])
                assert min(abs(gaps)) < 0.01 and min(gaps) > -0.01, (i, gaps)
                samples.append(min(abs(gaps)))
        assert max(slip) < 0.003 and min(delta[:, 2]) >= 0
        feet.append(
            dict(
                side=side,
                stance_frames=len(samples),
                max_slip_mm=round(max(slip) * 1000, 5),
                nearest_mm=round(float(max(samples)) * 1000, 4),
                swing_mm=round(float(max(delta[:, 2])) * 1000, 3),
            )
        )
    out["feet"] = feet
    wick = sequence("WalkerFlame")
    hand = sequence("Walker_RightHand")
    lamp = sequence("Point_000")
    out["lamp_hand_drift_mm"] = float(np.max(np.ptp(lamp - hand, axis=0)) * 1000)
    assert out["lamp_hand_drift_mm"] < 0.01
    assert np.max(np.ptp(wick - lamp, axis=0)) < 1e-6
    s = parts.load("nave", 0)
    doc, tracks, _ = keys(parts.ROOT / "models/nave.glb")
    idx = next(i for i, n in enumerate(doc["nodes"]) if n["name"] == "Sun")
    path, quats = tracks[idx]
    assert path == "rotation"
    # glTF light looks along -Z in its local space. Rotate its incoming direction back to Z-up.
    u = quats[:, :3].astype(float)
    a = np.array([0.0, 0.0, 1.0])
    src = a + 2 * np.cross(u, np.cross(u, a) + quats[:, 3, None] * a)
    src = src[:, [0, 2, 1]] * [1, -1, 1]
    err = np.linalg.norm(src - np.array([sunlight(i / 24) for i in range(121)]), axis=1)
    assert err.max() < 1e-6
    out["sun_vector_residual"] = float(err.max())
    goal = np.array([7.145, 8.1285 + 0.23, 3.376])
    impact = goal - src * (goal[2] / src[:, 2, None])
    count = 0
    for a, b in zip(impact, src):
        distance, name = s.ray(a + [0, 0, 0.004], b)
        count += int(name == "Glass")
    assert count == 121, count
    out["lit_frames"] = count
    out["impact_x_y_m"] = [a[:2].round(5).tolist() for a in (impact[0], impact[-1])]
    out["path_m"] = float(np.linalg.norm(impact[-1] - impact[0]))
    out["max_step_mm"] = float(
        max(np.linalg.norm(np.diff(impact, axis=0), axis=1)) * 1000
    )
    assert out["max_step_mm"] < 12
    print(out, flush=True)
    (parts.ROOT / "motion.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    measure()
