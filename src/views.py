"""All shots use a horizontal 36 mm aperture. Positions in metres."""
from math import radians,sin,cos

def direction(az,alt):
    return [cos(radians(az))*cos(radians(alt)),sin(radians(az))*cos(radians(alt)),sin(radians(alt))]

# Direction, parallel light, sky fill, horizon, oil, embers, hot cracks, exposure
HOURS={
    'night':(direction(-34,40),(.169,.254,.434),(.092,.151,.29),(.021,.041,.084),.524,.58,2.12,1.),
    'grey':(direction(0,0),(0,0,0),(.429,.553,.793),(.371,.424,.514),.061,.012,.037,.75),
    '0630':(direction(-6,10),(3.32,1.83,.747),(1.,1.129,1.343),(1.68,1.37,1.08),0,0,0,.849),
    '0800':(direction(-17,28),(2.79,1.92,1.036),(1.07,1.225,1.48),(1.35,1.74,2.31),0,0,0,.689),
}
STONE=((-2.534,-2.164,.953),(-.355,-.275,.247),39)
VIEWS={
    'coalyard':((-1.685,-2.633,.248),(-.33,.958,.719),18.8),
    'stairs':((1.697,-3.04,.956),(3.326,3.36,3.496),21),
    'section':((-3.5,-19.97,13.46),(0,2.22,1.91),35.9),
    'seats':((2.593,4.18,4.914),(-.444,6.618,3.89),19),
    'gate':((-5.19,-8.37,1.433),(-.76,-5.115,1.428),21),
    'passage':((-2.17,-6.175,1.374),(-2.014,-.05,1.323),21),
    'stone':STONE,
    'court':((-2.419,-3.182,1.354),(.6,1.139,1.469),15.6),
    'scale':((-1.447,-3.188,1.531),(2.72,2.39,2.247),17.7),
    'embers':((-1.567,-1.204,.426),(-.96,-.486,.091),57),
    'basket':((.306,-.737,.687),(1.348,.798,.212),41),
    'tread':((2.824,-2.525,.884),(3.451,-1.509,.524),39),
    'vessel':((-2.066,.207,1.525),(-3.392,1.426,.564),30),
    'lamp':((-.975,4.246,4.176),(-.803,5.029,3.849),46)
}
SHOTS=['coalyard_night','stairs_night','section_0800','seats_night','gate_0800',
       'court_night','scale_0630','section_night','seats_0800','gate_night','court_0800','passage_night']+['stone_'+h for h in HOURS]+[
       'embers_night','basket_0630','tread_0800','vessel_0800','lamp_night']
HIDE={'Cut_Facade','Cut_Roof','Cut_Gate','Flank','LaneEnd','LaneDrift','LaneJars',
      'Street','FarSide','StreetOlive','Threshold'}
