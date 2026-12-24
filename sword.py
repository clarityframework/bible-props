"""sword.py: visual-only substitute for order 01, a sealed ceremonial relief.

The geometry is an ornamental display tablet, NOT a sword, usable sheath,
weapon component, or archaeological reconstruction. A broad, rounded,
solid relief is permanently part of its wide decorated backing. It has no
detached object, opening, grip, edge, point, working parts or mounting socket.

Appearance inspiration, actual museum photographs viewed 2026-12-24 JST:
Met 11.166.1 https://www.metmuseum.org/art/collection/search/322443
Met 13.134   https://www.metmuseum.org/art/collection/search/248742
Met 26.7.1300 https://www.metmuseum.org/art/collection/search/551158
Met 65.28a,b https://www.metmuseum.org/art/collection/search/325710
See notes/sword.md for dates, photography, rights and limitations.
All proportions, relief motifs, virtual size and material colors are ours,
for cinematic framing only. No real weapon measurements or copied artwork.
"""

import math
from base import Misfit
from build123d import Box, Cylinder, Pos, Rot, RectangleRounded, extrude
from work import Work, soft, main

KNOBS = dict(style="bronze_display", scale=1.0, ornament=0.65)
WIDEST = dict(scale=(0.8, 1.2), ornament=(0.0, 1.0))
TRY = [
    dict(style="bronze_display", scale=0.8, ornament=0.0),
    dict(style="excavated_display", scale=1.0, ornament=0.4),
    dict(style="gold_display", scale=1.2, ornament=1.0),
]

# Shader categories only; no historical alloy, ivory or gemstone claim.
STUFF = dict(
    backing=("stone", "#96816b"),
    bronze_field=("bronze", "#64523b"),
    bronze_inlay=("bronze", "#a48551"),
    excavated_field=("iron", "#65594f"),
    excavated_inlay=("bone", "#c4b18e"),
    gold_field=("gold", "#ad823e"),
    gold_inlay=("clay", "#547a6c"),
)
STYLES = {
    "bronze_display": ("bronze_field", "bronze_inlay"),
    "excavated_display": ("excavated_field", "excavated_inlay"),
    "gold_display": ("gold_field", "gold_inlay"),
}


def _tablet_face(x, y, z, w, h, d, corner, rounding):
    """Rounded decorative tablet patch in the front (X/Z) scene plane."""
    shape = extrude(RectangleRounded(w, h, corner), amount=d)
    if rounding:
        shape = soft(shape, rounding)
    return Pos(x, y, z) * Rot(-90, 0, 0) * shape


def _medallion(x, y, z, r, d):
    """Solid abstract decorative relief, occupying only a surface patch."""
    return Pos(x, y + d / 2, z) * Rot(-90, 0, 0) * soft(
        Cylinder(r, d), min(r * 0.19, d * 0.22)
    )


def form(**k):
    unknown = set(k) - set(KNOBS)
    if unknown:
        raise Misfit("The sealed visual tablet has no such knob: " + ", ".join(sorted(unknown)))
    k = {**KNOBS, **k}
    if not isinstance(k["style"], str) or k["style"] not in STYLES:
        raise Misfit("Choose bronze_display, excavated_display or gold_display")
    for name, (lo, hi) in WIDEST.items():
        v = k[name]
        if isinstance(v, bool) or not isinstance(v, (float, int)) or not math.isfinite(v) or not lo <= v <= hi:
            raise Misfit(f"{name} must be between {lo} and {hi}")
    s = float(k["scale"])
    richness = float(k["ornament"])
    role, accent = STYLES[k["style"]]

    W = Work()
    # Entire asset is a broad, freestanding scenic plaque and integral lower
    # display support. These are camera-framing choices, not object measures.
    z = 0.245 * s
    plinth = Pos(0, 0, 0.037 * s) * soft(
        Box(0.70 * s, 0.23 * s, 0.074 * s), 0.009 * s
    )
    backing = _tablet_face(
        0, -0.075 * s, z, 0.63 * s, 0.39 * s, 0.15 * s, 0.043 * s, 0.007 * s
    )
    W.solid("fixed scenic tablet", plinth + backing, (1, 0, 0), fine=0.046 * s, worn=0.24, role="backing")

    # The raised, closed emblem and field are one continuous decorative
    # surface, deliberately without a separate encased object or mechanism.
    facing = _tablet_face(
        0, 0.075 * s, z, 0.56 * s, 0.325 * s, 0.024 * s, 0.036 * s, 0.004 * s
    )
    emblem = _tablet_face(
        0, 0.094 * s, z, 0.435 * s, 0.146 * s, 0.031 * s, 0.068 * s, 0.012 * s
    )
    facing = facing + emblem

    # Distinct decorative fields, not resized copies of real artifacts.
    # The ornaments are abstract, with no claimed inscription or provenance.
    if k["style"] == "bronze_display":
        row = [-0.14, 0, 0.14]
        if richness > 0.5:
            row = [-0.17, -0.085, 0, 0.085, 0.17]
        for side in (-1, 1):
            for x in row:
                facing = facing + _medallion(x * s, 0.097 * s, z + side * 0.107 * s, 0.019 * s, 0.007 * s)
        centers = [-0.12, 0, 0.12] if richness > 0.35 else [0]
        for i, x in enumerate(centers):
            item = _medallion(x * s, 0.125 * s, z, 0.028 * s, 0.006 * s)
            W.solid(f"surface color motif {i}", item, (1, 0, 0), fine=0.022 * s, worn=0.15, role=accent)
    elif k["style"] == "excavated_display":
        # Pale contrasting areas on dark material; not a copied ivory handle.
        for side in (-1, 1):
            x = side * 0.11 * s
            item = _tablet_face(x, 0.125 * s, z, 0.095 * s, 0.072 * s, 0.005 * s, 0.025 * s, 0.001 * s)
            W.solid(f"pale decorative patch {side}", item, (1, 0, 0), fine=0.023 * s, worn=0.16, role=accent)
        for side in (-1, 1):
            facing = facing + _tablet_face(
                0, 0.096 * s, z + side * 0.113 * s,
                (0.27 + 0.08 * richness) * s, 0.028 * s, 0.008 * s, 0.012 * s, 0.002 * s
            )
    else:
        # Warm relief and muted blue-green abstract color accents. No gems,
        # fasteners, practical sheath, or traced Sasanian decorative motifs.
        for i, x in enumerate([-0.16, -0.08, 0, 0.08, 0.16]):
            r = (0.018 + 0.006 * richness) * s if i != 2 else 0.032 * s
            item = _medallion(x * s, 0.125 * s, z, r, 0.006 * s)
            W.solid(f"colored relief patch {i}", item, (0, 0, 1), fine=0.020 * s, worn=0.12, role=accent)
        for side in (-1, 1):
            for x in [-0.19, -0.095, 0, 0.095, 0.19]:
                facing = facing + _medallion(x * s, 0.097 * s, z + side * 0.112 * s, 0.018 * s, 0.009 * s)
    W.solid("sealed ornamental field", facing, (1, 0, 0), fine=0.039 * s, worn=0.18, role=role)
    # Material-boundary parts meet the fixed display surface. There are
    # intentionally no mechanical joints or weapon-component interfaces.
    return W.done()


if __name__ == "__main__":
    main("sword", form)
