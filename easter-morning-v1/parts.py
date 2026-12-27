"""Open one packaged glTF. Metres, +Z up before glTF conversion."""

from pathlib import Path


def part(key="garden"):
    if key not in ("garden", "opening", "unfolded", "road", "meal", "shore"):
        raise KeyError(key)
    return Path(__file__).resolve().parent / "models" / (key + ".glb")


def ground(x, y):
    """Nominal height in the marked flat lanes and room stand areas only."""
    return 0.0


def opening_ground(x, y):
    return -0.18 if x < -0.53 else -0.026
