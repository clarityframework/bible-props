"""Propose a deterministic set of joint depths for intersecting cut faces."""

from contact import *
from collections import defaultdict
import json
from bond import FILE


def selection(m, i):
    file, name, k, points, f, nodes = view.parts[m]
    base = int(i) % len(f)
    # Recognize the exact twelve-triangle pattern exported by Model.brick.
    start = len(f) - 12 * (1 + (len(f) - 1 - base) // 12)
    if start < 0 or name == "Reveals":
        return
    vert = int(f[start, 0])
    if not np.array_equal(f[start : start + 12].astype(int), F + vert):
        return
    side = (base - start) // 2
    if name in ("Stone grade", "Earth grade"):
        if side != 5 or (points[vert : vert + 24, 1].min() < -599.99):
            return
    return file, name, k, vert, side


def propose(pairs):
    graph = defaultdict(set)
    alone = set()
    extra = Counter()
    parts = {}
    for m, i, n, j in pairs:
        a = selection(m, i)
        b = selection(n, j)
        if a is None and b is None or a == b:
            extra[tuple(sorted([view.labels[m], view.labels[n]]))] += 1
            continue
        if a is None:
            a, b = b, a
        if b is None:
            alone.add(a)
        else:
            graph[a].add(b)
            graph[b].add(a)
    previous = {tuple(row[:-1]): row[-1] for row in json.loads(FILE.read_text())} if FILE.exists() else {}

    def key(a):
        return (a not in alone, -len(graph.get(a, ())), a)

    # This is a vertex cover of the conflict graph, with discrete depth
    # increments for joins between faces already moved in earlier passes.
    depth = {}
    for a in sorted(alone | set(graph), key=key):
        adjacent = graph.get(a, ())
        if a not in alone and all(n in depth for n in adjacent):
            continue
        file, name, k, idx, side = a
        sign = -1 if name in ("Stone grade", "Earth grade", "SouthSteps", "Verge", "Subgrade") else 1
        if name in ("LongColumn", "Low", "Royal") and side == 1:
            sign = 1
        gap = 0.125 if name.startswith("Letters") else 0.43
        active = {abs(depth[n]) for n in adjacent if n in depth}
        depth[a] = gap
        while depth[a] in active:
            depth[a] += gap
        depth[a] *= sign
    rows = previous.copy()
    for a, mm in depth.items():
        file, name, k, idx, side = a
        rows[a] = round(rows.get(a, 0) + mm, 4)
        if name in ("Inner", "Second", "Circuit", "Barrel entry"):
            opposite = (file, name, k, idx, side ^ 1)
            rows[opposite] = rows[a]
    print("changes", len(rows), "unhandled", extra.most_common(), flush=True)
    FILE.write_text("[\n" + ",\n".join(json.dumps([*a, rows[a]]) for a in sorted(rows)) + "\n]\n")
    return rows


if __name__ == "__main__":
    view.setshot(FILES)
    pairs = np.load(ROOT / "work/overlap.npy") if "--cached" in sys.argv else duplicate()
    if len(pairs):
        propose(pairs)
