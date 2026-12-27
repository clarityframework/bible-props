"""The same sampled breath drives upper body, head movement and the exported GLB."""

from mesh import V, np, pi, gltf

DYNAMIC = ("ward", "rail")


def paths(k):
    if k not in DYNAMIC:
        return {}
    t = np.arange(121) / 24
    # Chest / shoulder amplitudes, derived from the normalized breath oscillator.
    period, mag = (2.25, 1.7) if k == "ward" else (4.31, 1.0)

    def swing(t):
        q = 2 * pi * t / period + 0.15 * np.sin(1.7 * t) + 0.463
        return mag * (0.75 - 0.25 * np.cos(q)) * np.sin(q)

    dx = swing(t) - swing(0)
    vel = np.stack((dx * (-0.0021 if k == "ward" else 0.0031), dx * 0.0014, 0.0105 * 0.22 * dx), 1)
    head = vel * 0.95
    if k == "rail":
        y = (1 - np.cos(t * pi * 2 / 4.65)) * 0.5
        head = head + y[:, None] * [-0.017, 0.002, -0.004]
    return {
        "Head": head,
        "Jacket coat": vel,
        "Sleeve": vel * 0.367,
        "Neck": vel * 0.91,
        **({"Scarf": vel, "Linen": np.zeros_like(vel)} if k == "rail" else {"Blanket": vel * 0.413}),
    }


def motion(k, J):
    def apply(d, access):
        for name, p in J.items():
            d["scenes"][0]["nodes"].append(len(d["nodes"]))
            d["nodes"].append(dict(name=name, translation=gltf(V([p]))[0].tolist()))
        tracks = paths(k)
        if not tracks:
            return

        def curve(a, pos=False):
            idx = access(np.ascontiguousarray(a, "f"), pos)
            d["bufferViews"][d["accessors"][idx]["bufferView"]].pop("target", None)
            return idx

        t = curve(np.arange(121).reshape(-1, 1) / 24, True)
        animation = dict(name="Breath", channels=[], samplers=[])
        for i, node in enumerate(d["nodes"]):
            name = node["name"]
            if name in tracks and np.any(tracks[name]):
                sampler = dict(input=t, output=curve(gltf(tracks[name])), interpolation="LINEAR")
                animation["channels"].append(
                    dict(sampler=len(animation["samplers"]), target=dict(node=i, path="translation"))
                )
                animation["samplers"].append(sampler)
        d["animations"] = [animation]

    return apply
