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
    foot_bronze=("stone", "#987c63"),
    foot_dark=("stone", "#766e63"),
    foot_light=("stone", "#b2a28b"),
    wall=("brick", "#b59a75"),
    wall_bronze=("plaster", "#a77d57"),
    wall_babylon=("brick", "#b58a5f"),
    wall_herod=("stone", "#c7b995"),
    wall_rome=("stone", "#96918a"),
    wall_medieval=("stone", "#a69b85"),
    plaster=("plaster", "#b9a78b"),
    arch_earth=("brick", "#a88157"),
    arch_bronze=("plaster", "#a9825d"),
    arch_stone=("stone", "#aa9b87"),
    lintel=("wood", "#766047"),
    door=("wood", "#765136"),
    bench=("stone", "#a59680"),
    road=("stone", "#b4a18a"),
    road_bronze=("stone", "#a3937d"),
    earth_bronze=("plaster", "#a78665"),
)
PERIOD = {
    # Facade silhouette and scene-scale masonry relief, not block sizes
    # copied from actual monuments.
    "bronze": ("wall_bronze", 0.32, 0.56, True),
    "iron": ("wall", 0.30, 0.58, False),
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



def _face_cell(x0, x1, z0, z1, y, side, rise, rounding, buried, front_only=False):
    # The earthen wall uses very shallow, softened visible rims rather
    # than the first candidate's deep protruding Lego-like blocks.
    a, b = sorted((y - side * buried, y + side * rise))
    solid = block(x0, x1, a, b, z0, z1)
    if front_only:
        outside = y + side * rise
        return soft(solid, rounding, lambda e: abs(e.center().Y-outside) < 1e-5)
    return soft(solid, rounding)


def _angular_points(xa, xb, za, zb, rng, shape=1.0):
    """A varied scenic rock outline inside its cell, not a regular box."""
    w, h = xb-xa, zb-za
    v = rng.uniform(0.12, 0.30, 8) * shape
    # Ordered cut corners, independently uneven, remain within the cell.
    return [(xa+w*v[0], za), (xb-w*v[1], za+h*0.025),
            (xb, za+h*v[2]), (xb-w*0.018, zb-h*v[3]),
            (xb-w*v[4], zb), (xa+w*v[5], zb-h*0.021),
            (xa, zb-h*v[6]), (xa+w*0.026, za+h*v[7])]


def _polygon_face(pts, y, side, rise, buried, rounding):
    a,b = sorted((y-side*buried, y+side*rise))
    q = Pos(0,b,0)*Rot(90,0,0)*extrude(Polygon(*pts,align=None),amount=b-a)
    outside = y+side*rise
    return soft(q, rounding, lambda e: abs(e.center().Y-outside)<1e-5)


def _rough_cells(xa, xb, za, zb, rng):
    # Some irregular small infill pockets next to a larger face. The cells
    # form visual relief on a core; they make no assertion of structural
    # bonding or historically measured rock shapes.
    if xb-xa < 0.46 or zb-za < 0.28 or rng.random() > 0.43:
        return [(xa,xb,za,zb)]
    ratio = rng.uniform(0.25,0.37)
    split = xa+(xb-xa)*(ratio if rng.random()<0.5 else 1-ratio)
    if split-xa < xb-split:
        small=(xa,split); large=(split,xb)
    else:
        small=(split,xb); large=(xa,split)
    zcut=za+(zb-za)*rng.uniform(0.42,0.61)
    return [(large[0],large[1],za,zb),
            (small[0],small[1],za,zcut),(small[0],small[1],zcut,zb)]


def _plaster_outline(bounds, rng):
    xa,xb,za,zb=bounds; w=xb-xa; h=zb-za
    # Torn material transition, not a square applied tile. No patterns
    # copied from an artifact and no baked-in color/shadow texture.
    j=lambda scale: float(rng.uniform(-scale,scale))
    uv=[(0.08,0.17),(0.26,0.04),(0.45,0.10),(0.72,0.03),(0.93,0.20),
        (0.87,0.47),(0.99,0.66),(0.75,0.88),(0.50,0.96),
        (0.34,0.80),(0.12,0.94),(0.04,0.58),(0.15,0.36)]
    return [(xa+w*min(0.99,max(0.01,u+j(0.025))),
             za+h*min(0.99,max(0.01,v+j(0.025)))) for u,v in uv]


def _overlap_rect(a,b,c,d,bb):
    return bb is not None and a<bb[1] and b>bb[0] and c<bb[3] and d>bb[2]


def _panel(W, name, x0, x1, y0, y1, z0, z1, role, row, stone_w,
           k, rng, arches=(), cut=None, surface=True, returns=(), return_zones=None):
    if x1 <= x0 or z1 <= z0:
        return
    core = block(x0, x1, y0, y1, z0, z1)
    if cut is not None:
        core = core - cut
    if len(core.solids()) != 1:
        raise Misfit(f"{name}: scenic core is not one solid")
    faces = []
    age = k["age"]
    earth = k["period"]=="iron" and role=="wall"
    rough = k["period"]=="iron" and role=="foot"
    bronze_earth = k["period"]=="bronze" and role=="wall_bronze"
    bronze_foot = k["period"]=="bronze" and role=="foot_bronze"
    irregular = rough or bronze_foot
    # Soft, continuous earthen masses on the outer part of the piers.
    # The scenic portal is visually set back from these rounded surfaces.
    # This is invented geometry for an image, not a structural wall design.
    bulge=None
    if k["period"]=="bronze" and name.startswith("portal pier"):
        width=x1-x0
        if "pier 0 " in name:
            xa,xb=x0+0.045,x0+0.62*width
        else:
            xa,xb=x1-0.62*width,x1-0.045
        bulge=(xa,xb,z0,z1)
        q=soft(block(xa,xb,y1-0.10,y1+0.32,z0,z1),
               min(0.12,(z1-z0)*0.14,(xb-xa)*0.16))
        core=core.fuse(q)
        if len(core.solids())!=1:
            raise Misfit(f"{name}: earthen scenic mass disconnected")
    phase=float(rng.uniform(0,2*math.pi)) if bronze_earth else 0.0
    orderly = k["period"] in ("babylon", "herod")
    if rough:
        row,stone_w=0.37,0.78
    elif bronze_foot:
        row,stone_w=0.31,0.57
    rows = max(1, round((z1 - z0) / row))
    ze = _course_edges(z0,z1,rows,rng,False,orderly)
    # A modest whole material fragment with missing irregular edges, placed
    # differently per wall. Reserve intersecting cells so its geometry
    # cannot overlap individually raised brick relief.
    plaster = None
    if earth and (x1-x0)>1.2 and (z1-z0)>1.3:
        pw=min((x1-x0)*0.44,float(rng.uniform(0.86,1.35)))
        ph=min((z1-z0)*0.36,float(rng.uniform(0.62,0.98)))
        for _ in range(6):
            px=float(rng.uniform(x0+pw/2+0.08,x1-pw/2-0.08))
            pz=float(rng.uniform(z0+ph/2+0.08,z1-ph/2-0.08))
            bb=(px-pw/2,px+pw/2,pz-ph/2,pz+ph/2)
            if not _lintel_exclusion(*bb,k):
                plaster=bb
                break
    color_left = 2 if rough else 0
    if surface:
        for j in range(rows):
            count=max(1,round((x1-x0)/stone_w))
            xe=_course_edges(x0,x1,count,rng,j%2,orderly)
            for i in range(count):
                xa,xb,za,zb=xe[i],xe[i+1],ze[j],ze[j+1]
                if _arch_exclusion(xa,xb,za,zb,arches) or _lintel_exclusion(xa,xb,za,zb,k):
                    continue
                cells=_rough_cells(xa,xb,za,zb,rng) if irregular else [(xa,xb,za,zb)]
                for u,(a,b,c,d) in enumerate(cells):
                    # Weathered mud shows courses in broad regions, with
                    # neighboring faces fading into continuous earthen
                    # surface. No image is projected onto the geometry.
                    if bronze_earth:
                        u0=((a+b)/2-x0)/(x1-x0)
                        v0=((c+d)/2-z0)/(z1-z0)
                        reveal=float(np.clip(0.44+0.29*math.sin(4.6*u0+phase)*math.cos(4.8*v0+0.7)+0.25*math.cos(5.2*v0+phase*0.65),0,1))
                        if reveal < 0.18:
                            continue
                        gap=(0.009+0.012*reveal)*rng.uniform(0.82,1.18)
                    else:
                        gap=((0.015+0.006*age)*rng.uniform(0.78,1.22) if earth else (0.025+0.01*age)*rng.uniform(0.78,1.22) if irregular else (0.023+0.012*age)*rng.uniform(0.87,1.13))
                    xx0,xx1,zz0,zz1=a+gap/2,b-gap/2,c+gap/2,d-gap/2
                    if xx1<=xx0 or zz1<=zz0:
                        continue
                    if earth:
                        rounding=min((xx1-xx0)*0.07,(zz1-zz0)*0.12,0.011)
                        rise=float(rng.uniform(0.018,0.036))
                    elif bronze_earth:
                        rounding=min((xx1-xx0)*0.07,(zz1-zz0)*0.12,0.008+0.004*age)
                        rise=0.007+0.025*reveal
                    elif irregular:
                        rounding=min((xx1-xx0)*0.12,(zz1-zz0)*0.13,0.024)
                        rise=float(rng.uniform(0.055,0.105))
                    else:
                        rounding=min((xx1-xx0)*0.14,(zz1-zz0)*0.18,0.038+0.016*age)
                        rise=0.075+rng.uniform(0.0,0.055)*(0.4+age)
                    margin=min(0.11,(xx1-xx0)*0.16,(zz1-zz0)*0.18) if role=="wall_herod" else 0.0
                    pts=_angular_points(xx0,xx1,zz0,zz1,rng,shape=1.0 if irregular else 0.33) if irregular or (bronze_earth and rng.random()<0.38) else None
                    for side,y in ((1,y1),(-1,y0)):
                        if side==1 and (_overlap_rect(a,b,c,d,plaster) or _overlap_rect(a,b,c,d,bulge)):
                            continue
                        if rough and side==1 and color_left and rng.random()<0.22:
                            # A few independent shaded stone faces, meeting
                            # the core plane without volume overlap.
                            accent="foot_dark" if color_left==2 else "foot_light"
                            q=_polygon_face(pts,y,side,rise,0,rounding)
                            W.solid(f"{name} distinct toned face {j} {i} {u}",q,(0,0,1),
                                    fine=0.35,worn=0.24,role=accent)
                            color_left-=1
                            continue
                        if pts is not None:
                            faces.append(_polygon_face(pts,y,side,rise,0.045 if bronze_earth else 0.060,rounding))
                        else:
                            faces.append(_face_cell(xx0,xx1,zz0,zz1,y,side,
                                                   rise if not margin else 0.055,
                                                   rounding,0.045 if earth or bronze_earth else 0.070,
                                                   front_only=earth or bronze_earth))
                        if margin:
                            faces.append(_face_cell(xx0+margin,xx1-margin,zz0+margin,zz1-margin,
                                                    y+side*0.04,side,0.067,min(rounding,0.028),0.032))
    if plaster is not None:
        q=_polygon_face(_plaster_outline(plaster,rng),y1,1,0.023,0.0,0.006)
        W.solid(name+" weathered plaster fragment",q,(1,0,0),fine=0.30,
                worn=0.26,role="plaster")
    # Visible masonry turns around the exposed small end faces and the
    # sides of the central opening, instead of rendering a flat plain slab.
    # The shallow return meshes are integral to the same scenic core.
    for side in returns:
        x=x0 if side==-1 else x1
        expose=z1
        for cx,rr,spring,arc in arches:
            if abs(x-(cx-rr if side==1 else cx+rr))<1e-6:
                expose=min(expose,spring-0.012)
        zones=(return_zones or {}).get(side,[(y0,y1,z0,expose)])
        for ya,yb,za,zb in zones:
            if yb<=ya or zb<=za:
                continue
            for j in range(rows):
                # Preserve the baseline random sequence even for rows
                # clipped out of the old Iron returns.
                n=max(1,round((yb-ya)/stone_w))
                ue=_course_edges(ya,yb,n,rng,j%2,orderly)
                c,d=max(ze[j],za),min(ze[j+1],zb,expose)
                g=0.017 if earth or bronze_earth else 0.027
                if d-c<=g:
                    continue
                for i in range(n):
                    a,b=ue[i],ue[i+1]
                    if b-a<=g:
                        continue
                    ur0,ur1,zr0,zr1=a+g/2,b-g/2,c+g/2,d-g/2
                    if irregular:
                        pts=_angular_points(ur0,ur1,zr0,zr1,rng)
                        q=_polygon_face(pts,-x,-side,0.043,0.060,0.015)
                    else:
                        if bronze_earth and math.sin(phase+0.8*j+0.65*i)<-0.25:
                            continue
                        q=_face_cell(ur0,ur1,zr0,zr1,-x,-side,0.024 if earth or bronze_earth else 0.043,
                                     0.009 if earth or bronze_earth else 0.015,0.050,front_only=True)
                    faces.append(Rot(0,0,90)*q)
    if faces:
        core=core.fuse(*faces)
    if len(core.solids()) != 1:
        raise Misfit(f"{name}: a decorative surface detached from its scenic core")
    W.solid(name,core,(0,0,1),fine=0.40,worn=0.29,role=role)

def _sector(cx, z, inner, outer, a, b, y, depth, n):
    ang = np.linspace(a, b, n)
    pts = [(cx + outer*math.cos(t), z + outer*math.sin(t)) for t in ang]
    pts += [(cx + inner*math.cos(t), z + inner*math.sin(t)) for t in ang[::-1]]
    face = Polygon(*pts, align=None)
    return Pos(0, y + depth, 0) * Rot(90, 0, 0) * extrude(face, amount=depth)


def _arch_decoration(W, name, cx, r, spring, y, k, rear=False):
    # Visual surface wedges only; no engineering arch design.
    # Bronze uses a very low, near-earth-colored layer so the opening
    # reads as part of the earthen mass rather than an applied stone ring.
    bronze = k["period"]=="bronze"
    role = "arch_bronze" if bronze else "arch_earth" if k["period"]=="babylon" else "arch_stone"
    inner,outer=r+0.025,r+(0.32 if bronze else 0.36)
    base_depth=0.021 if bronze else 0.046
    offset=0.012 if bronze else 0.030
    wedge_depth=0.024 if bronze else 0.075
    ring=_sector(cx,spring,inner,outer,0,math.pi,y-base_depth if rear else y,base_depth,25)
    wedges=[]
    count=13 if bronze else 9
    for j in range(count):
        a,b=math.pi*j/count+0.008,math.pi*(j+1)/count-0.008
        wedges.append(_sector(cx,spring,inner+0.012,outer-0.012,a,b,
                              (y-offset-wedge_depth if bronze else y-0.105) if rear else y+offset,wedge_depth,5))
    ring=ring.fuse(*wedges)
    if len(ring.solids())!=1:
        raise Misfit("Scenic arch band disconnected")
    W.solid(name,ring,(0,0,1),fine=0.31,worn=0.27,role=role)


def _door_panel(W, side, k, spring, y, r):
    # Three fixed appearance scenes only. No real pivot, latch, socket or
    # operational door mechanism. Geometry is limited to wooden surfaces.
    angle = {"open": 90, "half": 48, "shut": 0}[k["doors"]]
    u = math.radians(angle)
    span = r - (0.29 if k["period"] in ("iron","bronze") else 0.18)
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
    x = side*(r-(0.235 if k["period"] in ("iron","bronze") else 0.12)) + sign*math.cos(u)*span/2
    cy = y - math.sin(u)*span/2
    rz = -angle if side == -1 else 180 + angle
    solid = Pos(x, cy, hh/2 + 0.045)*Rot(0,0,rz)*local
    W.solid("static wooden scene surface " + str(side), solid, (0,0,1),
            fine=0.24, worn=0.36, role="door")


def _seat(W, name, x0, x1, y0, y1, rng=None):
    if rng is None:
        shape=soft(block(x0,x1,y0,y1,0,0.48),0.043)
    else:
        shape=soft(extrude(Polygon(*_angular_points(x0,x1,y0,y1,rng),align=None),amount=0.48),0.043)
    W.solid(name,shape,(1,0,0),fine=0.28,worn=0.37,role="bench")


def form(**raw):
    k = _settings(raw)
    rng = np.random.default_rng(k["seed"])
    W = Work()
    opens, extent = _layout(k)
    h, t, wing = k["height"], k["thick"], k["wing"]
    y0, y1 = -t/2, t/2
    if k["period"]=="bronze":
        # Invented enclosed civic-space depth, not a measured monument.
        y0-=0.55*t
    role, row, stone_w, arched = PERIOD[k["period"]]
    foot_height = min(0.55,h*0.11) if k["period"]=="bronze" else min(1.25,h*0.24) if k["period"]=="iron" else 0.0
    foot_role="foot_bronze" if k["period"]=="bronze" else "foot"
    spans = []
    prev = -extent
    for cx, r, spring, arc in opens:
        spans.append((prev, cx-r))
        prev = cx+r
    spans.append((prev, extent))
    for i, (a, b) in enumerate(spans):
        outer = i in (0, len(spans)-1)
        top = h + (0.65 if outer and k["towers"] else 0)
        ret=tuple(s for s,ok in ((-1,i>0),(1,i<len(spans)-1)) if ok) if k["period"] in ("iron","bronze") else ()
        zones={}
        if k["period"]=="bronze" and outer:
            side=-1 if i==0 else 1
            ret=ret+(side,)
            wing_top=h*0.86
            behind_wing=-t*0.72/2-0.14
            zones[side]=[(y0,behind_wing,0,wing_top-0.025),
                         (y0,y1,wing_top+0.025,top)]
        if foot_height:
            _panel(W, f"portal pier {i} fieldstone base", a,b,y0,y1,0,foot_height,
                   foot_role,0.56,0.91,k,rng,opens,returns=ret,return_zones=zones)
        _panel(W, f"portal pier {i} upper facade", a,b,y0,y1,foot_height,top,
               role,row,stone_w,k,rng,opens,returns=ret,return_zones=zones)
    for i, (cx, r, spring, arc) in enumerate(opens):
        cut = (Pos(cx,(y0+y1)/2,spring)*Rot(90,0,0)*Cylinder(r,y1-y0+0.7) if k["period"]=="bronze" else Pos(cx,0,spring)*Rot(90,0,0)*Cylinder(r,t+0.7)) if arc else None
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
                   foot_role,0.60,1.05,k,rng,returns=(side,) if k["period"] in ("iron","bronze") else ())
        _panel(W,f"wing {side} upper wall",a,b,-thin/2,thin/2,foot_height,h*0.86,
               role,row,stone_w,k,rng,returns=(side,) if k["period"] in ("iron","bronze") else ())
        # Low repeated skyline ornaments only, no functional defense.
        if k["battlements"]:
            for i, x in enumerate(np.linspace(a+0.52,b-0.52,4)):
                q = soft(block(x-0.26,x+0.26,-thin/2,thin/2,h*0.86,h*0.86+0.42),0.047)
                W.solid(f"decorative skyline {side} {i}",q,(0,0,1),fine=0.36,worn=0.30,role=role)
        # Public seating beside the street, separate from service of any
        # gate mechanism, as in the civic-life references.
        r0 = k["passage"]/2
        x0,x1 = sorted((side*(extent+0.27),side*(extent+1.88)))
        if k["period"]!="bronze":
            _seat(W,f"street bench {side}",x0,x1,y1+0.20,y1+0.65,rng if k["period"]=="iron" else None)
        # A small rough paving area beside the central unblocked earth road.
        if k["period"]=="iron":
            # Individual irregular low street stones rather than a
            # rectangular toy-like platform. Keep the central path clear.
            ed=_course_edges(x0-0.08,x1+0.08,5,rng,False,False)
            for j in range(5):
                lo,hi=ed[j]+0.018,ed[j+1]-0.018
                yp=y1+float(rng.uniform(0.75,0.87))
                yq=y1+float(rng.uniform(1.26,1.41))
                pts=_angular_points(lo,hi,yp,yq,rng)
                q=soft(extrude(Polygon(*pts,align=None),amount=float(rng.uniform(0.047,0.085))),0.013)
                W.solid(f"rough street stone {side} {j}",q,(1,0,0),fine=0.30,worn=0.25,role="road")
        elif k["period"]=="bronze":
            # Rounded earth and scattered stones by the approach, an
            # invented scenic foreground, not a reconstructed earthwork.
            # The center remains ordinary earth from the unchanged bench.
            lo,hi=sorted((side*(r0+0.26),side*(r0+2.0)))
            ed=_course_edges(lo,hi,5,rng,True,False)
            for j in range(5):
                a,b=ed[j]+0.025,ed[j+1]-0.025
                yc=y1+float(rng.uniform(0.62,1.32))
                d=float(rng.uniform(0.20,0.38))
                pts=_angular_points(a,b,yc-d/2,yc+d/2,rng,shape=1.35)
                q=soft(extrude(Polygon(*pts,align=None),amount=float(rng.uniform(0.055,0.12))),0.018)
                W.solid(f"scattered approach stone {side} {j}",q,(1,0,0),fine=0.28,worn=0.30,role="road_bronze")
            # Low natural-colored ground margin, not defensive earthwork.
            ma,mb=sorted((side*(r0+1.25),side*(r0+2.7)))
            pts=_angular_points(ma,mb,y1+1.63,y1+2.47,rng,shape=0.75)
            q=soft(extrude(Polygon(*pts,align=None),amount=0.13),0.047)
            W.solid(f"irregular earth margin {side}",q,(1,0,0),fine=0.32,worn=0.35,role="earth_bronze")
        else:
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
                _seat(W,f"bay seat {side} {j}",ba,bb,sy-1.36,sy-0.23,rng if k["period"]=="iron" else None)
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
    margin = 0.055 if k["period"] in ("iron","bronze") else 0.0
    if k["doors"] is not None:
        a=math.radians(90 if k["doors"]=="open" else 48)
        margin=(0.335+(r-0.29)*math.cos(a)) if k["period"] in ("iron","bronze") else (0.22+(r-0.18)*math.cos(a))
    clear = r-margin
    if clear<=0:
        return None
    return dict(min=(-clear,-k["thick"]*(1.05 if k["period"]=="bronze" else 0.5)-k["rooms"]*1.86-0.4,0.0),
                max=(clear,k["thick"]/2+1.6,spring-0.15))


if __name__ == "__main__":
    main("towngate",form,BIG)
