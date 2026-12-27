import numpy as np
from src.geometry import spin, gl, unit


def direction(sun, i):
    t = np.asarray(i) / 119.0
    return np.asarray(sun) @ spin(13 * (t * t * (3 - 2 * t) - 1))


def daylight(doc, acc, sun):
    light = "KHR_lights_punctual"
    directions = gl(np.array([direction(sun, i) for i in range(120)]))
    # glTF light emits along local -Z. Rotate local +Z towards the sun.
    quat = unit(np.c_[-directions[:, 1], directions[:, 0], directions[:, 0] * 0, 1 + directions[:, 2]])
    k = len(doc["nodes"])
    doc["scenes"][0]["nodes"].append(k)
    doc["nodes"].append(dict(name="Sun", rotation=quat[0].tolist(), extensions={light: dict(light=0)}))
    doc.update(
        extensionsUsed=[light],
        extensions={
            light: dict(lights=[dict(type="directional", color=[1, 0.81, 0.61], intensity=3.0)])
        },
    )
    sampler = dict(
        input=acc(np.arange(120) / 24, 5126, True, True),
        output=acc(quat, 5126, False, True),
        interpolation="LINEAR",
    )
    doc["animations"] = [
        dict(
            name="Passing sun",
            samplers=[sampler],
            channels=[dict(sampler=0, target=dict(node=k, path="rotation"))],
        )
    ]
