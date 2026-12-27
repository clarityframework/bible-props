"""Metres and Z-up in every placement. Flight and lamp parameters are sampled at 24 fps."""
from pathlib import Path
from math import sin,pi
import json
import numpy as np
from form import ROOT,unit
from parts import part,ground
import view

KEYS=("knead","pour","stitch")
LABELS=dict(knead="石の家でパン生地をこねる",pour="土器から杯に水を注ぐ",stitch="縫い物を横で待つ子ども")
SHOTS={
 "knead":([-1.614,.574,1.478],[0,-.273,1.098],31,0),
 "pour":([-1.736,-.621,1.312],[-.42,-.326,.994],40,3),
 "stitch":([.232,-4.044,1.311],[.267,-1.209,.856],39,2)}
STAND={"knead":[1.18,.35,180],"pour":[1.317,.62,195],"stitch":[-1.293,-1.773,93]}
def pulse(j):
    a=j*(2*pi/120)
    return .57*sin(a*4)+.285*sin(a*9)+.145*sin(a*2)
def breeze(j):
    a=j*(2*pi/120)
    return .53*sin(a*2)+.3*sin(a*3)+.17*sin(a*5)
def lighting(key):
    from copy import deepcopy
    k=SHOTS[key][3]
    light=deepcopy(view.L[k])
    if k==0:
        light[0:2]=[[-.67,-1,.34],[3.73,2.219,1.148]]
        light[2]=[.285,.297,.416]
        light[-1]=.0018
    elif k==2:
        light[0:2]=[[.253,-.913,.39],[2.38,1.383,.712]]
        light[2]=[.443,.459,.576]
        light[4]=[1.016,.762,.549]
        light[3]=[.125,.188,.329]
        light[-1]=.00332
    else:
        light[1]=[.087,.118,.219]
        light[2]=[.178,.213,.312]
        light[5]=1.218
    return light
def make(name="knead"):
    assert name in KEYS
    return part(name)
def write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,default=lambda v:v.tolist(),allow_nan=False)+"\n", encoding='utf8')
def items(key,d,lamps):
    p,aim,lens,k=SHOTS[key]
    camera=dict(eye=p,look=aim,lens=lens)
    light=lighting(key)
    L=dict(sun=unit(np.asarray(light[0])),lamps=lamps)
    data=[dict(name=a['name'],at=np.asarray(a["translation"])[[0,2,1]]*[1,-1,1],
       yaw_deg=float(np.degrees(2*np.arctan2(a['rotation'][1],a['rotation'][3]))),
       scale=np.asarray(a['scale'])[[0,2,1]]) for a in d["nodes"] if "mesh" in a]
    spec=dict(name=key,unit="m",up="Z",items=data,camera=camera,light=dict(**L,solar=light[1],ambient=light[2],zenith=light[3],
               horizon=light[4],exposure=light[5],haze=light[6]),stand=[STAND[key]],height=ground(key,*STAND[key][:2]))
    write(ROOT/(key+'.json'),spec)
    lib=view.lib
    view.bank.clear()
    lib.start()
    view.load(key)
    hour=['day','day','dusk','night'][k]
    card=dict(name=key,kind="place",ja=LABELS[key],words=[key,LABELS[key]],module="layout.py",call=f"make('{key}')",
        size_m=view.extents[key],world="bible",hours=[hour],ground=key+"_ground(x,y) -> z",
        stand=spec["stand"],views=[dict(**camera,hour=hour,says=LABELS[key])],light=L,
        never=["正確な測量図", "家具の背後の通行"],**{"from":"Sources and usage terms in SOURCES.md"})
    write(ROOT/(key+'.part.json'),card)
def knead_ground(x,y):return ground("knead",x,y)
def pour_ground(x,y):return ground("pour",x,y)
def stitch_ground(x,y):return ground("stitch",x,y)
