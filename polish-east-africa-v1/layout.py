"""Metres and Z-up in every placement. Flight and lamp parameters are sampled at 24 fps."""
from pathlib import Path
from math import sin,pi
import json
import numpy as np
from form import ROOT,unit
from parts import part,ground
import view

KEYS=("cross","oasis","white")
LABELS=dict(cross="岩をくりぬいた十字堂の朝",oasis="東の土壁の門と旅の修道士",white="白い長衣と灯の列")
SHOTS={
 "cross":([13.93,-23.807,27.953],[0,-1.706,7.689],27,0),
 "oasis":([2.631,-24.763,2.384],[-.19,16.36,4.972],31,2),
 "white":([2.333,-30.338544,1.919],[0,-13.788544,3.849],22,3)}
STAND={"cross":[1.23,-8.23,90],"oasis":[0,-6.78,90],"white":[-.42,-30.788544,90]}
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
        light[0:2]=[[-.932,-.427,.39],[3.73,2.219,1.148]]
        light[2]=[.474,.431,.546]
        light[-1]=.0018
    elif k==2:
        light[0:2]=[[-.871,-.776,.366],[3.72,1.758,.547]]
        light[2]=[.536,.537,.685]
        light[4]=[1.016,.762,.549]
        light[3]=[.125,.188,.329]
        light[-1]=.00332
    else:
        light[1]=[.087,.118,.219]
        light[2]=[.104,.128,.236]
        light[5]=.908
    return light
def make(name="cross"):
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
        size_m=view.extents[key],world="medieval" if key=='cross' else "7c",hours=[hour],ground=key+"_ground(x,y) -> z",
        stand=spec["stand"],views=[dict(**camera,hour=hour,says=LABELS[key])],light=L,
        never=["正確な測量図", "視点外の地形での歩行"],**{"from":"Sources and usage terms in SOURCES.md"})
    write(ROOT/(key+'.part.json'),card)
def cross_ground(x,y):return ground("cross",x,y)
def white_ground(x,y):return ground("white",x,y)
def oasis_ground(x,y):return ground("oasis",x,y)
