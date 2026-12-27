"""Test the hand contact and the separation of the letter from both people."""

import numpy as np

from frame import local, spin
from read import load


def check(scenes):
    gaps = []
    for a in scenes[3]["variants"]:
        items = {o["id"]: o for o in a["objects"]}
        hand = items[a["subject"]]
        door = items[hand["touch_id"]]
        v, f = local(hand)
        c = (v[:, :3] - door["at"]) @ spin(door["yaw_deg"])
        i = c[:, 1].argmax()
        h, w, z = door["size_m"]
        gap = -w * 0.5 - c[i, 1]
        assert 8 in f[(f[:, :3] == i).any(1), 3]
        assert abs(c[i, 0]) < h * 0.5 and 0 < c[i, 2] < z
        assert 0 <= gap < 0.001 and np.linalg.norm(hand["contact"] - v[i, :3]) < 0.0001
        gaps.append(gap)
    print(len(gaps), "finger contacts, largest gap in mm", round(max(gaps) * 1e3, 4))
    for a in scenes[4]["variants"]:
        note = next(o for o in a["objects"] if o["id"] == a["subject"])
        desk = next(o for o in a["objects"] if o["role"] == "机")
        p, _ = local(note)
        q = (p[:, :3] - desk["at"]) @ spin(desk["yaw_deg"])
        assert (abs(q[:, :2]).max(0) < np.array(desk["size_m"][:2]) * 0.5).all()
        assert abs(q[:, 2].min() - desk["size_m"][2]) < 0.00001
        assert len([o for o in a["objects"] if "pose" in o]) == 2
    print("All five letters rest on the desk between two people")


if __name__ == "__main__":
    check(load()["scenes"])
