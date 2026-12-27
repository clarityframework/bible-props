"""Render two stationary Cycles lighting passes, then move the 3D olive leaves.
Open the matching 3D scene in audit.unpack(). No image displacement or camera motion.
Run with Python 3.13, g++, ffmpeg/libx264. Temporary passes stay outside the asset.
"""
import time,subprocess,sys,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from scipy.ndimage import map_coordinates
from audit import unpack,camera,ROOT
import render
import bpy
out=Path(sys.argv[1]).resolve()
out.mkdir(exist_ok=True,parents=True)
sun=np.array(render.SUN['morning'][0])
W,H=1920,1080
N=96
def light(p):
    return (p-p[...,1:2]*sun)[...,[0,2]]
def passes():
    render.prepare('cell')
    render.configure(W,4,1)
    render.hour('morning')
    render.pose(render.CELL['page'])
    bpy.data.objects['Olive_leaves'].visible_shadow=False
    for key in ['clear','shade']:
        if key=='shade':bpy.data.objects['Sun'].data.energy=0
        if not (out/(key+'.png')).exists():render.shot(out/(key+'.png'))
def project(scene):
    subprocess.run(['g++','-O3','-std=c++17',ROOT/'src/receiver.cpp','-o',out/'receiver'],check=True)
    eye,axes,lens=camera(*render.CELL['page'])
    with open(out/'receivers.bin','wb') as file:
        for name in ['Desk','Book','Inkwell','Clay_lamp','Water_jug','Reed_pen']:
            p,f=scene[name]
            x,y,z=((p-eye)@axes.T).T
            v=np.column_stack((W/2-.5+lens*x/z,H/2-.5-lens*y/z,1/z,light(p)))
            v[f].astype('f').tofile(file)
    with open(out/'receivers.bin','rb') as file:
        pairs=subprocess.check_output([out/'receiver'],stdin=file)
    uv=np.frombuffer(pairs,dtype='f').reshape(H,W,2)
    print('Receiver fraction',np.mean(uv[:,:,0]!=-1),flush=True)
    return uv

def motion(leaves,t):
    # Coherent movement of twigs, plus smaller individual petiole pitch and torsion.
    pivot=leaves[:,:1]
    local=leaves-pivot
    x,y,z=pivot.transpose(2,0,1)
    gust=math.sin(t*2*math.pi/4-.7)
    ph=2.6*x-1.9*y+1.3*z
    wave=np.sin(t*math.pi+ph+.28*gust)
    sway=np.sin(1.5*t*math.pi+.81*ph)
    offset=np.stack([.019*wave+.007*gust,.008*sway,.012*sway+.007*wave],2)
    phi=.19*np.sin(3*math.pi*t+ph*4)+.16*sway
    co,si=np.cos(phi),np.sin(phi)
    a,b,c=local.transpose(2,0,1)
    return pivot+offset+np.stack([a*co-b*si,b*co+a*si,c],2)
def encode(uv,leaves):
    r=1950
    base=np.array([-.25,-.05])
    shape=(2070,1550)
    lookup=((uv-base)*r).astype('f').transpose(2,0,1)[::-1].copy()
    A,B=[np.array(Image.open(out/(name+'.png')).convert('RGB'),dtype='f') for name in ['shade','clear']]
    # Only the irradiance difference changes. Mix in approximately linear display light.
    A=A*A
    diff=np.maximum(0,B*B-A)
    video=out/'olive.mp4'
    process=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
        '-video_size','1920x1080','-framerate','24','-i','-','-an','-c:v','libx264','-threads','3',
        '-crf','16','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',video],stdin=subprocess.PIPE)
    for frame in range(N):
        polygons=(light(motion(leaves,frame/24))-base)*r
        keep=np.all((polygons.min(1)<shape)&(polygons.max(1)>0),axis=1)
        shade=Image.new('L',shape,255)
        draw=ImageDraw.Draw(shade)
        for verts in polygons[keep,:6].reshape(-1,12).tolist():
            draw.polygon(verts,fill=0)
        shade=shade.filter(ImageFilter.GaussianBlur(5.7))
        fade=map_coordinates(np.array(shade,'f')/255,lookup,order=1,mode='constant',cval=1)
        rgb=np.sqrt(A+fade[...,None]*diff)
        process.stdin.write((rgb+.5).astype('u1').tobytes())
    process.stdin.close()
    assert process.wait()==0

def check():
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-i',out/'olive.mp4','-vf','scale=480:270','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
    data=proc.communicate()[0]
    assert proc.returncode==0 and len(data)==96*480*270
    Y=np.frombuffer(data,dtype='u1').reshape(96,270,480).astype('f')[:,82:178,150:286]
    print('96 frames, mean temporal deviation on book',Y.std(0).mean(),'max change in adjacent mean',abs(np.diff(Y.mean((1,2)))).max())
    assert Y.std(0).mean()>1 and abs(np.diff(Y.mean((1,2)))).max()<6
if __name__=='__main__':
    start=time.perf_counter()
    passes()
    scene=unpack('cell')
    points,triangles=scene['Olive_leaves']
    # Indices may be split into 16-bit chunks. Each leaf is six triangles in order.
    leaves=points[triangles[:,0]].reshape(-1,6,3)
    encode(project(scene),leaves)
    check()
    print('Seconds',time.perf_counter()-start)
