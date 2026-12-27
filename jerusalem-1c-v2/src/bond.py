"""Seat individual faces at their measured joints, before glTF conversion."""

from pathlib import Path
import json
import numpy as np

FILE = Path(__file__).resolve().parents[1] / "joints.json"


def lookup():
    result = {}
    if FILE.exists():
        for part, name, k, index, side, mm in json.loads(FILE.read_text()):
            result.setdefault((part, name, k), []).append((index, side, mm * 0.001))
    return result


def fit(v, rows):
    if not rows:
        return
    # Each normal-split box has four corners on each of its six faces.
    # Move all three copies of each corner together, leaving the other
    # faces orthogonal. UVs stay anchored to the matching cut stone.
    indices, side, d = map(np.array, zip(*rows))
    start = indices[:, None] + np.arange(24)[None, :]
    points = v[start, :3].astype(float)
    normal = v[indices + side * 4, 3:6].astype(float)
    distance = ((points - points.mean(1, keepdims=True)) * normal[:, None]).sum(2)
    shift = normal * d[:, None]
    j, q = np.where(distance > 0)
    np.add.at(v[:, :3], start[j, q], shift[j])
