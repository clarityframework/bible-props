import ctypes as C
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

from cards import specs
from parts import ROOT, load_glb


def ptr(x):
    return C.c_void_p(x.ctypes.data)


def relation(a, b, height=0.0, span=0.0):
    if not hasattr(relation, "fn"):
        fn = C.CDLL(str(ROOT / "contact.so")).relation
        fn.restype = C.c_double
        fn.argtypes = (
            [C.c_int, C.c_void_p, C.c_void_p] * 2 + [C.c_double] * 3 + [C.c_void_p]
        )
        relation.fn = fn
    ids = np.zeros(2, "i")
    for p in [a, b]:
        if not (
            p.v.shape[1] == 15
            and p.v.dtype == np.float32
            and p.f.shape[1] == 4
            and p.f.dtype == np.int32
            and p.f.flags.c_contiguous
            and p.v.flags.c_contiguous
        ):
            raise ValueError(p.name)
    result = relation.fn(
        len(a.f),
        ptr(a.v),
        ptr(a.f),
        len(b.f),
        ptr(b.v),
        ptr(b.f),
        height,
        span,
        0.00001,
        ptr(ids),
    )
    if ids[0] < 0:
        return result, "", ""
    return result, a.names(ids[0]), b.names(ids[1])


def partition(p, keys):
    runs = []
    ranges = {}
    k = 0
    for n in keys:
        i, j = p.nodes[n]
        ranges[n] = (k, k + j - i)
        k += j - i
        runs.append(p.f[i:j])
    return replace(p, nodes=ranges, f=np.vstack(runs))


def check(name, folder=ROOT / "models"):
    p = load_glb(folder / (name + ".glb"), name)
    actors = {}
    world = []
    for key in p.nodes:
        if key[0] == "p" and key[1:3].isdigit():
            actors.setdefault(key[:3], []).append(key)
        else:
            world.append(key)
    groups = [partition(p, keys) for keys in actors.values()]
    count = 0
    hits = []
    for i, b in enumerate(groups):
        env = world[:]
        while env:
            _, hit, part = relation(partition(p, env), b)
            if not hit:
                break
            # Measure suspected support contact on the corresponding lower envelope.
            target = p.split(part)
            if (hit, part) in [
                ("gravel/gravel", "p01_sandal/sandal"),
                ("stool/elm", "p00_tunic/tunic"),
            ]:
                delta, _, _ = relation(p.split(hit), target, target.bounds[0, 2], 0.032)
                print("contact", hit, part, "height mm", delta * 1000, flush=True)
                if abs(delta) > 0.00001:
                    hits.append((hit, part, delta))
            else:
                hits.append((hit, part))
            env.remove(hit)
        for a in groups[:i]:
            count += 1
            _, hit, part = relation(a, b)
            if hit:
                hits.append((hit, part))
    print(name, len(groups), count, hits, flush=True)
    return hits


if __name__ == "__main__":
    findings = []
    for name in specs:
        findings.extend(check(name))
    for folder in map(Path, sys.argv[1:]):
        for base in ("forum", "shore"):
            for k in (0, 23, 57, 84, 119):
                findings.extend(check(f"{base}_{k:03}", folder))
    if findings:
        raise ValueError(findings)
