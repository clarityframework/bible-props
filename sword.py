"""sword.py: closed ceremonial exterior, a nonfunctional scene substitute.

This is a sculptural, completely solid, rounded exterior on its own low
scenic support, not a blade, actual weapon sheath, working model, or a
museum replica. The wider ornamented end and the covered surface are fused
into one decorative body; nothing can be opened, removed, held as a weapon,
or assembled into a weapon. There is no blade, edge, point, grip, cavity,
working fitting, mount interface or manufacturing construction.

Visual material references viewed 24 December 2026 JST:
Met 11.166.1 https://www.metmuseum.org/art/collection/search/322443
Met 13.134 https://www.metmuseum.org/art/collection/search/248742
Met 26.7.1300 https://www.metmuseum.org/art/collection/search/551158
Met 65.28a,b https://www.metmuseum.org/art/collection/search/325710
No measured weapon shape, scale, structure, motif or photo is reproduced.
All numbers, including the entire scenic support, are ours for framing.
"""

import math
from base import Misfit
from build123d import Box, Cylinder, Pos, Rot, RectangleRounded, extrude
from work import Work, soft, main

KNOBS = dict(style="gold_display", scale=1.0, ornament=0.65)
WIDEST = dict(scale=(0.8, 1.2), ornament=(0.0, 1.0))
TRY = [
    dict(style="bronze_display", scale=0.8, ornament=0.0),
    dict(style="excavated_display", scale=1.0, ornament=0.4),
    dict(style="gold_display", scale=1.2, ornament=1.0),
]
STUFF = dict(
    support=("stone", "#80776a"),
    bronze_field=("bronze", "#65523b"),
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


def _patch(x, y, z, w, h, d, corner, rounding):
    """Solid rounded scenic relief patch; no hollows or working features."""
    shape = extrude(RectangleRounded(w, h, corner), amount=d)
    return Pos(x, y, z) * Rot(-90, 0, 0) * soft(shape, rounding)


def _medallion(x, y, z, r, d):
    shape = soft(Cylinder(r, d), min(r * 0.19, d * 0.22))
    return Pos(x, y + d / 2, z) * Rot(-90, 0, 0) * shape


def form(**k):
    unknown = set(k) - set(KNOBS)
    if unknown:
        raise Misfit("Unknown scenic appearance knob: " + ", ".join(sorted(unknown)))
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
    # Only a low scenic support, so the closed ornamented silhouette is
    # visible rather than submerged in a large tablet. The asset is fixed
    # as a display throughout all variants; it offers no portable pose.
    floor = Pos(0, 0, 0.018 * s) * soft(
        Box(0.80 * s, 0.21 * s, 0.036 * s), 0.006 * s
    )
    W.solid("scenic support", floor, (1, 0, 0), fine=0.043 * s, worn=0.22, role="support")

    # Continuous broad rounded covered *depiction*. Its proportions are a
    # stylized digital scene shape, not a measured sheath or blade profile.
    # The large decorative end is at least as wide as the field, never a
    # separate narrow handle. All exposed borders are softly rounded.
    z = 0.116 * s
    body = _patch(0, -0.050 * s, z, 0.650 * s, 0.160 * s,
                  0.100 * s, 0.073 * s, 0.014 * s)
    end_height = {
        "bronze_display": 0.192,
        "excavated_display": 0.176,
        "gold_display": 0.202,
    }[k["style"]]
    end_z = (0.036 + end_height / 2) * s
    body = body + _patch(-0.240 * s, -0.050 * s, end_z, 0.190 * s,
                         end_height * s, 0.100 * s, 0.080 * s, 0.015 * s)
    # The opposite end remains a blunt broad rounded ornament, not a point.
    body = body + _patch(0.242 * s, -0.050 * s, z, 0.174 * s,
                         0.160 * s, 0.100 * s, 0.075 * s, 0.013 * s)

    if k["style"] == "gold_display":
        # Golden relief rhythm and muted colored motifs inspired solely by
        # the catalogue photographs' material appearance, not their design.
        for side in (-1, 1):
            body = body + _patch(
                0.064 * s, 0.047 * s, z + side * 0.042 * s,
                0.380 * s, 0.027 * s, 0.010 * s, 0.012 * s, 0.003 * s
            )
        count = 5 if richness > 0.4 else 3
        for i in range(count):
            x = (-0.106 + (0.33 / (count - 1)) * i) * s
            W.solid(f"abstract color medallion {i}",
                    _medallion(x, 0.050 * s, z, (0.016 + 0.004 * richness) * s, 0.006 * s),
                    (0, 0, 1), fine=0.022 * s, worn=0.14, role=accent)
        W.solid("large surface seal", _medallion(-0.240 * s, 0.050 * s, end_z,
                                                0.046 * s, 0.007 * s),
                (0, 0, 1), fine=0.023 * s, worn=0.12, role=accent)
    elif k["style"] == "bronze_display":
        # Dark warm material surface and understated raised rhythm.
        for x in [-0.12, 0.0, 0.12, 0.23]:
            body = body + _medallion(x * s, 0.047 * s, z, 0.027 * s, 0.010 * s)
        W.solid("broad ornamental color field", _patch(
            -0.24 * s, 0.050 * s, end_z, 0.116 * s, 0.096 * s,
            0.006 * s, 0.044 * s, 0.002 * s
        ), (1, 0, 0), fine=0.025 * s, worn=0.15, role=accent)
        if richness > 0.5:
            W.solid("small ornamental color field",
                    _medallion(0.0, 0.057 * s, z, 0.016 * s, 0.005 * s),
                    (0, 0, 1), fine=0.020 * s, worn=0.15, role=accent)
    else:
        # Archaeological material contrast without an ivory handle or copied
        # motif. These wide pale surface areas are strictly shader roles.
        W.solid("wide pale seal color", _patch(
            -0.24 * s, 0.050 * s, end_z, 0.118 * s, 0.092 * s,
            0.006 * s, 0.039 * s, 0.002 * s
        ), (1, 0, 0), fine=0.025 * s, worn=0.20, role=accent)
        for x in (-0.08, 0.065, 0.21):
            body = body + _patch(x * s, 0.047 * s, z, 0.083 * s, 0.075 * s,
                                 0.008 * s, 0.034 * s, 0.003 * s)

    W.solid("continuous sealed exterior depiction", body, (1, 0, 0),
            fine=0.035 * s, worn=0.18, role=role)
    # Surface materials only. No joints, slots, interfaces or moving pieces.
    return W.done()


if __name__ == "__main__":
    main("sword", form)
