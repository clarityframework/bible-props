"""Nonfunctional Iron Age scenic surface sample, 2 x 2 m.

Observed Tel 'Eton Room 101D wall F1020, Faust et al. 2017 Fig. 7,
https://doi.org/10.1080/00758914.2017.1388027 (read/viewed 2026-12-25).
All geometric relief, sample thickness, colors and layout values ours;
only 2m x 2m user-specified. No historical building or defense functionality.
No copied photograph, texture or model. See notes/towngate.md.
"""
import math
import numpy as np
from build123d import Pos,Rot,Polygon,extrude,loft,Face,Wire,Shell,Solid
from base import Misfit
from work import Work,block,main
BIG=8.
KNOBS=dict(period='iron',width=2.,height=2.,age=.55,seed=20261225)
WIDEST=dict(width=(2.,2.),height=(2.,2.),age=(0.,1.))
TRY=[dict(seed=20261226),dict(seed=20261227),dict(seed=20261228)]
STUFF={
 'earth':('plaster','#907a68'),
 'matrix':('clay','#937b69'),
 'mud':('brick','#a18a74'),
 'mud_alt':('clay','#a58b75'),
 'plaster':('plaster','#b3a38c'),
 'stone_gray':('stone','#9d9a90'),
 'stone_cool':('stone','#898e8c'),
 'stone_warm':('stone','#a29a88'),
 'stone_pale':('stone','#b1ad9f')
}
def single(s,label):
 q=s.solids()
 if len(q)!=1 or not q[0].is_valid or not q[0].is_manifold or q[0].volume<=0:raise Misfit(label+' is not one closed scenic solid')
 return q[0]
def profile(p,y):return Pos(0,y,0)*Rot(90,0,0)*Polygon(*[tuple(map(float,a)) for a in p],align=None)
def slab(p,y0,y1):return Pos(0,y1,0)*Rot(90,0,0)*extrude(Polygon(*[tuple(map(float,a)) for a in p],align=None),amount=y1-y0)
def corners(x0,x1,z0,z1,rng):
 # One irregular outline inside its own bounded visual cell; no intersecting neighbors.
 c=np.array([(x0+x1)/2,(z0+z1)/2]);r=np.array([(x1-x0)/2,(z1-z0)/2])
 a=np.linspace(0,2*math.pi,12,endpoint=False)+rng.uniform(-.10,.10,12)
 p=np.c_[np.cos(a),np.sin(a)]*rng.uniform(.85,1.,12)[:,None]
 return c+np.clip(p,-1.,1.)*r
def rock(x0,x1,z0,z1,rng):
 p=corners(x0,x1,z0,z1,rng);c=p.mean(0);d=np.array([.025,.019])*rng.uniform(-1,1,2)
 h=float(rng.uniform(.012,.034))
 # The sections taper to a broad, irregular visible face; shallow relief only.
 return single(loft([profile(c+(p-c)*.92,-.045),profile(p,-.008),profile(c+d*.4+(p-c)*.88,h)],ruled=True),'stone')
def clipped_cell(site,others,weight,weights):
 # Exact 2D half-plane clipping of a scenic bounded face against other sites.
 # Site positions are ours; no traced stone geometry.
 pts=np.array([[-1,.02],[1,.02],[1,.52],[-1,.52]],float)
 for other,other_weight in zip(others,weights):
  d=other-site
  if np.linalg.norm(d)<1e-10:continue
  mid=(other+site)*.5;out=[]
  for a,b in zip(pts,np.roll(pts,-1,axis=0)):
   da=float((a-mid)@d)-(weight-other_weight)/2;db=float((b-mid)@d)-(weight-other_weight)/2
   ia=da<=0.;ib=db<=0.
   if ia:out.append(a)
   if ia!=ib:out.append(a+(b-a)*(da/(da-db)))
  pts=np.array(out,float)
  if len(pts)<3:raise Misfit('degenerate scenic cell')
 return pts
def cell_rock(p,rng):
 c=p.mean(0);r=np.maximum(np.ptp(p,axis=0)*.5,.02)
 # One corner chamfer without making round marbles. Inset remains in convex cell.
 q=[]
 for a,b in zip(p,np.roll(p,-1,axis=0)):
  q.extend([a+.085*(b-a),a+.915*(b-a)])
 p=np.array(q);p=c+(p-c)*float(rng.uniform(.95,.978))
 n=len(p);dr=r*rng.uniform(-.028,.028,2);phase=rng.uniform(0,2*math.pi,4)
 def depth(P,rr):
  z=(P-c)/r
  return -.003+.027*(1-rr**1.3)+.0036*np.sin(4.0*z[:,0]+2.1*z[:,1]+phase[0])+.0021*np.sin(8*z[:,0]-6*z[:,1]+phase[1])
 ratios=[.95,1.,.68,.32];rings=[c+(p-c)*rr+dr*(1-rr) for rr in ratios]
 ys=[np.full(n,-.04)]+[depth(P,rr) for P,rr in zip(rings[1:],ratios[1:])]
 vertices=[(float(x),float(y),float(z)) for R,Y in zip(rings,ys) for (x,z),y in zip(R,Y)]
 tip=c+dr;vertices += [(float(c[0]),-.04,float(c[1])),(float(tip[0]),float(depth(tip[None],0.)[0]),float(tip[1]))]
 tris=[];count=len(rings)
 for i in range(n):
  j=(i+1)%n;tris.append((count*n,i,j))
  for k in range(count-1):
   a=k*n+i;b=k*n+j;d=(k+1)*n+i;e=(k+1)*n+j
   tris.extend(((b,a,d),(b,d,e)))
  tris.append((count*n+1,(count-1)*n+j,(count-1)*n+i))
 faces=[Face(Wire.make_polygon([vertices[v] for v in t],close=True)) for t in tris]
 return single(Solid(Shell(faces)),'cell fieldstone')
def earthen_surface(seed):
 # One closed clay solid with a continuous shallow irregular front. Relief
 # is geometry, not an image or painted light. All amplitudes are ours.
 rr=np.random.default_rng(seed+271);ph=rr.uniform(-math.pi,math.pi,8)
 xs=np.linspace(-1.,1.,53);zs=np.r_[np.linspace(.52,1.17,30),2.]
 nx=len(xs);nz=len(zs);X,Z=np.meshgrid(xs,zs)
 # Real geometric grain: correlated coarse variation, then modest irregular
 # small facets. Do not import or reproduce photographed texture.
 noise=rr.uniform(-1.,1.,X.shape)
 smooth=(noise+np.roll(noise,1,0)+np.roll(noise,-1,0)+np.roll(noise,1,1)+np.roll(noise,-1,1))/5.
 g=.009*np.sin(5.1*X+7.1*Z+ph[0])+.006*np.sin(13.1*X-11.3*Z+ph[1])+.004*np.sin(27*X+19*Z+ph[2])+.006*smooth+.003*noise
 cells=np.zeros_like(g)
 def ease(a):a=np.clip(a,0.,1.);return a*a*(3-2*a)
 for row in range(4):
  z0=.54+.149*row;z1=z0+.145
  edge=np.linspace(-1,1,6+(row%2));edge[1:-1]+=rr.uniform(-.062,.062,len(edge)-2)
  for i,(xa,xb) in enumerate(zip(edge,edge[1:])):
   u=(X-xa-.010*np.sin(8*Z+ph[row]))/(xb-xa);v=(Z-z0-.006*np.sin(7*X+ph[i%8]))/(z1-z0)
   env=ease(u/.13)*ease((1-u)/.13)*ease(v/.24)*ease((1-v)/.24)
   # Some fields erode below neighboring earth, others remain proud; broad
   # interiors avoid soft pillow profiles and varying depth hides old joins.
   cells+=float(rr.uniform(-.016,.023))*env
 fade=np.clip((Z-.52)/.045,0,1)*np.clip((1.17-Z)/.04,0,1)
 Y=fade*(g+cells-.001)
 front=[(float(x),float(y),float(z)) for x,y,z in zip(X.ravel(),Y.ravel(),Z.ravel())]
 faces=[]
 def f(ids):return Face(Wire.make_polygon([front[i] for i in ids],close=True))
 for j in range(nz-1):
  for i in range(nx-1):
   a=j*nx+i;b=a+1;c=a+nx;d=c+1
   faces.extend((f((a,c,b)),f((b,c,d))))
 # Back face and four planar edge surfaces share the exact front boundary edges.
 ids=list(range(nx))+[j*nx+nx-1 for j in range(1,nz)]+list(range((nz-1)*nx+nx-2,(nz-1)*nx-1,-1))+[j*nx for j in range(nz-2,0,-1)]
 back=[(front[i][0],-.14,front[i][2]) for i in ids]
 faces.append(Face(Wire.make_polygon(back,close=True)))
 for k,i in enumerate(ids):
  j=ids[(k+1)%len(ids)]
  faces.append(Face(Wire.make_polygon([front[i],front[j],back[(k+1)%len(ids)],back[k]],close=True)))
 return single(Solid(Shell(faces)),'continuous rough clay face')
def form(**raw):
 if set(raw)-set(KNOBS):raise Misfit('unknown sample knob')
 k={**KNOBS,**raw}
 if k['period']!='iron':raise Misfit('only iron surface sample')
 for name,(a,b) in WIDEST.items():
  n=k[name]
  if type(n) not in (int,float) or not math.isfinite(n) or not a<=n<=b:raise Misfit(name+' outside sample range')
 if type(k['seed']) is not int or not 0<=k['seed']<2**32:raise Misfit('seed must be fixed nonnegative integer')
 rng=np.random.default_rng(k['seed']);W=Work()
 # Render sample backings, not wall engineering dimensions.
 foot=block(-1,1,-.14,0,0,.52)
 upper_core=earthen_surface(k['seed'])
 W.solid('immediate ground contact',block(-1,1,0,.26,0,.019),grain=(0,1,0),fine=.11,worn=.10,role='earth')
 # Bounded irregular cells rather than isolated stones in parallel rows.
 # Several broadly spaced principal sites, packed smaller regions, plus a few earth gaps.
 # Same continuous earth material on either side of the former seam.
 # Broad principal stones with smaller packed scenic faces below, using
 # weighted cells rather than an evenly spaced stone grid.
 pts=np.array([[-.83,.33],[-.43,.37],[-.03,.29],[.35,.39],[.79,.34],[-.93,.10],[-.72,.07],[-.51,.12],[-.18,.06],[.00,.08],[.62,.10],[.85,.07],[-.65,.51],[.12,.51],[.62,.51]])
 pts+=rng.uniform(-.013,.013,pts.shape)
 weights=np.array([.020,.014,.027,.023,.026,-.008,-.012,-.010,-.012,-.010,-.009,-.010,.002,.008,.000])
 for i,site in enumerate(pts):
  if i>=12:continue # local earth pocket, not a regular stone row
  p=clipped_cell(site,pts,weights[i],weights)
  corner=cell_rock(p,rng);foot=single(foot-corner,'matrix after face partition')
  W.solid('irregular stone '+str(i),corner,fine=.080,worn=.12,role=['stone_gray','stone_warm','stone_cool','stone_gray','stone_pale'][i%5])
 W.solid('coherent earth and mudbrick surface',single(foot+upper_core,'continuous earth backing'),fine=.12,worn=.12,role='mud')
 # One contiguous plaster field with softly uneven non-rectangular base.
 # Bottom contour stays beyond the exposed brick hints; no overlapping solids.
 # Taper at the irregular exposed edge: the coating reaches the real clay
 # plane instead of ending as a vertical cut-out sheet. No painted border.
 xs=np.linspace(-1.,1.,25);rr=np.random.default_rng(k['seed']+811)
 ph=rr.uniform(-math.pi,math.pi,3)
 z=1.25+.034*np.sin(3.8*xs+ph[0])+.023*np.sin(8.4*xs+ph[1])+.012*np.sin(15.6*xs+ph[2])+.025*(k['age']-.55)
 z=np.clip(z,1.17,1.33)
 retreat=.025+.014*(.5+.5*np.sin(8.2*xs+ph[1]))
 def patch(shift):return np.vstack([np.c_[xs,z+shift*retreat],[[1,2.],[-1,2.]]])
 coat=single(loft([profile(patch(0.),0.),profile(patch(.45),.004),profile(patch(1.),.012)],ruled=True),'tapered surviving coating')
 W.solid('surviving coating',coat,fine=.12,worn=.16,role='plaster')
 return W.done()
if __name__=='__main__':main('towngate',form,BIG)
