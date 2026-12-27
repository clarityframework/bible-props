"""Measure supports on the exported floor triangles, with the props removed."""

from city import *
from verify import write
import json, csv, struct, sys

BASES = {
    "hills": ["Watershed", "Well floor", "Terrace floor", "Trimmed terrace"],
    "precinct": ["Plateau", "SouthSteps"],
    "courts": ["Flagstones", "PorchAscent", "Priests floor", "EastSteps", "Women floor", "Inner floor"],
    "court": ["Colonnade", "Flagstones", "Patio roof"],
    "ascent": ["Stone grade", "Earth grade", "Verge", "Slabs", "L1000 flag", "Table boards"],
    "camp": ["Camp level"],
    "gate": ["Gate terrace", "Bedding", "Flagstones"],
    "lane": ["Steep lane", "Earthen cap", "Upper gangway", "Threshold"],
}


def root(n):
    x, z, y = n["translation"]
    return np.array([x, -y, z], float)


def supports(k):
    lib.start()
    selected = BASES[k]
    for (v, f), (file, name) in zip(view.meshes, view.labels):
        if (file == k and name in selected) or (file == "precinct" and name == "Plateau" and k == "courts"):
            lib.geometry(len(v), len(f), 0, ptr(v), ptr(f))
    lib.commit()
    anchor = {}
    for (v, f), (file, name, mat, local, indices, places) in zip(view.meshes, view.parts):
        if file != k:
            continue
        if name.startswith(
            (
                "Jar",
                "Lime flask",
                "Cypress",
                "Olive",
                "Garden",
                "Atrium",
                "Terrace",
                "Guest",
                "Traveller",
                "Flint",
                "Passer",
                "Shelter",
                "Courtyard visitor",
                "Scale_170",
                "Fig",
                "Date",
                "Onion",
                "Pomegranate",
                "Bread",
                "LongColumn",
                "Royal",
                "Low",
                "Courtyard column",
            )
        ):
            if len(places) == 1 and np.linalg.norm(root(places[0])) < 0.01:
                continue
            if name in (
                "Terrace foot",
                "Terrace floor",
                "Lower house",
                "Lower bank",
                "Lower terrace",
                "Olive terraces",
                "Royal court",
            ):
                continue
            for j, t in enumerate(places):
                p = root(t)
                tag = name.rstrip("0123456789").strip()
                if name == "Scale_170":
                    tag = name
                if tag in ("Atrium", "Terrace"):
                    # Measure at a supporting post or wall, never inside a courtyard hole.
                    i = int(np.argmin(local[:, 2]))
                    p[:2] = v[j * len(local) + i, :2]
                if name.startswith("Flint"):
                    p[2] += local[:, 2].min() * t["scale"][1]
                anchor[(tag, name, j)] = p
    if k == "camp":
        for row in csv.DictReader(open(ROOT / "animal_stand.csv")):
            anchor[("reserved", "reserved", int(row["id"]))] = V(
                [float(row[c]) for c in ["x", "y", "ground_z"]]
            )
    labels = list(anchor)
    points = V(list(anchor.values()))
    gap = rays(points + Z * 0.5154, -Z) - 0.5154
    result = []
    for group in sorted(set(l[0] for l in labels)):
        ids = np.array([i for i, a in enumerate(labels) if a[0] == group])
        if len(ids) == 0:
            continue
        delta = gap[ids] * 1000
        i = ids[np.argmax(delta)]
        # Vertex heights and mesh transforms use float32 in the GLB renderer.
        hits = (delta > 0.25).sum()
        if hits:
            print(
                k,
                group,
                len(ids),
                hits,
                round(float(max(delta)), 3),
                labels[i],
                points[i].round(3),
                flush=True,
            )
        result.append([k, group, len(ids), round(float(min(delta)), 3), round(float(max(delta)), 3), hits])
    return result


if __name__ == "__main__":
    view.setshot(FILES)
    rows = [r for k in FILES for r in supports(k)]
    write("support", "part anchor count min_offset_mm max_offset_mm clear", rows)
    print("anchors", sum(r[2] for r in rows), "above", sum(r[-1] for r in rows))
    assert not sum(r[-1] for r in rows)
