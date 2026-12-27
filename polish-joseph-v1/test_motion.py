"""Check exported node tracks, base pose, planted soles and every lighting key."""

import json, sys
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "src"))
from freeze import keys
from readback import decode
from views import lights


def check(k):
    model = root / "models" / (k + ".glb")
    cfg = json.loads((root / "layouts" / (k + ".json")).read_text())
    doc, moves, binary = keys(model)
    nodes, _, _ = decode(model, 0)
    (group,) = [g for g in cfg["groups"] if "incline" in g]
    dynamic = {doc["nodes"][idx]["name"] for idx in moves}
    assert dynamic == set(group["incline"]["nodes"])
    assert all(n.startswith("Actor_") for n in dynamic)
    stationary = [
        n
        for n in nodes
        if n.endswith(
            ("_Body_hand", "_Body_foot", "_Robe_Soles", "_Body_arm", "_Body_leg")
        )
    ]
    assert len(stationary) == 5 and not set(stationary) & dynamic
    assert all(not node.get("children") for node in doc["nodes"])
    samples = []
    for idx, (field, q) in moves.items():
        assert field == "rotation" and q.shape == (121, 4)
        assert np.allclose(np.linalg.norm(q, axis=1), 1, atol=1.0e-6)
        samples.append(q.astype(float))
    assert np.max(np.ptp(samples, axis=0)) == 0
    q = samples[0]
    assert np.min((q[:-1] * q[1:]).sum(1)) > 0.999
    theta = np.degrees(
        np.unwrap(
            2
            * np.arctan2(
                q[:, :3]
                @ q[np.argmax(np.linalg.norm(q[:, :3], axis=1)), :3]
                / np.max(np.linalg.norm(q[:, :3], axis=1)),
                q[:, 3],
            )
        )
    )
    delta = np.diff(theta)
    assert np.ptp(theta) > 2 and abs(theta).max() < 18
    assert np.max(np.abs(delta)) < 1 and np.max(abs(np.diff(delta))) < 0.5
    assert len(cfg["light_24fps"]) == 121
    for i, h in enumerate(cfg["light_24fps"]):
        l = lights(k, cfg["version"], i / 24)
        assert (
            h["t"] == i / 24
            and np.allclose(h["key"], l[1])
            and np.allclose(h["fill"], l[2])
        )
    assert np.all(np.diff([s["key"] for s in cfg["light_24fps"]], axis=0) <= 0)
    return dict(
        keys=len(q),
        moving_nodes=len(dynamic),
        sole_slide_mm=0,
        arm_hand_changes=0,
        head_range_deg=float(np.ptp(theta)),
        max_step_deg=float(abs(delta).max()),
        max_second_diff_deg=float(abs(np.diff(delta)).max()),
    )


if __name__ == "__main__":
    results = {k: check(k) for k in ("well", "cell")}
    print(results)
    (root / "motion.json").write_text(json.dumps(results, indent=2) + "\n")
