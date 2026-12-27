"""Place one jointed 1.70 m proxy per mark and cast camera and support rays in the released files."""

import ast
import importlib
import json
import math

import numpy as np

from check import require
from parts import LABELS, ROOT, card


def figure(g, mark, seated):
    x, y, *params = mark
    angle = math.radians(params[-1])
    front = np.array([math.cos(angle), math.sin(angle), 0])
    side = np.array([-front[1], front[0], 0])
    up = np.array([0, 0, 1])
    at = np.array([x, y, 0])
    if seated:
        key, t = g.first([x, y + 0.013, 0.7], [x, y + 0.013, 0], {"board"})
        require(key == "board" and abs(0.7 - t - params[0]) < 1.0e-5, mark, t)
        z = params[0] - 0.457
    else:
        z = g.ground(x, y)
    ankle = at + z * up + (0.335 if seated else 0) * front
    pelvis = at + (z + (0.537 if seated else 0.917)) * up
    joints = [pelvis, pelvis + 0.485 * up, pelvis + 0.783 * up]
    errors = []
    for sign in [-1, 1]:
        sole = ankle + 0.083 * sign * side
        knee = sole + 0.468 * up
        shoulder = joints[1] + 0.191 * sign * side
        joints.extend(
            [
                sole,
                knee,
                shoulder,
                shoulder + front * 0.095 - up * 0.303,
                shoulder + front * 0.352 - up * 0.33,
            ]
        )
        errors.append(abs(sole[2] - g.ground(*sole[:2])))
    if not seated:
        require(abs(np.ptp(joints, axis=0)[2] - 1.7) < 1.0e-7, mark)
    require(max(errors) <= 0.01, mark, errors)
    return max(errors)


def main():
    count = views = 0
    errors = []
    for p in sorted((ROOT / "cards").glob("*.part.json")):
        c = json.loads(p.read_text(encoding="utf-8"))
        name = c["name"]
        require(p.name == name + ".part.json" and c["module"] == "parts.py", name)
        call = ast.parse(c["call"], mode="eval").body
        require(call.func.id == "part" and not call.keywords, name)
        g = getattr(importlib.import_module(c["module"][:-3]), call.func.id)(
            *[ast.literal_eval(q) for q in call.args]
        )
        require(g.name == name and json.loads(json.dumps(card(name, g))) == c, name)
        for key in ("stand", "seat"):
            for mark in c.get(key, []):
                errors.append(figure(g, mark, key == "seat"))
        for v in c["views"]:
            obj, t = g.first(v["eye"], v["look"])
            require(
                obj
                and t > 0.015
                and obj
                not in {
                    "wall",
                    "block",
                    "window-wall",
                    "lime",
                    "mortar",
                    "ceiling",
                    "stud",
                    "tie",
                    "floor",
                    "flags",
                    "planks",
                },
                name,
                obj,
                t,
            )
            views += 1
        count += 1
    require(count == len(LABELS), count)
    print(
        count,
        "cards,",
        views,
        "views,",
        len(errors),
        "proxies, max sole error",
        round(1000 * max(errors), 4),
        "mm",
    )


if __name__ == "__main__":
    main()
