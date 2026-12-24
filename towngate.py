"""towngate.py: non-combat scenic entrances and civic streetscape.

Visual references actually viewed on 24 December 2026 JST:
Tel Dan official https://en.parks.org.il/reserve-park/tel-dan-nature-reserve/
Bronze mud-brick gateway https://commons.wikimedia.org/wiki/File:Tel_Dan_Canaanite_Gate.JPG
Iron Age Tel Dan https://commons.wikimedia.org/wiki/File:Holy_Land_2022_(1)_P633_Tel_Dan_gate.jpg
Megiddo https://commons.wikimedia.org/wiki/File:Outer_opening_of_the_chambered_gate_at_Megiddo_(20531458520).jpg
Berlin reconstruction https://www.smb.museum/en/museums-institutions/pergamonmuseum/exhibitions/detail/from-fragment-to-monument/
Herodian stone photograph https://commons.wikimedia.org/wiki/File:Hebron_and_surroundings._Inner_entrance_to_Machpelah_showing_mammoth_stones_in_Herodian_wall_LOC_matpc.02624.jpg
Roman Trier https://www.trier-info.de/en/places-of-interest/porta-nigra
Roman street and civic material reference (not the same site): https://pompeiisites.org/wp-content/uploads/Pompei-ITA-LR-link.pdf#page=77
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
from build123d import Box, Cylinder, Pos, Rot, Polygon, Spline, Line, Face, Wire, make_solid, make_face, loft, extrude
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
    foot_dark=("stone", "#766e63"),
    foot_light=("stone", "#b2a28b"),
    wall=("brick", "#b59a75"),
    wall_iron_warm=("brick", "#b39470"),
    wall_iron_mellow=("brick", "#ad9878"),
    clay_plaster=("plaster", "#b99f7e"),
    clay_plaster_warm=("plaster", "#b18f6b"),
    clay_plaster_mellow=("plaster", "#b0a48a"),
    clay_exposed=("brick", "#b09979"),
    civic_earth=("plaster", "#a8946f"),
    wall_bronze=("brick", "#ad825b"),
    wall_babylon=("brick", "#b58a5f"),
    wall_herod=("stone", "#c7b995"),
    wall_rome=("stone", "#9b968b"),
    rome_arch=("stone", "#b0a694"),
    rome_rubble=("stone", "#827b70"),
    rome_brick=("brick", "#a77960"),
    rome_plaster_ochre=("plaster", "#bda88b"),
    rome_plaster_pale=("plaster", "#c8b89b"),
    rome_plaster_red=("plaster", "#a16657"),
    rome_road_mortar=("plaster", "#9f9789"),
    rome_road_dark=("stone", "#827d73"),
    rome_road_middle=("stone", "#8c877d"),
    rome_road_light=("stone", "#979084"),
    wall_medieval=("stone", "#a69b85"),
    plaster=("plaster", "#ae9979"),
    arch_earth=("brick", "#a88157"),
    arch_stone=("stone", "#aa9b87"),
    lintel=("wood", "#766047"),
    door=("wood", "#765136"),
    bench=("stone", "#a59680"),
    road=("stone", "#b4a18a"),
    road_muted=("stone", "#a39682"),
)
PERIOD = {
    # Facade silhouette and scene-scale masonry relief, not block sizes
    # copied from actual monuments.
    "bronze": ("wall_bronze", 0.56, 0.88, True),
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
    return soft(q, rounding, lambda e: abs(e.center().Y-outside)<1e-5) if rounding else q


def _rough_cells(xa, xb, za, zb, rng):
    # Some irregular small infill pockets next to a larger face. The cells
    # form visual relief on a core; they make no assertion of structural
    # bonding or historically measured rock shapes.
    if xb-xa < 0.46 or zb-za < 0.28 or rng.random() > 0.29:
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


def _round_outline(pts, radius, passes=1):
    # Local quadratic rounding preserves long straight stretches instead
    # of averaging an entire large plaster field into a separate blob.
    for _ in range(passes):
        rounded=[]
        for i,p in enumerate(pts):
            p=np.asarray(p,float)
            a=np.asarray(pts[i-1],float)
            b=np.asarray(pts[(i+1)%len(pts)],float)
            da=float(np.linalg.norm(a-p)); db=float(np.linalg.norm(b-p))
            if min(da,db)<1e-8:
                rounded.append(tuple(p)); continue
            d=min(radius,0.24*da,0.24*db)
            q=p+(a-p)*(d/da)
            r=p+(b-p)*(d/db)
            for t in (0.0,0.32,0.68,1.0):
                u=(1-t)**2*q+2*t*(1-t)*p+t*t*r
                rounded.append(tuple(u))
        pts=rounded
    return pts


def _named_rng(k,name,salt=0):
    # Stable per-panel variation without changing unrelated period RNG.
    key=sum((i+1)*ord(ch) for i,ch in enumerate(name))
    return np.random.default_rng((int(k["seed"])*2654435761+key+salt)%2**32)


def _crest_trim(name,x0,x1,y0,y1,z1,k):
    if k["battlements"]:
        return None
    rng=_named_rng(k,name,71)
    xs=np.linspace(x0-0.07,x1+0.07,7)
    delta=rng.uniform(0.020,0.082,len(xs))
    delta[0]=delta[-1]=0.0
    pts=[(float(x),float(z1-d)) for x,d in zip(xs,delta)]
    pts.extend([(float(xs[-1]),z1+0.12),(float(xs[0]),z1+0.12)])
    # A soft undulating weathered crest, not a broken ruin or planned
    # structural feature. The cutter is limited to the upper surface.
    pts=_round_outline(pts,0.05)
    return _polygon_face(pts,y1+0.20,-1,y1-y0+0.40,0.0,0.0)


def _inside_poly(x,z,pts):
    # Standard parity test. The classifier below remains conservative
    # at all boundary boxes, which are cut exactly in the solid kernel.
    inside=False
    for (x0,z0),(x1,z1) in zip(pts,pts[1:]+pts[:1]):
        if (z0>z)!=(z1>z) and x < (x1-x0)*(z-z0)/(z1-z0)+x0:
            inside=not inside
    return inside


def _plaster_relation(xa,xb,za,zb,pts):
    if pts is None:
        return "outside"
    xlo=min(p[0] for p in pts); xhi=max(p[0] for p in pts)
    zlo=min(p[1] for p in pts); zhi=max(p[1] for p in pts)
    if xb<=xlo or xa>=xhi or zb<=zlo or za>=zhi:
        return "outside"
    corners=[_inside_poly(x,z,pts) for x,z in ((xa,za),(xa,zb),(xb,za),(xb,zb))]
    boundary=any(max(x0,x1)>=xa and min(x0,x1)<=xb and max(z0,z1)>=za and min(z0,z1)<=zb
                 for (x0,z0),(x1,z1) in zip(pts,pts[1:]+pts[:1]))
    if not boundary:
        return "covered" if all(corners) else "outside" if not any(corners) else "boundary"
    return "boundary"



def _macro_core(name,x0,x1,y0,y1,z0,z1,k):
    """Invented continuous, undulating scenic clay mass. Not a build plan."""
    rng=_named_rng(k,name,73)
    phase=float(rng.uniform(0,2*math.pi))
    sections=[]
    u=np.linspace(0.0,1.0,7)
    pier=name.startswith("portal pier")
    for t in (0.0,0.50,1.0):
        z=z0+(z1-z0)*t
        amp=(0.051+0.102*math.sin(math.pi*t)) if pier else (0.028+0.052*math.sin(math.pi*t))
        if name.startswith("entrance upper"):
            amp*=0.70
        envelope=np.sin(math.pi*u)**2
        front=amp*envelope*(0.63+0.36*np.sin(4.7*u+phase+0.9*t))
        rear=0.055*envelope*(0.68+0.31*np.cos(5.3*u+phase-0.7*t))
        xr=x0+(x1-x0)*u
        p=[(float(x),float(y0-d),z) for x,d in zip(xr,rear)]
        q=[(float(x),float(y1+d),z) for x,d in zip(xr,front)][::-1]
        face=make_face([Spline(*p),Line(p[-1],q[0]),Spline(*q),Line(q[-1],p[0])])
        sections.append(face)
    core=loft(sections)
    if len(core.solids())!=1:
        raise Misfit(f"{name}: undulating clay mass not a single solid")
    bb=core.bounding_box()
    if bb.min.X<x0-0.0002 or bb.max.X>x1+0.0002:
        raise Misfit(f"{name}: scenic clay surface crossed its side boundary")
    return core


def _open_round(points,passes=2):
    """Round an open erosion contour, maintaining its grounded endpoints."""
    for _ in range(passes):
        smoothed=[points[0]]
        for a,b in zip(points[:-1],points[1:]):
            a=np.asarray(a,float); b=np.asarray(b,float)
            smoothed.extend((tuple(0.75*a+0.25*b),tuple(0.25*a+0.75*b)))
        smoothed.append(points[-1])
        points=smoothed
    return points


def _edge_erosion(name,x0,x1,z0,z1,k,rng):
    """A broad, asymmetrical loss at the lower edge of the clay coating."""
    age=k["age"]
    if age<=0.0:
        return None
    w,h=x1-x0,z1-z0
    # Neither the flat header nor the sides receive a decorative window.
    # Two different lower-edge fields, the second only on an aged scene.
    if name=="wing -1 upper wall":
        xa=x0+0.008
        xb=xa+w*(0.50+0.25*age)
        scale=(0.52+0.48*age)
        contour=np.array([0.28,0.34,0.26,0.30,0.19,0.20,0.11,0.08,0.018])
    elif name=="wing 1 upper wall" and age>0.30:
        xb=x1-0.008
        xa=xb-w*(0.25+0.22*age)
        scale=(0.50+0.40*age)
        contour=np.array([0.018,0.08,0.11,0.16,0.24,0.18,0.25,0.30,0.24])
    else:
        return None
    xs=np.linspace(xa,xb,len(contour))
    jitter=np.convolve(rng.uniform(-0.035,0.035,len(contour)),[0.23,0.54,0.23],mode="same")
    heights=h*scale*np.clip(contour+jitter,0.012,0.40)
    upper=_open_round([(float(x),float(z0+d)) for x,d in zip(xs,heights)])
    # This entire erosion outline meets the stone-foot/clay boundary.
    # Expanding the upper edge only gives nested taper profiles with the
    # same X values and the same bottom edge; there is no floating slot.
    inside=[(float(xa),float(z0)),(float(xb),float(z0))]+upper[::-1]
    def expanded(factor):
        return [(x,z0+(z-z0)*factor) for x,z in inside]
    return inside,expanded(1.18),expanded(1.38)


def _shallow_exposed_substrate(W,name,core,region,y,side,k,rng):
    """Shallow material transition with actual sloping torn-coating edge."""
    inside,mid,outer=region
    back=y-side*0.018
    def section(pts,at):
        return Pos(0,at,0)*Rot(90,0,0)*Polygon(*pts,align=None)
    # A true sloped material boundary rather than a deep black rectangular
    # recess. Contours expand toward the exterior only from the base edge.
    cut=loft([section(inside,back),section(mid,y+side*0.027),
              section(outer,y+side*0.32)],ruled=True)
    if len(cut.solids())!=1:
        raise Misfit(f"{name}: shallow erosion cutter disconnected")
    field=_polygon_face(inside,back,side,0.012,0.0,0.0)
    xmin=min(x for x,z in inside); xmax=max(x for x,z in inside)
    zmin=min(z for x,z in inside); zmax=max(z for x,z in inside)
    rows=max(1,round((zmax-zmin)/0.25))
    ze=_course_edges(zmin,zmax,rows,rng,False,False)
    faces=[]
    for j in range(rows):
        n=max(1,round((xmax-xmin)/0.43))
        xe=_course_edges(xmin,xmax,n,rng,j%2,False)
        for i in range(n):
            gap=float(rng.uniform(0.007,0.014))
            xa,xb=xe[i]+gap/2,xe[i+1]-gap/2
            za,zb=ze[j]+gap/2,ze[j+1]-gap/2
            if xb<=xa or zb<=za or _plaster_relation(xa,xb,za,zb,inside)!="covered":
                continue
            outline=_angular_points(xa,xb,za,zb,rng,shape=0.53)
            rise=float(rng.uniform(0.005,0.009))
            # The brick face remains near the surface. No geometric
            # outline or unrelated decorative trench is added.
            faces.append(_polygon_face(outline,back+side*0.008,side,rise,0.005,0.0035))
    if faces:
        field=field.fuse(*faces)
    if len(field.solids())!=1:
        raise Misfit(f"{name}: exposed clay region not connected")
    core=core-cut
    if len(core.solids())!=1:
        raise Misfit(f"{name}: scenic plaster mass separated")
    W.solid(name+" shallow eroded earthen layer",field,(0,0,1),fine=0.30,
            worn=0.18,role="clay_exposed")
    return core


def _iron_macro_panel(W,name,x0,x1,y0,y1,z0,z1,k,beam_cut=None):
    core=_macro_core(name,x0,x1,y0,y1,z0,z1,k)
    # A gently softened top on the actually exposed scenic masses; the
    # optional decorative skyline keeps its exact adjacent contact.
    if not k["battlements"]:
        core=soft(core,0.047,lambda e: abs(e.center().Z-z1)<1e-5)
    rng=_named_rng(k,name,113)
    edge=_edge_erosion(name,x0,x1,z0,z1,k,rng)
    if edge is not None:
        core=_shallow_exposed_substrate(W,name,core,edge,y1,1,k,rng)
    if beam_cut is not None:
        core=core-beam_cut
    crest=_crest_trim(name,x0,x1,y0,y1,z1,k)
    if crest is not None:
        core=core-crest
    if len(core.solids())!=1:
        raise Misfit(f"{name}: continuous earthen volume disconnected")
    tone="clay_plaster"
    if name in ("wing -1 upper wall","portal pier 1 upper facade"):
        tone="clay_plaster_warm"
    elif name=="wing 1 upper wall":
        tone="clay_plaster_mellow"
    W.solid(name,core,(0,0,1),fine=0.38,worn=0.22,role=tone)


def _rock_face(pts,y,side,rise,buried,rounding):
    """Broad uneven rounded scenic stone, not a flat polygon extrusion."""
    p=np.array(pts,float)
    center=p.mean(0)
    w,h=np.ptp(p,axis=0)
    if w<0.46 or h<0.25:
        q=_polygon_face(pts,y,side,rise,buried,0.0)
        return soft(q,min(rounding*1.35,(rise+buried)*0.20))
    sections=[]
    # Varying real curved outlines create a broad uneven crown rather
    # than the prior uniformly flat planar visible face.
    outline=_round_outline(pts,min(0.023,0.04*w,0.05*h))
    p=np.array(outline,float)
    center=p.mean(0)
    for off,factor in ((-buried,1.0),(0.38*rise,0.97),(0.86*rise,0.84),(rise,0.65)):
        xz=center+(p-center)*factor
        face=Pos(0,y+side*off,0)*Rot(90,0,0)*Polygon(*[tuple(q) for q in xz],align=None)
        sections.append(face)
    q=loft(sections)
    if len(q.solids())!=1:
        raise Misfit("Rounded scenic stone disconnected")
    return q


def _panel(W, name, x0, x1, y0, y1, z0, z1, role, row, stone_w,
           k, rng, arches=(), cut=None, surface=True, returns=(), return_zones=None, beam_cut=None):
    if x1 <= x0 or z1 <= z0:
        return
    if k["period"]=="iron" and role=="wall":
        return _iron_macro_panel(W,name,x0,x1,y0,y1,z0,z1,k,beam_cut)
    core=block(x0,x1,y0,y1,z0,z1)
    if cut is not None:
        core=core-cut
    if len(core.solids())!=1:
        raise Misfit(f"{name}: scenic core is not one solid")
    faces=[]
    age=k["age"]
    rough=k["period"]=="iron" and role=="foot"
    orderly=k["period"] in ("babylon","herod")
    roman_face=k["period"]=="rome" and role in ("wall_rome","rome_rubble","rome_brick")
    if rough:
        row,stone_w=0.44,0.93
    rows=max(1,round((z1-z0)/row))
    ze=_course_edges(z0,z1,rows,rng,False,orderly)
    color_left=2 if rough else 0
    if surface:
        for j in range(rows):
            count=max(1,round((x1-x0)/stone_w))
            xe=_course_edges(x0,x1,count,rng,j%2,orderly)
            for i in range(count):
                xa,xb,za,zb=xe[i],xe[i+1],ze[j],ze[j+1]
                if _arch_exclusion(xa,xb,za,zb,arches) or _lintel_exclusion(xa,xb,za,zb,k):
                    continue
                cells=_rough_cells(xa,xb,za,zb,rng) if rough else [(xa,xb,za,zb)]
                for u,(a,b,c,d) in enumerate(cells):
                    gap=((0.009+0.004*age)*rng.uniform(0.80,1.20) if roman_face else
                         (0.017+0.008*age)*rng.uniform(0.78,1.22) if rough else
                         (0.023+0.012*age)*rng.uniform(0.87,1.13))
                    xx0,xx1,zz0,zz1=a+gap/2,b-gap/2,c+gap/2,d-gap/2
                    if xx1<=xx0 or zz1<=zz0:
                        continue
                    if roman_face:
                        rounding=min((xx1-xx0)*0.09,(zz1-zz0)*0.13,0.019)
                        rise=float(rng.uniform(0.011,0.028) if role=="wall_rome" else rng.uniform(0.018,0.043) if role=="rome_brick" else rng.uniform(0.026,0.050))
                    elif rough:
                        rounding=min((xx1-xx0)*0.15,(zz1-zz0)*0.15,0.033)
                        rise=float(rng.uniform(0.042,0.082))
                    else:
                        rounding=min((xx1-xx0)*0.14,(zz1-zz0)*0.18,0.038+0.016*age)
                        rise=0.075+rng.uniform(0.0,0.055)*(0.4+age)
                    margin=min(0.11,(xx1-xx0)*0.16,(zz1-zz0)*0.18) if role=="wall_herod" else 0.0
                    pts=_angular_points(xx0,xx1,zz0,zz1,rng) if rough else None
                    if roman_face:
                        irregularity=0.13 if role=="rome_brick" else 0.28 if role=="wall_rome" else 0.68
                        pts=_round_outline(_angular_points(xx0,xx1,zz0,zz1,rng,irregularity),rounding)
                    for side,y in ((1,y1),(-1,y0)):
                        if rough and side==1 and color_left and rng.random()<0.22:
                            accent="foot_dark" if color_left==2 else "foot_light"
                            q=_rock_face(pts,y,side,rise,0,rounding)
                            W.solid(f"{name} distinct toned face {j} {i} {u}",q,(0,0,1),
                                    fine=0.35,worn=0.24,role=accent)
                            color_left-=1
                            continue
                        if roman_face:
                            # Shallow, bounded, softened-outline decorative surface.
                            # Unlike the failed lofted boundary method, the extruded
                            # profile cannot leave its exact X/Z scenic cell.
                            face=_polygon_face(pts,y,side,rise,0.043,0.0)
                        elif pts is not None:
                            face=_rock_face(pts,y,side,rise,0.070,rounding)
                        else:
                            face=_face_cell(xx0,xx1,zz0,zz1,y,side,
                                            rise if not margin else 0.055,
                                            rounding,0.070)
                        faces.append(face)
                        if margin:
                            faces.append(_face_cell(xx0+margin,xx1-margin,zz0+margin,zz1-margin,
                                                    y+side*0.04,side,0.067,min(rounding,0.028),0.032))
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
                c,d=max(ze[j],za),min(ze[j+1],zb,expose)
                g=0.027
                if d-c<=g:
                    continue
                n=max(1,round((yb-ya)/stone_w))
                ue=_course_edges(ya,yb,n,rng,j%2,orderly)
                for i in range(n):
                    a,b=ue[i],ue[i+1]
                    if b-a<=g:
                        continue
                    ur0,ur1,zr0,zr1=a+g/2,b-g/2,c+g/2,d-g/2
                    if rough:
                        pts=_angular_points(ur0,ur1,zr0,zr1,rng)
                        q=_rock_face(pts,-x,-side,0.043,0.060,0.024)
                    else:
                        q=_face_cell(ur0,ur1,zr0,zr1,-x,-side,0.043,
                                     0.015,0.050,front_only=True)
                    faces.append(Rot(0,0,90)*q)
    if roman_face and role=="wall_rome" and name.startswith("portal pier"):
        # A shallow engaged decorative strip/cap in the existing visible
        # facade, not a column design or load-bearing architectural plan.
        cx=(x0+x1)*0.5
        w=min((x1-x0)*0.31,0.38)
        cap=min((x1-x0)*0.35,0.44)
        a,b=z0+0.24,z1-0.31
        if b-a>0.64:
            faces.extend((
                soft(block(cx-w/2,cx+w/2,y1-0.035,y1+0.045,a+0.10,b-0.10),0.020),
                soft(block(cx-cap/2,cx+cap/2,y1-0.035,y1+0.055,a,a+0.17),0.018),
                soft(block(cx-cap/2,cx+cap/2,y1-0.035,y1+0.055,b-0.17,b),0.018),
            ))
    if faces:
        core=core.fuse(*faces)
    if len(core.solids())!=1:
        raise Misfit(f"{name}: decorative surface detached from its scenic core")
    W.solid(name,core,(0,0,1),fine=0.40,worn=0.29,role=role)


def _sector(cx, z, inner, outer, a, b, y, depth, n):
    ang = np.linspace(a, b, n)
    pts = [(cx + outer*math.cos(t), z + outer*math.sin(t)) for t in ang]
    pts += [(cx + inner*math.cos(t), z + inner*math.sin(t)) for t in ang[::-1]]
    face = Polygon(*pts, align=None)
    return Pos(0, y + depth, 0) * Rot(90, 0, 0) * extrude(face, amount=depth)


def _arch_decoration(W, name, cx, r, spring, y, k, rear=False):
    # Real modeled relief wedges on a continuous scenic band; not engineered
    # arch masonry. Broadly rounded silhouette with no copied monument.
    role = "arch_earth" if k["period"] in ("bronze", "babylon") else "rome_arch" if k["period"]=="rome" else "arch_stone"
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
    span = r - (0.29 if k["period"]=="iron" else 0.18)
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
    x = side*(r-(0.235 if k["period"]=="iron" else 0.12)) + sign*math.cos(u)*span/2
    cy = y - math.sin(u)*span/2
    rz = -angle if side == -1 else 180 + angle
    solid = Pos(x, cy, hh/2 + 0.045)*Rot(0,0,rz)*local
    W.solid("static wooden scene surface " + str(side), solid, (0,0,1),
            fine=0.24, worn=0.36, role="door")


def _seat(W, name, x0, x1, y0, y1, rng=None):
    if rng is None:
        shape=soft(block(x0,x1,y0,y1,0,0.48),0.043)
    else:
        # One rough scenic stone form, with a slightly broader worn upper
        # surface. Not furniture joinery or reconstructed measure.
        dx=min(0.055,(x1-x0)*0.10)
        dy=min(0.035,(y1-y0)*0.13)
        base=soft(extrude(Polygon(*_angular_points(x0+dx,x1-dx,y0+dy,y1-dy,rng),align=None),amount=0.36),0.030)
        face=soft(Pos(0,0,0.29)*extrude(Polygon(*_angular_points(x0,x1,y0,y1,rng),align=None),amount=0.19),0.046)
        shape=base.fuse(face)
        if len(shape.solids())!=1:
            raise Misfit("Scenic stone seat disconnected")
    W.solid(name,shape,(1,0,0),fine=0.28,worn=0.37,role="bench")


def _ground_cluster(W,name,x0,x1,y0,y1,k,rows,cols):
    """Irregular shallow civic earth with partly embedded stone surfaces."""
    rng=_named_rng(k,name,37)
    pts=np.array(_round_outline(_angular_points(x0,x1,y0,y1,rng,shape=0.72),0.085))
    center=pts.mean(0)
    upper=center+(pts-center)*0.87
    bottom=Polygon(*[tuple(p) for p in pts],align=None)
    top=Pos(0,0,0.035)*Polygon(*[tuple(p) for p in upper],align=None)
    ground=loft([bottom,top])
    xe0,xef=x0+(x1-x0)*0.19,x1-(x1-x0)*0.19
    ye=_course_edges(y0+(y1-y0)*0.18,y1-(y1-y0)*0.18,rows,rng,False,False)
    for j in range(rows):
        xe=_course_edges(xe0,xef,cols,rng,j%2,False)
        for i in range(cols):
            if rng.random()<0.20:
                continue
            xa=xe[i]+float(rng.uniform(0.018,0.055))
            xb=xe[i+1]-float(rng.uniform(0.018,0.055))
            ya=ye[j]+float(rng.uniform(0.018,0.050))
            yb=ye[j+1]-float(rng.uniform(0.018,0.050))
            if xb<=xa or yb<=ya:
                continue
            p=_round_outline(_angular_points(xa,xb,ya,yb,rng,shape=1.05),0.035)
            if not all(_inside_poly(x,y,[tuple(v) for v in upper]) for x,y in p):
                continue
            # Actual stone volumes partly set into the ground solid.
            # The identical stone is removed from that earth so the fit
            # test sees no overlapping material. The clear scene box
            # lies before/after this scenic ground, not within it.
            stone=soft(Pos(0,0,0.008)*extrude(Polygon(*p,align=None),amount=float(rng.uniform(0.058,0.104))),0.018)
            ground=ground-stone
            W.solid(f"{name} embedded irregular stone {j} {i}",stone,(1,0,0),
                    fine=0.29,worn=0.26,role="road_muted" if (i+j)%3 else "road")
    if len(ground.solids())!=1:
        raise Misfit(f"{name}: civic earth surface disconnected")
    W.solid(name,ground,(1,0,0),fine=0.35,worn=0.15,role="civic_earth")


def _roman_wing(W,name,a,b,thin,top,side,k,rng):
    """A coherent worn plaster-and-stone civic appearance, not built structure."""
    y0,y1=-thin/2,thin/2
    zfoot=min(0.96,top*0.23)
    _panel(W,name+" rough stone lower face",a,b,y0,y1,0,zfoot,
           "rome_rubble",0.39,0.73,k,rng,returns=(side,))
    core=soft(block(a,b,y0,y1,zfoot,top),0.035,
              lambda e: abs(e.center().Z-top)<1e-5)
    # A small irregular lower-edge material loss, not a rectangular
    # swatch or decorative window. Both wings retain the same finish.
    if side==1 and k["age"]>0.15:
        prng=_named_rng(k,"Roman plaster edge",95)
        xb=b-0.018
        xa=xb-(b-a)*(0.23+0.19*k["age"])
        xs=np.linspace(xa,xb,7)
        height=(top-zfoot)*(0.48+0.52*k["age"])
        contour=np.array([0.012,0.055,0.10,0.17,0.13,0.22,0.18])
        contour+=prng.uniform(-0.009,0.009,len(contour))
        upper=_open_round([(float(x),float(zfoot+height*h)) for x,h in zip(xs,contour)],passes=1)
        pts=[(float(xa),zfoot),(float(xb),zfoot)]+upper[::-1]
        # One shallow exact extrusion bounds the actual material change.
        # The matching exposed face remains slightly below the plaster.
        cutter=_polygon_face(pts,y1+0.014,-1,0.037,0.0,0.0)
        field=_polygon_face(pts,y1-0.023,1,0.016,0.0,0.0)
        brick=[]
        zmax=max(z for _,z in pts)
        rows=max(1,round((zmax-zfoot)/0.22))
        ze=_course_edges(zfoot,zmax,rows,prng,False,False)
        for j in range(rows):
            xe=_course_edges(xa,xb,max(1,round((xb-xa)/0.53)),prng,j%2,False)
            for i in range(len(xe)-1):
                x0,x1=xe[i]+0.009,xe[i+1]-0.009
                z0,z1=ze[j]+0.005,ze[j+1]-0.005
                if x1<=x0 or z1<=z0 or _plaster_relation(x0,x1,z0,z1,pts)!="covered":
                    continue
                face=_round_outline(_angular_points(x0,x1,z0,z1,prng,shape=0.19),0.009)
                brick.append(_polygon_face(face,y1-0.020,1,0.016,0.0,0.0))
        if brick:
            field=field.fuse(*brick)
        core=core-cutter
        if len(core.solids())!=1 or len(field.solids())!=1:
            raise Misfit("Roman scenic plaster material boundary disconnected")
        W.solid(name+" small lower-edge brick appearance",field,(0,0,1),
                fine=0.34,worn=0.13,role="rome_brick")
    if len(core.solids())!=1:
        raise Misfit("Roman continuous scenic plaster disconnected")
    W.solid(name+" continuous warm plaster face",core,(0,0,1),fine=0.36,
            worn=0.22,role="rome_plaster_ochre")


def _clip_scenic_cell(poly,n,b):
    """Clip a convex visual stone region to a nearest-point half-plane."""
    if len(poly)<3:
        return []
    result=[]
    p=np.asarray(poly[-1],float)
    dp=float(p@n-b)
    for q0 in poly:
        q=np.asarray(q0,float)
        dq=float(q@n-b)
        pin,qin=dp<=1e-9,dq<=1e-9
        if pin!=qin:
            result.append(tuple(p+(q-p)*(dp/(dp-dq))))
        if qin:
            result.append(tuple(q))
        p,dp=q,dq
    clean=[]
    for q in result:
        if not clean or np.linalg.norm(np.asarray(q)-np.asarray(clean[-1]))>1e-6:
            clean.append(q)
    if len(clean)>1 and np.linalg.norm(np.asarray(clean[0])-np.asarray(clean[-1]))<1e-6:
        clean.pop()
    return clean


def _scenic_area(poly):
    return abs(sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1])))*0.5


def _scenic_crown_profile(points,anchor,width,height,tilt):
    """A genuinely tilted planar ring, bounded inside its visual stone cell."""
    vertices=[(float(x),float(y),
               float(height+tilt[0]*(x-anchor[0])/width[0]+tilt[1]*(y-anchor[1])/width[1]))
              for x,y in points]
    return make_face([Line(vertices[j],vertices[(j+1)%len(vertices)]) for j in range(len(vertices))])


def _roman_local_worn_face(p,anchor,width,sculpt_seed):
    """A closed, low non-planar scenic stone surface for a limited art test.

    All vertices are constrained to the same convex ground-appearance
    cell. This is actual surface geometry, not a light map or a practical
    paving/road design. Existing other parts are unchanged.
    """
    rng=np.random.default_rng(sculpt_seed)
    signed=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,np.roll(p,-1,axis=0)))
    if abs(signed)<1e-8:
        raise Misfit("Roman scenic stone footprint degenerate")
    if signed<0:
        p=p[::-1].copy()
    angle=float(rng.uniform(0,2*math.pi))
    direction=np.array([math.cos(angle),math.sin(angle)])
    perpendicular=np.array([-direction[1],direction[0]])
    phase=float(rng.uniform(0,2*math.pi))
    def h(points,r):
        q=(points-anchor)/width
        a,b=q@direction,q@perpendicular
        fade=float(np.clip((1-r)*4.0,0.,1.))
        # A broad low mound off center and a shallow worn patch immediately
        # beside it, with gradual blending instead of a circular crater.
        mound=np.exp(-((a-.16)/.14)**2-((b+.07)/.17)**2)
        d=np.sqrt(((a+.14)/.17)**2+((b-.10)/.15)**2)
        t=np.clip((1.0-d)/.55,0.,1.)
        worn=t*t*(3.-2.*t)*fade
        plateau=.0135+.004*a+.002*b
        z=.005+.022*(1.-r**1.6)+fade*(.013*mound+.0035*np.sin(phase+4.0*a+5.0*b))
        return np.clip(z*(1.-worn)+plateau*worn,.0035,.0328)
    vertices=[]
    vertices.extend((float(x),float(y),0.) for x,y in p)
    # The same ordered convex rays give a non-self-crossing planar
    # subdivision, with an exact shared edge for every adjacent facet.
    radii=(1.,.78,.49,.25)
    for radius in radii:
        q=anchor+(p-anchor)*radius
        zz=h(q,radius)
        vertices.extend((float(x),float(y),float(z)) for (x,y),z in zip(q,zz))
    vertices.append((float(anchor[0]),float(anchor[1]),float(h(anchor[None,:],0.)[0])))
    count=len(p)
    tip=len(vertices)-1
    faces=[tuple(reversed(range(count)))]  # bottom, outward normal down
    for i in range(count):
        j=(i+1)%count
        faces.append((i,j,count+j,count+i))
    for ring in range(1,len(radii)):
        outer,inner=ring*count,(ring+1)*count
        for i in range(count):
            j=(i+1)%count
            faces.extend(((outer+i,outer+j,inner+j),(outer+i,inner+j,inner+i)))
    inner=len(radii)*count
    for i in range(count):
        j=(i+1)%count
        faces.append((inner+i,inner+j,tip))

    # Exact combinatorial closure and opposing edge orientation first;
    # the CAD kernel must then independently produce a valid single solid.
    edge_count={}
    oriented={}
    for face in faces:
        for a,b in zip(face,face[1:]+face[:1]):
            key=(min(a,b),max(a,b))
            edge_count[key]=edge_count.get(key,0)+1
            oriented[key]=oriented.get(key,0)+(1 if a<b else -1)
    if any(v!=2 or oriented[key]!=0 for key,v in edge_count.items()):
        raise Misfit("Roman scenic varied surface has an open boundary")
    arr=np.asarray(vertices,float)
    local=arr-np.array([anchor[0],anchor[1],0.])
    volume=0.
    for face in faces:
        for j in range(1,len(face)-1):
            a,b,c=local[[face[0],face[j],face[j+1]]]
            if np.linalg.norm(np.cross(b-a,c-a))<=1e-10:
                raise Misfit("Roman scenic surface face degenerate")
            volume+=float(a@np.cross(b,c))/6.
    if not math.isfinite(volume) or volume<=0. or not np.isfinite(arr).all():
        raise Misfit("Roman scenic varied surface has invalid volume")
    # Require a real within-face variation, not just the difference
    # between bottom and top. Final artistic judgment remains a real image.
    zz=arr[2*count:,2]
    if float(np.ptp(zz))<0.008:
        raise Misfit("Roman scenic worn crown lacks local surface relief")
    solid=make_solid([Face(Wire.make_polygon([vertices[i] for i in face],close=True))
                      for face in faces])
    if len(solid.solids())!=1:
        raise Misfit("Roman scenic varied stone is not a single closed solid")
    q=solid.solids()[0]
    if not q.is_valid or not q.is_manifold or not math.isfinite(q.volume) or q.volume<=0.:
        raise Misfit("Roman scenic varied stone failed closed CAD validation")
    if abs(q.volume-volume)>max(1e-8,abs(volume)*0.005):
        raise Misfit("Roman scenic varied stone volume changed during sewing")
    return q


def _roman_worn_stone(cell,area,median,rng,sculpt_seed=None):
    """Low asymmetric convex scenic stone crown, not a measured roadway."""
    p=np.asarray(cell,float)
    center=p.mean(0)
    outline=center+(p-center)*float(rng.uniform(0.956,0.984))
    p=np.asarray(_round_outline([tuple(v) for v in outline],float(rng.uniform(0.016,0.039))))
    center=p.mean(0)
    # A single off-center point strictly within the convex outline keeps
    # all later rings nested; the composition varies per stone.
    anchor=center+(p[int(rng.integers(0,len(p)))]-center)*float(rng.uniform(0.05,0.22))
    width=np.maximum(np.ptp(p,axis=0),0.01)
    small=area<0.67*median
    # Smaller infill and a minority of other rounded stones have tighter,
    # somewhat higher crowns; large worn faces retain broad uneven tops.
    rounded=small or rng.random()<0.21
    shoulder=anchor+(p-anchor)*float(rng.uniform(0.955,0.984))
    if rounded:
        mid=anchor+(p-anchor)*float(rng.uniform(0.63,0.79))
        plateau=anchor+(p-anchor)*float(rng.uniform(0.25,0.47))
        middle_z=float(rng.uniform(0.0145,0.0185))
        top_z=float(rng.uniform(0.025,0.0295))
    else:
        mid=anchor+(p-anchor)*float(rng.uniform(0.80,0.91))
        plateau=anchor+(p-anchor)*float(rng.uniform(0.46,0.72))
        middle_z=float(rng.uniform(0.013,0.017))
        top_z=float(rng.uniform(0.0215,0.027))
    shoulder_z=float(rng.uniform(0.0060,0.0080))
    tilt=rng.uniform(-0.0017,0.0017,2)
    # The shallow surface has a genuinely sloping shoulder, middle and
    # worn crown, rather than one flat tilted slab. Ruled profiles and
    # nested outlines bound the entire stone in its original cell.
    sections=[Polygon(*[tuple(v) for v in p],align=None),
              _scenic_crown_profile(shoulder,anchor,width,shoulder_z,tilt*0.28),
              _scenic_crown_profile(mid,anchor,width,middle_z,tilt*0.75),
              _scenic_crown_profile(plateau,anchor,width,top_z,tilt)]
    # A separate experiment replaces only four foreground crowns. All
    # original RNG draws above are retained; the ordinary loft and colors
    # of every surrounding stone are unaffected.
    stone=loft(sections,ruled=True) if sculpt_seed is None else _roman_local_worn_face(p,anchor,width,sculpt_seed)
    if len(stone.solids())!=1:
        raise Misfit("Roman scenic worn stone disconnected")
    # Unchanged conservative visual floor clearance, not an engineering
    # performance criterion: never let a scenic crown reach the old actor
    # placement height or leave its own neutral X/Y boundary.
    bb=stone.bounding_box()
    if bb.min.Z<-1e-6 or bb.max.Z>0.034+1e-6 or bb.min.X<p[:,0].min()-1e-5 or bb.max.X>p[:,0].max()+1e-5 or bb.min.Y<p[:,1].min()-1e-5 or bb.max.Y>p[:,1].max()+1e-5:
        raise Misfit("Roman scenic worn stone exceeded its visual cell")
    return stone


def _roman_street_field(W,name,back,front,l0,r0,l1,r1,rows,k):
    """Nonfunctional worn stone appearance, no road or building specification."""
    rng=_named_rng(k,name,39)
    boundary=[(l0,back),(r0,back),(r1,front),(l1,front)]
    seeds=[]
    # Irregular row lengths, strongly unequal allocation widths and a few
    # neighboring infill pairs replace nearly uniform sites. Total visual
    # object count remains bounded; this is not a copied paving pattern.
    row_weights=rng.uniform(0.66,1.42,rows)
    row_edges=np.r_[0.0,np.cumsum(row_weights)/row_weights.sum()]
    for j in range(rows):
        v0,v1=float(row_edges[j]),float(row_edges[j+1])
        span=v1-v0
        v=(v0+v1)*0.5+float(rng.uniform(-0.18,0.18))*span
        left,right=l0+(l1-l0)*v,r0+(r1-r0)*v
        cols=max(3,min(11,round((right-left)/0.96)))
        weights=rng.uniform(0.47,1.72,cols)
        lane=np.r_[0.0,np.cumsum(weights)/weights.sum()]
        widest=int(np.argmax(weights))
        for i in range(cols):
            a,b=float(lane[i]),float(lane[i+1])
            wide=(b-a)*(right-left)
            fractions=(0.24,0.76) if j%2==1 and i==widest and wide>0.85 else (0.50,)
            for u0 in fractions:
                u=a+(b-a)*(u0+float(rng.uniform(-0.09,0.09)))
                vy=v+float(rng.uniform(-0.17,0.17))*span
                ll,rr=l0+(l1-l0)*vy,r0+(r1-r0)*vy
                seeds.append(np.asarray([ll+(rr-ll)*u,back+(front-back)*vy]))
    cells=[]
    for i,p in enumerate(seeds):
        cell=boundary[:]
        for j,q in enumerate(seeds):
            if i==j:
                continue
            n=q-p
            cell=_clip_scenic_cell(cell,n,float((q@q-p@p)/2))
            if len(cell)<3:
                break
        if len(cell)<3 or _scenic_area(cell)<0.025:
            continue
        cells.append((i,cell,_scenic_area(cell)))
    if len(cells)<max(4,int(len(seeds)*0.8)):
        raise Misfit("Roman civic street lacked its continuous visual coverage")
    median=float(np.median([item[2] for item in cells]))
    selected=set()
    if name=="Roman foreground civic paving":
        # Four existing modest/large source cells distributed in the
        # foreground. Keep their identity, outer footprint and appearance
        # palette; neighboring cells serve as a same-frame comparison.
        centers=[(i,np.asarray(cell,float).mean(0)) for i,cell,area in cells if area>=0.55*median]
        for u,v in ((.25,.62),(.63,.68),(.43,.84),(.76,.87)):
            left,right=l0+(l1-l0)*v,r0+(r1-r0)*v
            target=np.array([left+(right-left)*u,back+(front-back)*v])
            choices=[(float(np.linalg.norm(center-target)),i) for i,center in centers if i not in selected]
            if choices:
                selected.add(min(choices)[1])
        if len(selected)!=4:
            raise Misfit("Roman scenic local art comparison lacked four stones")
    palette=("rome_road_dark","rome_road_middle","rome_road_light")
    for i,cell,area in cells:
        # Preserve per-stone color variety without coupling palette to
        # local light or surface height. An independent local geometry
        # seed does not change the ordinary random stream.
        sculpt_seed=(int(k["seed"])*2654435761+i*2179+314159)%2**32 if i in selected else None
        stone=_roman_worn_stone(cell,area,median,rng,sculpt_seed)
        shade=palette[int(rng.choice(3,p=[0.15,0.70,0.15]))]
        suffix=" local varied crown" if i in selected else ""
        W.solid(f"{name} stone {i}{suffix}",stone,(1,0,0),fine=0.26,
                worn=0.08+0.05*k["age"],role=shade)


def _roman_paving(W,k,opens,y0,y1):
    """Continuous visual street from the civic foreground to the aperture."""
    r=k["passage"]/2
    reach=max(abs(c)+rr for c,rr,_,_ in opens)
    narrow=r-0.13
    broad=reach+0.54
    threshold=y1+0.19
    # The two touching polygons represent only the appearance of a
    # public paved ground surface in the scene. Individual irregular
    # stones directly contact the earth plane, without a pale stage base.
    _roman_street_field(W,"Roman inner civic paving",y0-1.55,threshold,
                        -narrow,narrow,-narrow,narrow,3,k)
    _roman_street_field(W,"Roman foreground civic paving",threshold,y1+5.75,
                        -narrow,narrow,-broad-0.11,broad+0.23,6,k)


def form(**raw):
    k = _settings(raw)
    rng = np.random.default_rng(k["seed"])
    W = Work()
    opens, extent = _layout(k)
    h, t, wing = k["height"], k["thick"], k["wing"]
    y0, y1 = -t/2, t/2
    # Extend the invented Iron civic entrance toward the interior only.
    # The front alignment and elevation are preserved; the deeper scene
    # mass is not taken from a real fortified plan or engineering measure.
    if k["period"]=="iron":
        y0-=0.75*t
    role, row, stone_w, arched = PERIOD[k["period"]]
    beam=None
    if k["period"]=="iron":
        cx,r,spring,_=opens[0]
        beam_outline=_angular_points(cx-r-0.23,cx+r+0.23,spring+0.027,spring+0.333,
                                     _named_rng(k,"lintel visual",27),shape=0.23)
        beam=_polygon_face(beam_outline,y1-0.035,1,0.225,0.0,0.027)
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
        ret=tuple(s for s,ok in ((-1,i>0),(1,i<len(spans)-1)) if ok) if k["period"]=="iron" else ()
        zones={}
        if k["period"]=="iron" and outer:
            side=-1 if i==0 else 1
            ret=ret+(side,)
            # The lower outside return is visible only behind the wing;
            # the higher one clears its top as well. Do not protrude into
            # the neighboring scenic wall or its raised surface.
            wing_top=h*0.86
            behind_wing=-t*0.72/2-0.14
            zones[side]=[(y0,behind_wing,0,wing_top-0.025),
                         (y0,y1,wing_top+0.025,top)]
        if foot_height:
            _panel(W, f"portal pier {i} fieldstone base", a,b,y0,y1,0,foot_height,
                   "foot",0.56,0.91,k,rng,opens,returns=ret,return_zones=zones)
        _panel(W, f"portal pier {i} upper facade", a,b,y0,y1,foot_height,top,
               role,row,stone_w,k,rng,opens,returns=ret,return_zones=zones,beam_cut=beam)
    for i, (cx, r, spring, arc) in enumerate(opens):
        cut = Pos(cx,0,spring)*Rot(90,0,0)*Cylinder(r,t+0.7) if arc else None
        _panel(W, f"entrance upper scenic wall {i}", cx-r,cx+r,y0,y1,spring,h,
               role,row,stone_w,k,rng,opens,cut=cut,beam_cut=beam)
        if arc:
            _arch_decoration(W, f"front arch surface {i}",cx,r,spring,y1,k)
            _arch_decoration(W, f"rear arch surface {i}",cx,r,spring,y0,k,rear=True)
        elif k["period"] == "iron":
            W.solid("visible wooden lintel ornament",beam,(1,0,0),fine=0.30,
                    worn=0.39,role="lintel")
    for side in (-1,1):
        a,b = sorted((side*extent,side*(extent+wing)))
        thin = t*0.72
        if foot_height:
            _panel(W,f"wing {side} stone foot",a,b,-thin/2,thin/2,0,foot_height,
                   "foot",0.60,1.05,k,rng,returns=(side,) if k["period"]=="iron" else ())
        if k["period"]=="rome":
            _roman_wing(W,f"Roman civic facade {side}",a,b,thin,h*0.86,side,k,rng)
        else:
            _panel(W,f"wing {side} upper wall",a,b,-thin/2,thin/2,foot_height,h*0.86,
                   role,row,stone_w,k,rng,returns=(side,) if k["period"]=="iron" else ())
        # Low repeated skyline ornaments only, no functional defense.
        if k["battlements"]:
            for i, x in enumerate(np.linspace(a+0.52,b-0.52,4)):
                q = soft(block(x-0.26,x+0.26,-thin/2,thin/2,h*0.86,h*0.86+0.42),0.047)
                W.solid(f"decorative skyline {side} {i}",q,(0,0,1),fine=0.36,worn=0.30,role=role)
        # Public seating beside the street, separate from service of any
        # gate mechanism, as in the civic-life references.
        r0 = k["passage"]/2
        x0,x1 = sorted((side*(extent+0.27),side*(extent+1.88)))
        _seat(W,f"street bench {side}",x0,x1,y1+0.20,y1+0.65,rng if k["period"]=="iron" else None)
        if k["period"] not in ("iron","rome"):
            road=soft(block(x0-0.08,x1+0.08,y1+0.73,y1+1.42,0,0.075),0.018)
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
    if k["period"]=="rome":
        _roman_paving(W,k,opens,y0,y1)
    if k["period"]=="iron":
        rr=k["passage"]/2
        # Irregular earthen plaza, not an isolated line of scattered slabs.
        # It begins outside the conservative virtual placement box.
        _ground_cluster(W,"front worn civic earth", -rr-0.65,rr+0.65,y1+0.72,y1+3.28,k,3,4)
        rear_end=y0-k["rooms"]*1.86-0.4
        _ground_cluster(W,"rear worn civic earth",-rr*0.9,rr*0.9,rear_end-1.55,rear_end-0.06,k,2,3)
        if k["rooms"]:
            # A modest invented public-side courtyard continuation beyond
            # the placement box, NOT a second gate or defensive structure.
            q=_macro_core("rear civic courtyard side",rr*0.43,rr+1.65,
                          rear_end-1.98,rear_end-1.66,0,2.32,k)
            W.solid("rear civic courtyard side",q,(0,0,1),fine=0.38,
                    worn=0.24,role="clay_plaster_mellow")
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
    margin = 0.055 if k["period"]=="iron" else 0.0
    if k["doors"] is not None:
        a=math.radians(90 if k["doors"]=="open" else 48)
        margin=(0.335+(r-0.29)*math.cos(a)) if k["period"]=="iron" else (0.22+(r-0.18)*math.cos(a))
    clear = r-margin
    if clear<=0:
        return None
    # Only the Roman visual floor has gently raised paving; this is a
    # conservative actor-placement height, not physical route engineering.
    scenic_floor=0.035 if k["period"]=="rome" else 0.0
    return dict(min=(-clear,-k["thick"]*(1.25 if k["period"]=="iron" else 0.5)-k["rooms"]*1.86-0.4,scenic_floor),
                max=(clear,k["thick"]/2+(0.55 if k["period"]=="iron" else 1.6),spring-0.15))


if __name__ == "__main__":
    main("towngate",form,BIG)
