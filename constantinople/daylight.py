"""Add a faint veil of light only inside the measured shafts, with depth occlusion."""
from audit import ROOT,unpack,camera
from pathlib import Path
import numpy as np
import subprocess,io,tempfile,struct
from math import sin,cos,pi
from PIL import Image
from scipy.ndimage import gaussian_filter

class Sunlight:
    def __init__(self):
        self.geometry=unpack('hall')
        self.work=tempfile.TemporaryDirectory()
        self.exe=Path(self.work.name)/'sunlight'
        subprocess.run(['g++','-O3','-fopenmp','-std=c++17',ROOT/'src/daylight.cpp','-o',self.exe],check=True)
    def trace(self,view,show=False):
        eye,axes,lens=camera(*view)
        sun=[-sin(pi*3/8),cos(pi*3/8),1.119]
        stream=io.BytesIO()
        stream.write(np.r_[eye,axes.ravel(),sun,lens].astype('f').tobytes())
        for i,(name,(p,f)) in enumerate(self.geometry.items(),1):
            x,y,z=((p-eye)@axes.T).T
            d=1/np.where(abs(z)<1.e-5,1e-5,z)
            v=np.column_stack((959.5+lens*x*d,539.5-lens*y*d,d)).astype('f')
            stream.write(struct.pack('<ii',i,len(f)))
            stream.write(v[f].tobytes())
        raw=subprocess.check_output([self.exe],input=stream.getvalue())
        pixels=1920*1080
        light=np.frombuffer(raw,'f',pixels).reshape(1080,1920)
        if show:
            mask=np.frombuffer(raw,'<u2',pixels,4*pixels)
            pop=np.bincount(mask,minlength=len(self.geometry)+1)
            seats={name:int(pop[i]) for i,name in enumerate(self.geometry,1) if name.startswith('Seat_')}
            print('Separately visible seats',sum(v>0 for v in seats.values()),'minimum pixels',min(seats.values()),flush=True)
            assert len(seats)==80 and min(seats.values())>100
        return light
    def apply(self,image,view,count=False,strength=.018):
        light=self.trace(view,count)
        alpha=1-np.exp(-strength*gaussian_filter(light,3.1))
        # Use a display-linear approximation after AgX.
        x=(np.asarray(image,dtype='f')/255)**2.2
        rgb=x+(np.array([.96,.97,1.0],'f')-x)*alpha[...,None]
        return Image.fromarray(np.uint8(np.clip(rgb,0,1)**(1/2.2)*255+.5))
