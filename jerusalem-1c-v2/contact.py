from city import *
from collections import Counter


def duplicate():
    counts = np.array([len(f) for v, f in view.meshes], "i")
    result = np.empty((400000, 4), "i")
    n = lib.overlap(ptr(counts), len(result), ptr(result))
    print("Overlap pairs", n, "from", counts.sum(), "triangles", flush=True)
    assert 0 <= n < len(result)
    return result[:n]


def report(pairs):
    keys = Counter(tuple(sorted((view.labels[m], view.labels[n]))) for m, i, n, j in pairs)
    for (a, b), n in keys.most_common():
        print(n, *a, *b)
    return keys


if __name__ == "__main__":
    view.setshot(FILES)
    pairs = duplicate()
    report(pairs)
    from verify import write

    write(
        "audit",
        "opaque_triangles coplanar_overlap_pairs",
        [[sum(len(f) for _, f in view.meshes), len(pairs)]],
    )
    np.save(ROOT / "work" / "overlap.npy", pairs)
    if len(pairs):
        raise SystemExit("Coincident surfaces")
