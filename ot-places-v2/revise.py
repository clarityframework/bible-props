"""Make substitutions only after v1 has finished. Unrelated parts keep their seed."""

from mesh import V, rz
import numpy as np
from carve import place
from oxen import capital, standing


def upgrade(s):
    s.parts = [q for q in s.parts if not hasattr(q, "job")]
    for action, args, old in s.pending:
        if action == "capital":
            x, y, turned = args
            place(s, capital(turned), old[0].node, [x, y, 0])
        elif action == "cherub":
            from wings import figures

            figures(s, old, *args)
        elif action == "screen":
            from wings import curtain

            curtain(s, old, *args)
        elif action == "embroidery":
            from wings import roof

            roof(s)
        elif action == "inscribe":
            from incise import inscribe

            inscribe(s, old, *args)
        elif action == "plaque":
            continue
        elif action == "support":
            p, d = args
            offset = rz(d).T @ (p - [-14, -27, 0])
            centre = V([-14, -27, 0]) + rz(d) @ V([3.234, offset[1] * 1.479 / 1.52, 0])
            place(s, standing(), old[0].node, centre * s.cubit, rz(d), s.cubit)
        elif action == "paving":
            paving(s, old)
        elif action in ("old-relief", "front-bricks", "side-bricks"):
            continue
        else:
            s.parts.extend(old)
    if s.root == "babylon":
        from glaze import walls

        walls(s)
    return s


def paving(s, old):
    # Trim only the exterior pavers that would project under the two floors.
    u = s.cubit
    with s.group("pavement"):
        for q in old:
            x, y = q.p[:, :2].min(0) / u
            r, t = q.p[:, :2].max(0) / u
            if r <= -10 or x >= 10 or t <= -10:
                s.parts.append(q)
                continue

            def piece(a, b, c, d):
                if c - a > 0.015 and d - b > 0.015:
                    s.B(
                        u * (a + c) / 2,
                        u * (b + d) / 2,
                        -0.118 * u,
                        u * (c - a),
                        u * (d - b),
                        0.118 * u,
                        "chalk",
                        0.009 * u,
                    )
                    s.parts[-1].tint = q.tint

            piece(x, y, r, -10.009)
            piece(x, max(-10, y), -10.009, t)
            piece(10.009, max(-10, y), r, t)
