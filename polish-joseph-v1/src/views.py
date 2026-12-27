"""Fixed 36 mm cameras. Light is specified in linear RGB."""
import numpy as np
from math import pi, sin,cos
ANGLES=OIL={}
NAMES=("well","cell","yard")
CAP={"well":"岩の縁で空の水ためをのぞく人","cell":"高窓の下で木戸に背を向けて座る人","yard":"穀倉前の升と列"}

def setup(v=1):
    return {
       "well":("well",[-.726,-1.101,3.482],[-.184,.132,-.526],31,"well"),
       "cell":("cell",[1.792,-2.665,1.613],[-.952,.611,1.312],20,"cell"),
       "yard":("yard",[-4.079,-8.475,2.681],[-1.283,-1.86,1.122],27,"yard")
    }

def lights(k,v=1,t=0):
    az,alt,e,fog={"well":(125,77,.681,.003),"cell":(191,38,1.103,0),"yard":(221,38,.482,.01)}[k]
    key,amb,sky=[2.58,2.12,1.54],[.82,.99,1.206],[1.26,1.62,2.09]
    if v>=2 and k=="cell":
        az,alt,e=192,30,.972
        key,amb=[3.47,2.335,1.201],[.382,.471,.641]
    if v>=2 and k=="well":
        az,alt=103,68
    a,b=np.radians([az,alt])
    return ([cos(a)*cos(b),sin(a)*cos(b),sin(b)],key,amb,sky,0,0,0,e,fog,0,0,t,v)
SHOTS=setup()
