"""A north-up plate with a geographic register independent of the camera."""
from functools import lru_cache
import cv2
import numpy as np
from .letter import shapes,words,width
from .relief import paint,byte,ease
from .itinerary import path,grid,routes,ports,place_text,meters,era,title

shapes.update({
'ベ':'05226498/6071/8192','い':'1115273846/719394','き':'1271/2483/305475/16283878',
'世':'0494/202909/5056868088/2898','紀':'2003320525/43061647/2629/1809/3849/51919555/5458799987',
'元':'1181/0393/333608/6368799996','前':'1022/8072/0292/1419/14444939/1646/1747/6467/939989',
'上':'4048/4484/0999','良':'4051/221219/12828515/1383/191948/457899/9667',
'港':'0012/0314/1709/3292/4055/7075/2595/4627/7597/46767747/4748599988',
'旅':'1022/0232/121509/14343829/6053/5292/753539/557899/9577',
'船':'020719/12424939/2022/2334/0525/2637/605245/708295/5659/56969959',
'面':'0191/5133/1319/13939919/3339/7379/3575/3777',
'高':'4051/0292/23838424/2324/1619/16969989/3738/37787838',
})
ink=(11,34,41);warm=(255,241,204);gold=(251,190,98);mint=(134,206,202)
red=(164,46,25);blue=(23,70,118);aa=cv2.LINE_AA
offsets={
 'sea':{'Caesarea':(-94,7),'Sidon':(66,-7),'Myra':(14,-50),'Fair Havens':(7,42),'Malta':(-40,43),'Syracuse':(90,7),'Rhegium':(93,-13),'Puteoli':(97,3),'Rome':(78,-13)},
 'ascent':{'Capernaum':(117,1),'Nazareth':(-84,-2),'Samaria':(-79,0),'Bethel':(73,1),'Jerusalem':(-120,-2)},
 'exile':{'Babylon':(94,7),'Aleppo':(-88,-5),'Jerusalem':(-109,0),'Damascus':(-90,-4)}
}

def latin(a,text,x,y,sz=.52,c=gold,thick=1):
 cv2.putText(a,text,(int(x),int(y)),cv2.FONT_HERSHEY_DUPLEX,sz,c,thick,aa)
def line(a,p,c,t=1):
 cv2.polylines(a,[np.rint(p).astype('i')],False,c,t,aa)
def disk(a,p,r,c,f=-1):
 cv2.circle(a,tuple(np.rint(p).astype(int)),r,c,f,aa)
def square(a,b,d,c):cv2.rectangle(a,b,d,c,-1)
def ticks(a,t,b,color):
 line(a,[t,b],color)
 for pos in (t,b):line(a,[np.array(pos)-[0,4],np.array(pos)+[0,4]],color)
def compass(a,key):
 p=np.array([863,55] if key=="sea" else [44,56]);disk(a,p,24,ink);disk(a,p,21,gold,1)
 for j in range(4):
  u=np.array([0,-1]);v=np.array([1,0])
  for _ in range(j):u,v=v,-u
  cv2.fillConvexPoly(a,np.int32([p+u*(21 if not j else 15),p+4*v,p-4*v]),gold if not j else warm,aa)
 disk(a,p,3,red)
def label(a,text,x,y,sz=22,fade=1,stats=None):
 w=width(text,sz);l=x-w//2-8;r=x+(w+1)//2+8
 box=(l,y-sz//2-5,r,y+sz//2+5)
 if stats is not None:stats.append((text,box))
 assert 0<=l<r<=918 and box[1]>=0 and box[3]<=440, (text,box)
 u=a[box[1]:box[3],l:r];u[:]=u*(1-.9*fade)+np.array(ink)*(.9*fade)
 words(a,text,x,y,sz,warm,1,fade=fade)

@lru_cache(None)
def background(key,rev):
 g=grid(key);base,water=paint(g)
 im=np.empty((440,1280,3),'u1');im[:,:918]=base;im[:,918:]=ink
 compass(im,key);line(im,[(917,0),(917,439)],gold,2)
 return im

def sample(points,d,target):
 return np.column_stack([np.interp(target,d,c) for c in points.T])
def draw_line(im,p,d,end,col,rev,delta=0):
 # Measured arc position in km, offset the two directions normal to the trail.
 t=np.linspace(0,d[-1],1100);curve=sample(p,d,t)
 if delta:
  tangent=np.gradient(curve,axis=0);tangent/=np.maximum(1e-8,np.linalg.norm(tangent,axis=1)[:,None])
  curve+=np.c_[-tangent[:,1],tangent[:,0]]*delta
 dist=np.r_[0,np.linalg.norm(np.diff(curve,axis=0),axis=1).cumsum()]
 limit=np.interp(end,t,dist)
 rr=np.arange(0,dist[-1],11)
 for x,q in zip(rr,sample(curve,dist,rr)):
  disk(im,q,4,warm);disk(im,q,3,col if x<=limit else (130,110,77))
 for u in (.19,.53,.81):
  if u*t[-1]>end:continue
  j=int(u*(len(t)-1))
  dv=curve[j+2]-curve[j-2];dv=dv/np.linalg.norm(dv)
  if delta<0:dv=-dv
  norm=np.array([-dv[1],dv[0]])
  pts=np.array([curve[j]+dv*8,curve[j]-dv*6+norm*5,curve[j]-dv*6-norm*5])
  line(im,np.vstack([pts,pts[0]]),warm,3);cv2.fillConvexPoly(im,np.rint(pts).astype('i'),col,aa)
 return sample(curve,t,[end])[0]

def register(a,key,d,frac,rev):
 x=942
 words(a,era[key],x,29,21,gold,1,align='left')
 words(a,title[key],x,75,30,warm,1,align='left')
 line(a,[(x,110),(1254,110)],(87,123,121))
 if key=='sea':
  for j,port in enumerate(ports):
   idx=routes[key].index(port);t=d[idx]/d[-1];y=136+j*35
   active=frac>=t-1e-6
   latin(a,'%02d'%(j+1),x,y+6,.5,gold if active else mint)
   words(a,place_text[port],x+46,y,21,warm,align="left",fade=float(ease((frac-t)*17+1)) if j else 1.)
   disk(a,[1247,y],4,gold if active else mint,-1 if active else 1)
 elif key=='ascent':
  words(a,'ガリラヤ湖',x,144,21,warm,align='left')
  latin(a,'-210 m',1156,151,.64,mint)
  words(a,'エルサレム',x,186,21,warm,align='left')
  latin(a,'750 m',1165,193,.64,gold)
  dx=d/d[-1];poly=np.c_[x+dx*305,344-meters*.12].astype('i')
  cv2.fillPoly(a,[np.vstack([poly,[1247,378],[x,378]]).astype('i')],(31,73,73),aa)
  line(a,[(x,344),(1248,344)],mint)
  line(a,poly,gold,2);disk(a,[x+305*frac,344-np.interp(frac,dx,meters)*.12],6,warm)
  latin(a,'0',x,401,.46,warm);latin(a,'~ %d km'%round(d[-1]),1155,401,.53,warm)
 else:
  for i,(msg,text,c) in enumerate([('行き','エルサレム → バビロン',red),('帰り','バビロン → エルサレム',blue)]):
   y=157+i*114
   words(a,msg,x+43,y,23,gold,align='left');disk(a,(x+14,y),11,warm);disk(a,(x+14,y),8,c)
   words(a,text,x,y+47,21,warm,align='left')
  latin(a,'~ %d km'%round(d[-1]),x,402,.72,mint)
def chart(key,rev=1,f=119,stats=None):
 im=background(key,rev).copy();a=im[:,:918]
 xy,d=path(key);g=grid(key);p=g.xy(xy);end=d[-1]
 frac=float(np.clip((f-4)/104,0,1))
 tip=draw_line(a,p,d,end*frac,red if key!='exile' else blue,rev,8 if key=='exile' else 0)
 if key=='exile':
  draw_line(a,p,d,end,red,rev,-8)
 for name,ofs in offsets[key].items():
  idx=routes[key].index(name);q=p[idx]
  alpha=float(ease((frac-d[idx]/end)*12+1)) if key=='sea' and idx else 1
  if alpha:
   disk(a,q,8,ink);disk(a,q,6,warm);disk(a,q,4,red if key!='exile' else blue)
   label(a,place_text[name],*np.rint(q+ofs).astype(int),24 if key=='sea' else 27,alpha,stats)
 disk(a,tip,11,ink);disk(a,tip,9,gold);disk(a,tip,5,red if key!='exile' else blue)
 register(im,key,d,frac,rev)
 scale={'sea':300,'ascent':30,'exile':200}[key];span=round(scale/g.km*918)
 square(a,(16,360 if key!='exile' else 128),(max(119,32+span),431 if key!='exile' else 199),ink)
 sy=372 if key!='exile' else 140
 latin(a,str(scale)+' km',25,sy+14,.57,warm)
 ticks(a,(24,sy+36),(24+span,sy+36),gold)
 if key=='sea':
  latin(im,'~ %d km'%round(end),1137,37,.56,mint)
 if key=='ascent':
  words(im,'＋960',1104,30,20,mint,align='left');latin(im,'m',1180,38,.62,mint)
 return im

def compose(key,scenery,rev,f=119):
 a=np.vstack([chart(key,rev,f),scenery])
 line(a,[(0,439),(1279,439)],gold,1)
 return a
