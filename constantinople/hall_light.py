"""White daylight enters above the octagon. Eye and target coordinates are Z up."""
from math import sin,cos,pi
import bpy
from mathutils import Vector
from studio import scene, atmosphere

VIEWS={
    'dome':((0,-2.2,1.65),(0,.57,16.6),9.8),
    'circle':((0,-4.54,12.28),(0,-.137,.6),16.36),
    'imperial':((.091,8.935,3.06),(0,-2.46,1.54),18.2),
    'entry':((0,-8.36,1.87),(0,1.65,3.81),16.1),
    'gospel':((.27,-.824,1.897),(0,0,1.13),36),
    'seats':((.25,-3.41,1.42),(3.43,-1.38,.65),41),
    'column':((2.261,3.844,1.56),(1.1,7.951,3.85),43),
    'throne':((-.98,3.435,1.6),(0,7.18,1.246),34),
    'light':((1,-3.86,7.94),(-5.854,4.932,10.651),41)}
def install():
    from render import area
    for k in range(8):
        a=k*pi/4
        area('Window bounce %02d'%k,(-7.93*sin(a),7.93*cos(a),10.737),
          (2.26*sin(a),-2.26*cos(a),.36),1.28,1.92,85,(.838,.932,1))
    area('Marble return',(0,0,.238),(0,0,14),11.2,11.2,248,(1,.835,.635))
    area('Daylight reflected off reveal',(-5.843,4.956,11.062),(-3.2,1.5,17.),1.24,1.47,192,(1,.964,.893))
    area('Vault return',(0,0,12.60),(0,0,0),9.,9.,216,(1,.86,.654))
def illuminate():
    sun=bpy.data.objects['Sun']
    sun.rotation_euler=Vector((-sin(pi*3/8),cos(pi*3/8),1.119)).to_track_quat('Z','Y').to_euler()
    sun.data.energy=9.65;sun.data.angle=.015;sun.data.color=(1.,.982,.928)
    sky=(.7,.817,.99)
    for i in [1,2]:
        atmosphere['sky'].inputs[i].default_value=(*sky,1)
        atmosphere['haze'].inputs[i].default_value=(3.75,4.87,5.65,1)
    atmosphere['clouds'].inputs[2].default_value=(4.76,5.03,5.31,1)
    scene.view_settings.exposure=.72
