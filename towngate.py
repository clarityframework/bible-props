"""towngate.py: non-combat scenic entrances and civic streetscape.

Visual references actually viewed on 24 December 2026 JST:
Tel Dan official https://en.parks.org.il/reserve-park/tel-dan-nature-reserve/
Bronze mud-brick gateway https://commons.wikimedia.org/wiki/File:Tel_Dan_Canaanite_Gate.JPG
Iron Age Tel Dan https://commons.wikimedia.org/wiki/File:Holy_Land_2022_(1)_P633_Tel_Dan_gate.jpg
Megiddo https://commons.wikimedia.org/wiki/File:Outer_opening_of_the_chambered_gate_at_Megiddo_(20531458520).jpg
Berlin reconstruction https://www.smb.museum/en/museums-institutions/pergamonmuseum/exhibitions/detail/from-fragment-to-monument/
Herodian stone photograph https://commons.wikimedia.org/wiki/File:Hebron_and_surroundings._Inner_entrance_to_Machpelah_showing_mammoth_stones_in_Herodian_wall_LOC_matpc.02624.jpg
Roman Trier https://www.trier-info.de/en/places-of-interest/porta-nigra
Medieval York https://historicengland.org.uk/images-books/photos/item/JRC01/01/010/078
See notes/towngate.md for exact observation, provenance and distinctions.

Every numerical dimension, surface subdivision, decorative pigment and
invented elevation is ours, for visual scene composition only. The
visible masonry is a shallow solid relief integral to a scenic core,
not a real load-bearing or defensive structure. No structural calculations,
actual security fittings, defensive performance, or construction plans.
"""

import math
import numpy as np
from base import Misfit
from build123d import Box, Cylinder, Pos, Rot, Polygon, extrude
from work import Work, block, soft, main

BIG = 8.0
KNOBS = dict(
    period="iron", passage=3.2, height=5.4, towers=2, thick=1.35,
    rooms=1, wing=4.2, doors="open", battlements=False, glazed=False,
    age=0.55, seed=1, ruin=False,
)
WIDEST = dict(passage=(2.4, 4.3), height=(4.4, 7.2), thick=(0.9, 1.8),
              wing=(4.0, 8.0), age=(0.0, 1.0))
TRY = [
    dict(period="bronze", rooms=0, doors=None, age=0.35, passage=2.8),
    dict(period="herod", towers=0, rooms=0, doors="half", age=0.25),
    dict(period="rome", rooms=0, doors=None, passage=3.4, age=0.70),
]
STUFF = dict(
    foot=("stone", "#948574"),
    wall=("brick", "#b59a75"),
    wall_bronze=("brick", "#ad825b"),
    wall_babylon=("brick", "#b58a5f"),
    wall_herod=("stone", "#c7b995"),
    wall_rome=("stone", "#96918a"),
    wall_medieval=("stone", "#a69b85"),
    plaster=("plaster", "#cfbaa0"),
    arch_earth=("brick", "#a88157"),
    arch_stone=("stone", "#aa9b87"),
    lintel=("wood", "#766047"),
    door=("wood", "#765136"),
    bench=("stone", "#a59680"),
    road=("stone", "#b4a18a"),
)
PERIOD = {
    # Facade silhouette and scene-scale masonry relief, not block sizes
    # copied from actual monuments.
    "bronze": ("wall_bronze", 0.56, 0.88, True),
    "iron": ("wall", 0.58, 1.02, False),
    "babylon": ("wall_babylon", 0.48, 0.76, True),
    "herod": ("wall_herod", 0.96, 1.65, False),
    "rome": ("wall_rome", 0.72, 1.20, True),
    "medieval": ("wall_medieval", 0.58, 0.94, True),
}


def _settings(k):
    unknown = set(k) - set(KNOBS)
    if unknown:
        raise Misfit("Unknown scenic knob: " + ", ".join(sorted(unknown)))
    k = {**KNOBS, **k}
    if not isinstance(k["period"], str) or k["period"] not in PERIOD:
        raise Misfit("Unknown scenic period")
    for n, (a, b) in WIDEST.items():
        v = k[n]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not a <= v <= b:
            raise Misfit(f"{n} must be between {a} and {b}")
    if type(k["towers"]) is not int or k["towers"] not in (0, 2):
        raise Misfit("towers is 0 or 2 for the facade silhouette")
    if type(k["rooms"]) is not int or not 0 <= k["rooms"] <= 3:
        raise Misfit("rooms must be 0 through 3")
    if type(k["seed"]) is not int or not 0 <= k["seed"] <= 2**32 - 1:
        raise Misfit("seed must be a nonnegative 32-bit integer")
    if k["doors"] not in (None, "open", "half", "shut"):
        raise Misfit("doors is a static scenic choice: None/open/half/shut")
    for n in ("battlements", "glazed", "ruin"):
        if type(k[n]) is not bool:
            raise Misfit(f"{n} must be true or false")
    if k["glazed"]:
        raise Misfit("Glaze is not supported by the unchanged bench shaders; no imitation gloss")
    if k["ruin"]:
        raise Misfit("This candidate is an intact civic scene, not an invented ruin")
    return k


def _layout(k):
    p, h = k["passage"], k["height"]
    arch = PERIOD[k["period"]][3]
    r = p / 2
    if arch:
        spring = min(0.52 * h, h - r - 0.55)
        if spring < 1.65:
            raise Misfit("Opening cannot be framed in this facade view at these scene scales")
    else:
        spring = min(h - 0.70, max(2.65, 0.72 * p + 0.70))
    openings = [(0.0, r, spring, arch)]
    if k["period"] == "rome":
        sr = 0.28 * p
        center = r + 1.28 + sr
        ss = min(spring - 0.22, h - sr - 0.70)
        openings = [(-center, sr, ss, True), *openings, (center, sr, ss, True)]
    outside = max(abs(c) + q for c, q, _, _ in openings) + (2.20 if k["towers"] else 1.55)
    return openings, outside


def _course_edges(a, b, count, rng, stagger, orderly):
    if count == 1:
        return np.array([a, b])
    amount = 0.07 if orderly else 0.24
    weights = rng.uniform(1 - amount, 1 + amount, count)
    if stagger:
        weights[0] *= 0.58
        weights[-1] *= 1.35
    return np.r_[a, a + (b - a) * np.cumsum(weights) / weights.sum()]


def _arch_exclusion(x0, x1, z0, z1, arches):
    for cx, radius, spring, arched in arches:
        if not arched or z1 < spring:
            continue
        near_x = max(x0, min(cx, x1))
        near_z = max(z0, min(spring, z1))
        if (near_x - cx)**2 + (near_z - spring)**2 < (radius + 0.40)**2:
            return True
    return False


def _lintel_exclusion(x0, x1, z0, z1, k):
    if k["period"] != "iron":
        return False
    _, r, spring, _ = _layout(k)[0][0]
    return x1 > -r - 0.26 and x0 < r + 0.26 and z1 > spring and z0 < spring + 0.36


def _face_cell(x0, x1, z0, z1, y, side, rise, rounding, buried):
    # Rounded visible surfaces, with their backs slightly inside the core
    # when fused. Subdivisions are scenic relief, not separate structural
    # blocks. No paint or shadow geometry.
    a, b = sorted((y - side * buried, y + side * rise))
    return soft(block(x0, x1, a, b, z0, z1), rounding)


def _panel(W, name, x0, x1, y0, y1, z0, z1, role, row, stone_w, k, rng, arches=(), cut=None, surface=True):
    if x1 <= x0 or z1 <= z0:
        return
    core = block(x0, x1, y0, y1, z0, z1)
    if cut is not None:
        core = core - cut
    if len(core.solids()) != 1:
        raise Misfit(f"{name}: scenic core is not one solid")
    faces = []
    age = k["age"]
    orderly = k["period"] in ("babylon", "herod")
    rows = max(1, round((z1 - z0) / row))
    ze = _course_edges(z0, z1, rows, rng, False, orderly)
    plaster_left = 1 if role == "wall" else 0
    if surface:
        for j in range(rows):
            count = max(1, round((x1 - x0) / stone_w))
            xe = _course_edges(x0, x1, count, rng, j % 2, orderly)
            for i in range(count):
                xa, xb, za, zb = xe[i], xe[i+1], ze[j], ze[j+1]
                if _arch_exclusion(xa, xb, za, zb, arches) or _lintel_exclusion(xa, xb, za, zb, k):
                    continue
                gap = (0.023 + 0.012 * age) * rng.uniform(0.87, 1.13)
                xx0, xx1, zz0, zz1 = xa + gap / 2, xb - gap / 2, za + gap / 2, zb - gap / 2
                if xx1 <= xx0 or zz1 <= zz0:
                    continue
                rounding = min((xx1 - xx0) * 0.14, (zz1 - zz0) * 0.18, 0.038 + 0.016 * age)
                rise = 0.075 + rng.uniform(0.0, 0.055) * (0.4 + age)
                if role == "wall_herod":
                    # Broad visible margin and shallower central raised face,
                    # an artistic treatment inspired by the photographed
                    # dressed stones, not reconstructed masonry dimensions.
                    margin = min(0.11, (xx1-xx0)*0.16, (zz1-zz0)*0.18)
                else:
                    margin = 0.0
                for side, y in ((1, y1), (-1, y0)):
                    if side == 1 and plaster_left and j == rows // 2 and i == max(0, count // 2):
                        patch = _face_cell(xx0, xx1, zz0, zz1, y, side, 0.057, rounding, 0.0)
                        W.solid(name + " surviving plaster", patch, (1,0,0), fine=0.30,
                                worn=0.31, role="plaster")
                        plaster_left -= 1
                        continue
                    face = _face_cell(xx0, xx1, zz0, zz1, y, side,
                                      rise if not margin else 0.055, rounding, 0.070)
                    faces.append(face)
                    if margin:
                        faces.append(_face_cell(xx0+margin, xx1-margin, zz0+margin, zz1-margin,
                                                y + side*0.04, side, 0.067, min(rounding, 0.028), 0.032))
    # A single solid core and connected surface relief is the order's
    # lower-cost scenic-skin option, with real modeled recesses.
    if faces:
        core = core.fuse(*faces)
    if len(core.solids()) != 1:
        raise Misfit(f"{name}: a decorative surface detached from its scenic core")
    W.solid(name, core, (0, 0, 1), fine=0.40, worn=0.29, role=role)


def _sector(cx, z, inner, outer, a, b, y, depth, n):
    ang = np.linspace(a, b, n)
    pts = [(cx + outer*math.cos(t), z + outer*math.sin(t)) for t in ang]
    pts += [(cx + inner*math.cos(t), z + inner*math.sin(t)) for t in ang[::-1]]
    face = Polygon(*pts, align=None)
    return Pos(0, y + depth, 0) * Rot(90, 0, 0) * extrude(face, amount=depth)


def _arch_decoration(W, name, cx, r, spring, y, k, rear=False):
    # Real modeled relief wedges on a continuous scenic band; not engineered
    # arch masonry. Broadly rounded silhouette with no copied monument.
    role = "arch_earth" if k["period"] in ("bronze", "babylon") else "arch_stone"
    inner, outer = r + 0.025, r + 0.36
    ring = _sector(cx, spring, inner, outer, 0, math.pi, y-0.046 if rear else y, 0.046, 25)
    wedges = []
    count = 9
    for j in range(count):
        a, b = math.pi*j/count + 0.008, math.pi*(j+1)/count - 0.008
        wedges.append(_sector(cx, spring, inner+0.012, outer-0.012, a, b, y-0.105 if rear else y+0.03, 0.075, 5))
    ring = ring.fuse(*wedges)
    if len(ring.solids()) != 1:
        raise Misfit("Scenic arch band disconnected")
    W.solid(name, ring, (0,0,1), fine=0.31, worn=0.27, role=role)


def _door_panel(W, side, k, spring, y, r):
    # Three fixed appearance scenes only. No real pivot, latch, socket or
    # operational door mechanism. Geometry is limited to wooden surfaces.
    angle = {"open": 90, "half": 48, "shut": 0}[k["doors"]]
    u = math.radians(angle)
    span = r - 0.18
    hh = min(2.95, spring - 0.15)
    local = soft(Box(span, 0.11, hh), 0.018)
    pieces = []
    for i in range(5):
        x = -span / 2 + span*(i+0.5)/5
        pieces.append(Pos(x, 0.065, 0)*soft(Box(span/5-0.024, 0.055, hh-0.045), 0.008))
    local = local.fuse(*pieces)
    if len(local.solids()) != 1:
        raise Misfit('Scenic wooden surface detached')
    sign = -side
    x = side*(r-0.12) + sign*math.cos(u)*span/2
    cy = y - math.sin(u)*span/2
    rz = -angle if side == -1 else 180 + angle
    solid = Pos(x, cy, hh/2 + 0.045)*Rot(0,0,rz)*local
    W.solid("static wooden scene surface " + str(side), solid, (0,0,1),
            fine=0.24, worn=0.36, role="door")


def _seat(W, name, x0, x1, y0, y1):
    W.solid(name, soft(block(x0,x1,y0,y1,0,0.48),0.043),
            (1,0,0), fine=0.28, worn=0.37, role="bench")


def form(**raw):
    k = _settings(raw)
    rng = np.random.default_rng(k["seed"])
    W = Work()
    opens, extent = _layout(k)
    h, t, wing = k["height"], k["thick"], k["wing"]
    y0, y1 = -t/2, t/2
    role, row, stone_w, arched = PERIOD[k["period"]]
    foot_height = min(1.25, h*0.24) if k["period"] in ("iron", "bronze") else 0.0
    spans = []
    prev = -extent
    for cx, r, spring, arc in opens:
        spans.append((prev, cx-r))
        prev = cx+r
    spans.append((prev, extent))
    for i, (a, b) in enumerate(spans):
        outer = i in (0, len(spans)-1)
        top = h + (0.65 if outer and k["towers"] else 0)
        if foot_height:
            _panel(W, f"portal pier {i} fieldstone base", a,b,y0,y1,0,foot_height,
                   "foot",0.56,0.91,k,rng,opens)
        _panel(W, f"portal pier {i} upper facade", a,b,y0,y1,foot_height,top,
               role,row,stone_w,k,rng,opens)
    for i, (cx, r, spring, arc) in enumerate(opens):
        cut = Pos(cx,0,spring)*Rot(90,0,0)*Cylinder(r,t+0.7) if arc else None
        _panel(W, f"entrance upper scenic wall {i}", cx-r,cx+r,y0,y1,spring,h,
               role,row,stone_w,k,rng,opens,cut=cut)
        if arc:
            _arch_decoration(W, f"front arch surface {i}",cx,r,spring,y1,k)
            _arch_decoration(W, f"rear arch surface {i}",cx,r,spring,y0,k,rear=True)
        elif k["period"] == "iron":
            beam = soft(block(cx-r-0.23,cx+r+0.23,y1,y1+0.19,
                              spring+0.027,spring+0.333),0.027)
            W.solid("visible wooden lintel ornament",beam,(1,0,0),fine=0.30,
                    worn=0.32,role="lintel")
    for side in (-1,1):
        a,b = sorted((side*extent,side*(extent+wing)))
        thin = t*0.72
        if foot_height:
            _panel(W,f"wing {side} stone foot",a,b,-thin/2,thin/2,0,foot_height,
                   "foot",0.60,1.05,k,rng)
        _panel(W,f"wing {side} upper wall",a,b,-thin/2,thin/2,foot_height,h*0.86,
               role,row,stone_w,k,rng)
        # Low repeated skyline ornaments only, no functional defense.
        if k["battlements"]:
            for i, x in enumerate(np.linspace(a+0.52,b-0.52,4)):
                q = soft(block(x-0.26,x+0.26,-thin/2,thin/2,h*0.86,h*0.86+0.42),0.047)
                W.solid(f"decorative skyline {side} {i}",q,(0,0,1),fine=0.36,worn=0.30,role=role)
        # Public seating beside the street, separate from service of any
        # gate mechanism, as in the civic-life references.
        r0 = k["passage"]/2
        x0,x1 = sorted((side*(extent+0.27),side*(extent+1.88)))
        _seat(W,f"street bench {side}",x0,x1,y1+0.20,y1+0.65)
        # A small rough paving area beside the central unblocked earth road.
        road = soft(block(x0-0.08,x1+0.08,y1+0.73,y1+1.42,0,0.075),0.018)
        W.solid(f"street stone paving {side}",road,(1,0,0),fine=0.28,worn=0.28,role="road")

        # Open civic bays alongside the rear of the passage. These are
        # invented scenic partitions and benches, not military rooms.
        rooms = k["rooms"]
        if rooms:
            # In the three-arch facade, leave space behind all openings.
            inner = (max(abs(c)+q for c,q,_,_ in opens)+0.30) if len(opens)>1 else r0+0.38
            outer = inner+1.58
            ax,bx = sorted((side*inner,side*outer))
            edge = side*outer
            wall_a,wall_b = sorted((edge,edge+side*0.25))
            at = y0-0.22
            end = at-rooms*1.86-0.20
            bays = block(wall_a,wall_b,end,at,0,2.30)
            partitions = []
            for j in range(rooms+1):
                yy = at-j*1.86-0.10
                partitions.append(block(min(ax,wall_a),max(bx,wall_b),yy-0.10,yy+0.10,0,2.30))
            bays = bays.fuse(*partitions)
            if len(bays.solids()) != 1:
                raise Misfit("Civic bay visual partitions disconnected")
            W.solid(f"open civic bays {side}",soft(bays,0.025),(0,0,1),
                    fine=0.38,worn=0.31,role=role)
            for j in range(rooms):
                sy = at-j*1.86-0.20
                ba,bb = sorted((side*(outer-0.42),side*(outer-0.06)))
                _seat(W,f"bay seat {side} {j}",ba,bb,sy-1.36,sy-0.23)
    if k["doors"] is not None:
        _,r,spring,_=next(x for x in opens if x[0]==0)
        for side in (-1,1):
            _door_panel(W,side,k,spring,y1-0.17,r)
    return W.done()


def way(**raw):
    """Conservative scene-space box for placing people, not a route planner."""
    k = _settings(raw)
    if k["doors"] == "shut":
        return None
    opens,_=_layout(k)
    _,r,spring,_=next(x for x in opens if x[0]==0)
    margin = 0.0
    if k["doors"] is not None:
        a=math.radians(90 if k["doors"]=="open" else 48)
        margin=0.22+(r-0.18)*math.cos(a)
    clear = r-margin
    if clear<=0:
        return None
    return dict(min=(-clear,-k["thick"]/2-k["rooms"]*1.86-0.4,0.0),
                max=(clear,k["thick"]/2+1.6,spring-0.15))


if __name__ == "__main__":
    main("towngate",form,BIG)
