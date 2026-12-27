"""Shell-first craft and medieval hulls. +X bow, +Y port and Z up in metres."""
from builders import *
from motion import clips
from dataclasses import dataclass
from scipy.interpolate import CubicSpline
import sys

@dataclass(frozen=True)
class Form:
    length:float
    beam:float
    draught:float
    rail:float
    sheer:float
    flare:float
    bluff:float
    planks:int
    deck:float
    paint:tuple

# A single conversion for the entire rectangular vessel.
CUBIT=.45
red=(.40,.073,.029)
blue=(.042,.172,.218)
umber=(.118,.062,.032)
cream=(.88,.73,.46)
HEMP=V([.46,.293,.138])
PITCH=V([.070,.042,.023])
CORD=V([.214,.119,.062])
IRON=V([.122,.128,.101])
FLEET={
    'lake':Form(8.30,2.30,.47,.69,.39,.72,.70,9,.086,umber),
    'grain':Form(36.,10.6,3.48,2.91,2.89,.47,.51,27,1.84,red),
    'trader':Form(18.6,5.65,1.61,1.52,2.04,.61,.62,16,.82,blue),
    'coaster':Form(10.8,3.22,.87,.98,.50,.70,.75,12,.39, (.264,.325,.208)),
    'cog':Form(22.3,7.23,2.19,2.01,1.30,.41,.57,19,1.16,umber),
    'carrack':Form(29.4,9.47,3.12,2.46,1.84,.48,.53,22,1.48,red),
    'box':Form(300*CUBIT,50*CUBIT,5.1,30*CUBIT-5.1,0,0,0,29,.0,umber),
}
class Craft(Model):
    def __init__(self,key):
        super().__init__(505+list(FLEET).index(key) if key in FLEET else 733)
        self.key=key
        self.people=[]
        if key not in FLEET:return
        self.form=a=FLEET[key]
        self.L,self.B,self.d,self.h,self.deck=a.length,a.beam,a.draught,a.rail,a.deck
        self.motion=clips(self.L,self.B)
        self.rho=.999 if key=='lake' else 1.025
        self.short=key in ('lake','coaster')
        self.north=key in ('cog','carrack')

    def point(self,u,t,s=1,sink=0):
        # Waterlines run parallel in the waist, taper to a narrower stem
        # and turn up at each end. End conditions differ at bow and stern.
        a=self.form
        u=np.asarray(u);t=np.asarray(t)
        z=-self.d+(self.h+self.d)*t+a.sheer*(abs(u)**3.8)*(.54+.46*t)*(1-.18*u)
        q=(1-abs(u)**2.63).clip(0.)**a.bluff
        q*=1-.058*u-.032*u**2
        if self.key in ('carrack','lake'):
            q+=.22*(np.maximum(-u,0)**14)*(.17+.83*t)
        width=np.maximum(.006,q)*self.B*.5*np.sin(t*pi/2)**a.flare
        width*=1-(.096 if self.north else .028)*t**8
        rake=.154 if self.key=='cog' else .111
        x=u*self.L*(.5-rake*(1-t)*(.83-.17*u))
        return xyz(x,s*(width+sink),z)
    def timber(self,older=0):
        r=self.r
        warm=r.uniform(-.13,.13)
        f=r.uniform(.67,1.13)-older*.11
        return np.clip(V([.54,.265,.111])*[1+warm,1.,1.-warm]*f+
                       V([.001,.021,.057])*r.random()*(1+older),.04,1.)
    def mark(self,name,x,y,z,seat=False,face=1):
        self.people.append(dict(place=name,action='sit' if seat else 'stand',
                                xyz_m=[x,y,z],forward_x=face))
    def string(self,name,p,r,c=CORD,k=FLAT,n=7):
        p=np.array(p,dtype=float)
        axis=unit(np.gradient(p,axis=0))
        # Keep a common least-aligned transverse direction for a whole line.
        q=np.eye(3)[np.argmin(abs(axis).max(0))]
        a=unit(np.cross(axis,q))
        b=np.cross(axis,a)
        angle=lin(0,2*pi,n)[None,:,None]
        width=np.broadcast_to(r,(len(p),))[:,None,None]
        radial=a[:,None]*cos(angle)+b[:,None]*sin(angle)
        pos=p[:,None]+radial*width
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        self.grid(name,k,pos,angle[...,0]*float(np.mean(width)),dist[:,None],c)
    def line(self,name,A,B,r=.02,sag=.1,c=CORD,k=FLAT,n=7):
        t=lin(0,1,10)[:,None]
        self.string(name,V(A)*(1-t)+V(B)*t-4*t*(1-t)*sag*Z,r,c,k,n)
    def beam(self,name,A,B,w,d,c=None,k=OAK):
        v=V(B)-A
        length=np.linalg.norm(v)
        axis=unit(v);y=unit(np.cross(Z if abs(axis[2])<.95 else X,axis))
        self.brick(name,(V(A)+B)*.5,[length,w,d],self.timber() if c is None else c,k,
                   axes=V([axis,y,np.cross(axis,y)]))
    def banded(self,name,P,Q,r,c,k=OAK,n=12,ratio=.81):
        self.bar(name,P,Q,r,c,k,n,r*ratio)
        axis=unit(V(Q)-P)
        for e,d in ((P,r),(Q,r*ratio)):
            self.ball(name,e,[d,d,.54*d],c,8)
    def coil(self,o,r,turns=6,c=HEMP):
        t=lin(0,turns*2*pi,turns*21)
        h=r*(.26+.74*t/t[-1])
        self.string('hawser',V(o)+xyz(h*cos(t),h*sin(t),.02*r*sin(3*t)),r*.055,c,n=5)
    def hull(self):
        a=self.form;N=a.planks;B=self.B;L=self.L
        bin=self.r
        for s in (-1,1):
            # A dark lining remains visible in the actual gaps in the shell.
            u,v=np.meshgrid(lin(-1,1,92),lin(0,1,27))
            self.grid('lining',OAK,self.point(u,v,s,-.004),u*L*.5,v*self.h,[.13,.072,.041])
            for k in range(N):
                top=k>=N-2
                sections=max(3,round(L/5))
                joins=lin(-1,1,sections)
                joins[1:-1]+=bin.uniform(-.47,.47,sections-1)/sections
                for j,(low,hi) in enumerate(zip(joins[:-1],joins[1:])):
                    # Irregular butt joints, dark caulking, proud lower edge.
                    u,v=np.meshgrid(lin(low+.006/L,hi-.006/L,1+round((hi-low)*61)),
                                     V([.024,.114,.38,.715,.904,.971]))
                    t=(k+v)/N
                    bevel=np.interp(v,[.024,.114,.72,.904,.971],[.16,1,.87,.75,.19])
                    if self.key=='cog':bevel=bevel+1.12*(1-v)
                    thick=min(.051,L*.0026)
                    p=self.point(u,t,s,bevel*thick)
                    tint=self.timber(1.32 if self.short else .82)
                    if k==N-2 and self.key!='lake':tint=V(a.paint)
                    if k==N-3 and self.key in ('grain','trader'):tint=V(cream)*.82
                    if k==N-1:tint*=.57
                    wet=np.clip((p[...,2]-.005*L+.032*sin(u*22))/(.018*L),0,1)
                    wear=bin.uniform(.78,1.08)
                    dye=tint*((.49+.51*wet)*(.75+.25*bevel)*wear)[...,None]
                    self.grid('strakes',TAR if (k+1)/N<self.d/(self.h+self.d) else OAK,
                              p,u*L*.5,t*(self.h+self.d),dye)
                    if self.key=='lake':
                        for x in [low+.038,hi-.039]:
                            peg=self.point(x,(k+.63)/N,s,.021)
                            self.ball('oak_pegs',peg,[.012,.011,.012],PITCH,6)
                        if k in [4,6,7] and j==1:
                            for u0 in np.linspace(low+.135,hi-.112,6):
                                root=self.point(u0,(k+.977)/N,s,.019)
                                self.brick('mortise',root,[.084,.013,.019],PITCH,FLAT)
                                self.brick('tenon',root+[0,.005*s,-.002],[.061,.012,.012],HEMP,FLAT)
            # Rubbing strakes, cap rails, inner frames.
            for t,r,c in [(1.,.011,umber),(.724,.009,PITCH),(.872,.008,V(a.paint))]:
                p=self.point(lin(-1,1,116),t,s,.023 if self.short else .04)
                self.string('wale',p,max(.025,B*r),c,n=9)
            for x in np.linspace(-.914,.912,int(L/.51)):
                p=self.point(x,lin(.032,.985,16),s,-.035)
                self.string('frames',p,.039 if self.short else .087,self.timber(),n=7)
        if self.key in ('lake','carrack'):
            t,u=np.meshgrid(lin(0,1,23),lin(-1,1,12))
            edge=self.point(-1,t,1)
            edge[...,1]*=u
            self.grid('transom',OAK,edge,edge[...,1],edge[...,2],self.timber(.8))
            self.string('rail',self.point(-1,1,1)*[1,0,1]+xyz(lin(0,0,14),
                        lin(-1,1,14)*self.point(-1,1,1)[1],0),B*.017,PITCH)
        for side in (-1,1):
            p=self.point(side,lin(0,1,32))
            p[:,1]=0
            self.string('stem',p,max(.059,B*.016),self.timber(.9),OAK,n=12)
        p=self.point(lin(-1,1,108),0)
        self.string('keel',p,max(.051,B*.018),umber,n=10)
        self.floorboards()

    def width(self,x):
        # Sample the inside of the planking at deck level.
        u=np.linspace(-.999,.999,315)
        t=np.interp(u,[-1,0,1],[.75,.69,.75])
        for _ in range(3):
            t=np.clip(t+(self.deck-self.point(u,t)[:,2])/(self.d+self.h),.04,.985)
        p=self.point(u,t)
        return np.interp(x,p[:,0],p[:,1])
    def floorboards(self):
        a=self.form;z=self.deck;L=self.L;B=self.B
        n=round(L/.242);dx=.8*L/n
        open_hold=self.key=='grain'
        for j in range(n):
            x=(j+.5)*dx-L*.4
            y=self.width(x)-.028
            if y<=.05:continue
            if open_hold and -.303*L<x<-.085*L:
                for s in [-1,1]:
                    self.beam('deck',[x,s*B*.216,z-.05],[x,s*y,z-.05],dx*.986,.10)
            else:self.beam('deck',[x,-y,z-.05],[x,y,z-.05],dx*.987,.10)
        for i,frac in enumerate((.192,-.205)):
            self.mark('deck-'+str(i),frac*L,.265*B if open_hold else 0,z)
        if self.short:
            for j,x in enumerate([-.294,-.143,.047,.244]):
                h=z+.427;y=self.point(x*2,.835)[1]*.937
                self.beam('thwarts',[x*L,-y,h-.044],[x*L,y,h-.044],.286,.088)
                for s in (-1,1):self.bar('knees',[x*L,y*s*.8,z],[x*L,y*s*.8,h-.04],.037,umber)
                self.mark('thwart-'+str(j),x*L,0,h,True,-1)
        else:
            for i,s in enumerate((-1,1)):
                self.brick('locker',[L*.174,s*B*.305,z+.21],[1.73,.50,.42],self.timber(),OAK)
                self.mark('locker-'+str(i),L*.174,s*B*.305,z+.42,True,-1)
        if open_hold:self.hold()

    def hold(self):
        z=self.deck;L=self.L;B=self.B
        for side in (-1,1):
            self.brick('coaming',[-.194*L,side*B*.216,z-.43],[.221*L,.18,1.63],self.timber(),OAK)
        for x in (-.303,-.085):
            self.brick('coaming',[x*L,0,z-.43],[.14,B*.43,1.63],self.timber(),OAK)
        self.brick('sole',[-.194*L,0,z-1.21],[.22*L,.44*B,.16],PITCH)
        for row in range(6):
            for i in range(8):
                x=-10.27+i*.938;y=(row-2.5)*.673
                for level in range(2 if i>2 or row>3 else 1):
                    p=V([x,y,z-.866+level*.467])
                    self.ball('grain-sacks',p,[.489,.375,.302],self.r.uniform(.5,.83)*V(cream),10,FLAX)
        for i in range(12):
            self.brick('hatch-covers',[-10.45+.532*(i%6),-3.12,z+.124+.193*(i//6)],
                       [.48,1.69,.188],self.timber(.95),OAK)
    def anchors(self):
        for i in range(4):
            s=-1 if i<2 else 1
            x=(-.240+.066*(i%2))*self.L
            y=self.point(x*2/self.L,.82,s)[1]
            p=V([x,y+s*.64,self.h+1.03])
            q=p-Z*2.25
            label='stock-anchor-'+str(i+1)
            self.bar(label,p,q,.074,IRON,BRONZE)
            self.beam(label,p-X*.78-Z*.31,p+X*.78-Z*.31,.18,.18,umber)
            for d in (-1,1):
                arm=q+X*d*.654+Z*.36
                self.beam(label,q,arm,.112,.125,IRON,BRONZE)
                self.beam(label,arm,arm+Z*.34-X*d*.073,.252,.081,IRON,BRONZE)
            self.line('anchor-rodes',p,[x,y*.79,self.deck],.046,.039,HEMP)
    def steering(self):
        B=self.B;L=self.L;h=self.h
        for s in ([-1,1] if self.key=='grain' else [-1]):
            x=-.343*L
            pivot=V([x,s*(.441*B+.325),h+self.form.sheer*.275])
            self.beam('rowlocks',[x,s*.235*B,h],pivot,.045*B,.031*B)
            root=pivot+[.059*L,-s*.063*B,.14*B]
            end=pivot+[-.116*L,s*.092*B,-h-self.d*.741-self.form.sheer*.275]
            self.bar('steering-sweep',root,end,.016*B,umber,OAK,12)
            blade=(pivot+end)*.5
            self.beam('paddle',blade,end,.02*B,.137*B,self.timber())
            self.bar('tiller',root,root+[0,-s*.198*B,.014*B],.008*B,PITCH)
    def lateworks(self):
        L=self.L;B=self.B
        if self.key=='trader':
            for s in (-1,1):
                x=.441*L
                p=self.point(.905,.881,s,.06)
                self.ball('eye',p,[.278,.13,.233],cream,14)
                self.ball('iris',p+[.027,s*.072,0],[.121,.085,.131],PITCH,12)
                self.line('lash',[x-.26,p[1]+.41*s,p[2]+.198],
                          [x+.33,p[1]-.13*s,p[2]+.317],.042,-.063,PITCH)
            p=self.point(1,1);p[1]=0
            self.string('horse-stem',p+V([[0,0,-.35],[.08,0,.16],[.04,0,.61],[.16,0,1.03],[.54,0,.87],
                                        [.717,0,.661]]),[.16,.21,.226,.24,.19,.127],self.timber(),OAK,12)
            for s in [-1,1]:
                self.bar('ears',p+[.12,s*.08,.96],p+[-.02,s*.14,1.33],.071,umber,r2=.014)
            for i in range(14):
                self.jar([(-.273+i%7*.069)*L,(i//7-.5)*.762,self.deck],.81)
        if self.key=='grain':
            p=self.point(-1,1);p[1]=0
            self.string('sternpost',p+V([[.36,0,-.816],[0,0,0],[-.28,0,.85],[-.26,0,1.51],
                                      [.22,0,2.12],[1.21,0,2.17],[1.64,0,1.84]]),.201,umber,OAK,13)
            for i in range(6):
                self.bar('stern-fan',p+[-.12,0,1.35],p+[-.7+.216*i,0,2.65+.51*sin(i*.5)],.08,red,r2=.037)
            self.anchors()
            self.cabin(-.329*L,4.48,5.24,self.deck,2.68)
        if self.north:
            for j,s in enumerate([-1,1]):
                large=self.key=='carrack'
                x=L*(-.319 if s<0 else .349)
                h=self.h+.26*self.form.sheer
                wid=B*(.733 if s<0 else .607)
                length=L*(.254 if s<0 else .159)
                if large or s<0:
                    self.brick("castle-base",[x,0,(h+self.deck)*.5],[length*.964,wid*.997,h-self.deck+.013],self.timber(),OAK)
                    self.cabin(x,length,wid,h,2.32)
                    h+=2.32
                    if large and s<0:
                        self.cabin(x-.024*L,length*.757,wid*.9,h,1.99)
                        h+=1.99;wid*=.9;length*=.757;x-=.024*L
                    for k in (-1,1):
                        self.brick('battlement',[x,k*wid*.51,h+.39],[length+.31,.16,.83],V(self.form.paint)*1.31,OAK)
                        self.brick('battlement',[x+k*length*.5,0,h+.39],[.19,wid,.83],self.timber(),OAK)
                        for i in range(8):
                            self.brick('crenels',[x+(i-3.5)*length/8,k*wid*.51,h+.947],
                                       [length*.065,.184,.37],self.timber(),OAK)
                    self.mark('upper-'+str(j),x+.16*length,.192*wid,h+.09)
            self.beam('rudder',[-.502*L,0,self.h+1.4],[-.416*L,0,-self.d*.95],.25,1.154,umber)
            for s in (-1,1):
                for f in np.linspace(-.24,.23,10):
                    p=self.point(f*2,.72,s,.09);q=self.point(f*2,1,s,.1)
                    self.beam('outside-frames',p,q,.157,.198,umber)
                    if large:
                        q=self.point(f*2,.861,s,.079)
                        self.brick('ports',q,[.41,.147,.39],PITCH)
        if self.key not in ('lake','cog','carrack'):self.steering()

    def cabin(self,x,l,b,h,d):
        self.brick('companionway',[x,0,h+.5*d],[l,b,d],self.timber(),OAK)
        for s in [-1,1]:
            for x0 in np.linspace(x-.41*l,x+.41*l,6):
                self.brick('light', [x0,s*.502*b,h+.58*d],[.446,.102,.603],PITCH)
                self.brick('grille',[x0,s*.518*b,h+.58*d],[.051,.09,.612],HEMP)
            for z0 in np.linspace(h+.1,h+d-.14,5):
                self.brick('laths',[x,s*b*.50,z0],[l,.078,.068],umber)
        for i in range(10):
            self.brick('roof',[x,b*1.115*(i-4.5)/10,h],[l+.58,b*.111,.19],self.timber(),OAK)
            self.brick('roof',[x,b*1.115*(i-4.5)/10,h+d],[l+.58,b*.111,.18],self.timber(),OAK)

    def jar(self,p,r):
        p=V(p)
        c=self.r.uniform(.74,1.09)*V([.604,.236,.099])
        self.profile('amphorae',p,r*V([[.041,.005],[.077,.16],[.209,.58],[.221,.735],[.117,.808],
                      [.066,.84],[.063,1.022],[.091,1.03],[.09,1.067],[.045,1.066],[.044,.93]]),c,CLAY,n=10)
        for s in (-1,1):
            self.string('handles',p+r*V([[s*.15,0,.771],[s*.173,0,.863],[s*.153,0,1.],[s*.063,0,.989]]),
                        .02*r,c,CLAY,n=5)

    def spars(self):
        L=self.L;B=self.B
        if self.key=='lake':
            for x in (-1.88,.14,1.79):
                for s in [-1,1]:
                    y=self.point(2*x/L,1,s)[1]
                    self.bar('pins',[x,y,self.h-.03],[x,y,self.h+.209],.029,umber)
            for s in (-1,1):
                y=.79*s
                self.bar('stowed-oars',[-2.83,y,.63],[1.52,y,.63],.038,HEMP,OAK)
                self.beam('oar-blade',[1.32,y,.627],[2.63,y,.643],.184,.04,HEMP)
            self.coil([-1.16,0,self.deck+.04],.335)
            self.coil([.38,.284,self.deck+.46],.105)
            self.brick('creel',[-2.73,0,self.deck+.142],[.61,.605,.31],self.timber(),OAK)
            self.kit=[]
            return
        # mast step, height, square-sail breadth, sail drop and yard plan angle
        rigs={'grain':[(.038,.703,.599,.425,.933),(.347,.325,.25,.137,.835)],
              'trader':[(.010,.716,.685,.437,1.01)],
              'coaster':[(.011,.786,.524,.48,.972)],
              'cog':[(.014,1.02,.803,.621,1.231)],
              'carrack':[(.033,1.146,.656,.523,1.095),(.291,.865,.421,.381,1.192),
                         (-.241,.847,.334,.351,.373)]}
        kit=[]
        for j,(f,H,w,d,yaw0) in enumerate(rigs[self.key]):
            a=V([L*f,0.,self.deck])
            top=V([L*f,0.,L*H])
            rad=.0086*L*(1. if j==0 else .69)
            self.banded('mast',a,top,rad,self.timber(),ratio=.587)
            direction=V([cos(yaw0),sin(yaw0),0])
            peak=top-Z*L*(.287 if self.key=='carrack' and j!=2 else .083)
            if self.key=='carrack' and j==2:
                direction=unit(direction-Z*.715)
            for side in [-1,1]:
                for num in range(4 if self.north else 2):
                    P=a+V([-(.025+.031*num)*L,.394*B*side,self.h-self.deck])
                    self.line('shrouds',P,top-Z*L*(.099+.011*num),rad*.134,.023)
                    self.ball('deadeyes',P+Z*.21,[rad*.761,rad*.45,rad*.86],PITCH,8)
                if self.north:
                    for q in np.linspace(.044,.793,24):
                        base=a+V([0,.394*B*side,self.h-self.deck])
                        d0=base+X*(-.025*L);d1=base+X*(-.118*L)
                        self.bar('ratlines',d0*(1-q)+(top-Z*.099*L)*q,
                                 d1*(1-q)+(top-Z*.132*L)*q,.011,HEMP,n=4)
            for side in [-1,1]:
                p=V([side*.427*L,0,self.h+.42*self.form.sheer])
                self.line('stay',p,top-Z*.045*L,.00171*L,.006*L)
            if self.north:
                self.profile('top',top-Z*.077*L,[[.22,0],[.76,.52],[.893,.57],[.893,.745],[.33,.757]],
                             self.timber(),OAK,n=18)
            def yards(center,width,height,is_jib):
                center=center+X*rad*1.68
                self.banded('yard',center-direction*.546*width,center+direction*.546*width,rad*.67,umber,ratio=1.)
                for side in [-1,1]:
                    end=center+side*direction*.51*width
                    self.line('lifts',top-Z*.016*L,end,.00106*L,.0068*L)
                    for i in range(3):
                        loc=end-direction*(i*rad*.44*side)
                        self.bar('binding',loc,loc+direction*.41*rad,rad*.764,HEMP,n=8)
                kit.append((center,direction,width,height,is_jib))
            yards(peak,w*L,d*L,self.key=='coaster' or (self.key=='carrack' and j==2))
            if self.key=='carrack' and j!=2:
                yards(top-Z*.039*L,w*L*.608,.201*L,False)
        if self.key in ('grain','cog','carrack'):
            start=V([.298*L,0,self.deck])
            end=V([.688*L,0,self.h+.205*L])
            self.banded('bowsprit',start,end,.006*L,self.timber())
            self.line('bobstay',self.point(.999,.79),end,.00138*L,.003*L)
        for s in (-1,1):self.coil([-.035*L,s*B*.216,self.deck+.039],.052*B)
        self.kit=kit

    def canvas(self,seconds):
        t=seconds
        phi=2*pi*t/4
        wind=.5-.45*cos(phi-.46)+.055*sin(phi*2+.47)
        for j,(center,dir,w,h,triangular) in enumerate(self.kit):
            # The leeches, seams and sheets follow the same attachment points.
            def cloth(a,b):
                taper=1.-(.949 if triangular else .144)*b
                X0=a*w*.5*taper
                if triangular:X0=X0+b*.433*w
                p=center+X0[...,None]*dir-h*b[...,None]*Z
                pressure=.079+.196*wind
                fullness=(.045+.69*sin(b*pi*.783))*(1.-.67*a*a)
                crease=sin(15*a+1.84*b+.526*sin(phi-1.78*b))+.33*cos(33*a-b+.53*phi)
                depth=h*(pressure*fullness+.0135*crease*b+.013*b*sin(2.43*phi-2*b+7*a))
                p+=depth[...,None]*unit(np.cross(dir,Z))
                p[...,2]+=h*(.057*b*(1-a*a)+.048*wind*sin(b*1.65)*(1-a*a))
                return p
            a,b=np.meshgrid(lin(-1,1,34),lin(0,1,20))
            p=cloth(a,b)
            seams=.89+.092*cos(8.5*pi*a)+.028*sin(7.0*b+19*a)
            if self.key=='trader':
                dye=np.where((np.arange(35)//4%2)[None,:,None],V([.666,.167,.065]),V(cream))
            else:
                dye=V([.884,.83,.705]) if self.key!='cog' else V([.811,.633,.402])
            dye=dye*seams[...,None]
            dye[[-1]]*=.63
            dye[:,[0,-1]]*=.68
            if self.key=='cog':
                dye[[3,4,15]]*=V([.53,.18,.09])
            if self.key=='carrack':
                dye[[1,17]]*=V([.57,.29,.19])
            self.grid('sail',FLAX,p,a*w*.5,b*h,dye,False)
            for i in range(0,35,4):
                self.string('brails',p[:,i,:],max(.009,.00073*w),HEMP,n=4)
            for i in range(2,34,3):
                start=p[12,i];finish=start+V([.019*h,.011*h*sin(phi+i),-.071*h])
                self.bar('reef-points',start,finish,.00131*h,umber,n=4)
            for side in [-1,1]:
                clew=p[-1,0 if side<0 else -1]
                attach=V([-.10*self.L,.36*self.B*side,self.h+.05])
                attach[0]+=center[0]*.91
                u=lin(0,1,10)[:,None]
                line=clew*(1-u)+attach*u
                line+=u*(1-u)*self.L*(X*(.027*sin(phi-.93*u))-
                       Z*(.02+.061*(1-wind))+Y*side*.032*cos(phi*1.71-u*.982))
                self.string('sheet',line,.00146*self.L,HEMP,n=5)
                self.string('edge',p[:,0 if side<0 else -1,:],.00161*self.L,CORD,n=5)
            self.string('foot',p[-1],.00149*self.L,HEMP,n=5)

    def net(self,t):
        # Cast, spread, sink the lead line, then haul in by the centre rope.
        def ease(a,b):
            v=np.clip((t-a)/(b-a),0,1)
            return v*v*(3-2*v)
        cast=ease(.04,1.57)
        haul=ease(2.041,3.973)
        airborne=4*cast*(1-cast)
        spread=.113+.887*ease(.06,1.138)-.846*ease(2.039,3.111)
        depth=1.41*ease(1.205,2.07)*(1-ease(2.45,3.973))
        high=.925+.78*sin(pi*cast)+.34*airborne-.714*cast+.741*haul
        origin=V([1.50+.57*cast-.56*haul,-1.29-3.067*(cast-haul),high])
        u,v=np.meshgrid(lin(0,2*pi,33),lin(.042,1,12))
        radius=v*(1.65*spread)*(.97+.037*sin(7*u+2.3*v)+.037*sin(3*u+.74*t))
        p=origin+xyz(radius*cos(u+.28*v+.58*cast),radius*sin(u+.28*v+.58*cast),
                     -.33*v*(1-.48*cast)-depth*v+.109*v*sin(u*4+3*v+t*2)+.29*airborne*v*sin(u))
        for k in range(p.shape[1]-1):
            self.string('radial',p[:,k],.0055,HEMP,n=4)
        for k,row in enumerate(p):
            self.string('mesh',row,.014 if k==len(p)-1 else .0058,HEMP,n=4)
        for q in p[-1,::3]:
            self.ball('weights',q,[.041,.041,.051],PITCH,6)
        self.line('haul-rope',[.54,-.93,.865],origin,.012,.079,HEMP)

    def animate(self):
        # Bake only moving elements into sixteen targets, leaving the hull static.
        for j,t in enumerate(lin(0,4,16)):
            stage=Craft.__new__(Craft);Model.__init__(stage,850)
            for attr in ('L','B','h','key','kit'):setattr(stage,attr,getattr(self,attr))
            if self.key=='lake':stage.net(t)
            else:stage.canvas(t)
            for name,k,v,f,_ in stage.items():
                if not j:
                    self.add(name,k,(v,f));self.targets[name,k]=[]
                else:
                    assert np.array_equal(self.parts[name,k][0][1],f)
                    self.targets[name,k].append(v)

    def store(self):
        """A rectangular 300 x 50 x 30 enclosure with three full storeys."""
        L,B,H=self.L,self.B,self.d+self.h
        for s in (-1,1):
            key='open-side' if s<0 else 'far-side'
            for j in range(30):
                z=(j+.5)*H/30-self.d
                cuts=lin(-L/2,L/2,21)
                cuts[1:-1]+=self.r.uniform(-1.81,1.81,20)
                for a,b in zip(cuts[:-1],cuts[1:]):
                    wet=z<.14
                    c=self.timber(1.6)*(.47 if wet else .884)
                    if j==28 and abs(a)<L*.485 and abs(b)<L*.485:
                        self.brick(key,[(a+b)*.5,s*(B*.5-.24),z],[b-a,.13,.45],PITCH)
                        continue
                    self.brick(key,[(a+b)*.5,s*(B*.5-.171),z],[b-a-.016,.173,.442],
                               c,TAR if wet else OAK)
                for a in range(4):
                    self.brick('ends',[(L/2-.156)*s,(a-1.5)*(B-.34)/4,z],
                                   [.21,(B-.34)/4-.018,.442],self.timber(1.1)*(.52 if z<0 else 1.),
                                   TAR if z<0 else OAK)
            for x in np.linspace(-L*.5+.229,L*.5-.229,36):
                self.brick(key,[x,s*(B*.5-.113),self.h-H*.5],[.428,.225,H],self.timber(1.)*.66,OAK)
                for z in np.arange(-self.d+.35,self.h,2.16):
                    self.brick(key,[x,s*(B*.5-.038),z],[.13,.076,.132],PITCH)
            for y in np.linspace(-B*.5+.27,B*.5-.27,8):
                self.brick('ends',[s*(L*.5-.118),y,self.h-H*.5],[.236,.36,H],self.timber(1.)*.61,OAK)
        # Deck cuts and ramps align on alternating sides of the centre bay.
        for j in range(4):
            z=j*H/3-self.d
            if j==3:z-=.23
            name='cover' if j==3 else 'level-'+str(j+1)
            n=312
            for q in range(n):
                x=L*((q+.5)/n-.5)
                side=(-1)**j
                if 0<j<3 and -7<x<7:
                    strips=[(-B*.5+.17,side*3.36-1.42),(side*3.36+1.42,B*.5-.17)]
                else:strips=[(-B*.5+.17,B*.5-.17)]
                for y1,y2 in strips:
                    self.brick(name,[x,(y1+y2)*.5,z+.115],[L/n-.009,y2-y1,.23],self.timber(1.),OAK)
            if j==3:continue
            for i,x in enumerate(np.linspace(-64,64,22)):
                for y in [-7,0,7]:
                    self.brick('uprights',[x,y,z+2.25],[.35,.37,4.5],self.timber(),OAK)
                self.brick('joists',[x,0,z+4.097],[.38,B-.8,.35],self.timber(),OAK)
                if x< -5 or x>5:
                    for t in (-1,1):
                        for k in range(4):
                            self.brick('bins',[x,t*5.2,z+.41+k*.31],[.135,9.32,.293],self.timber(),OAK)
            if j<2:
                side=(-1)**(j+1)
                p=V([-6.86,side*3.36,z+.23]);q=V([6.86,side*3.36,z+4.73])
                self.beam('ramps',p,q,2.5,.17)
                for t in np.linspace(0.,1.,26):
                    self.brick('cleats',p*(1-t)+q*t+.102*Z,[.09,2.52,.073],PITCH)
            self.mark('passage-'+str(j+1),13.5,-.91,z+.23)
            self.brick('bench',[11.,1.04,z+.45],[1.68,.52,.44],self.timber(),OAK)
            self.mark('bench-'+str(j+1),11.,1.04,z+.67,True)
        for s in (-1,1):
            for z in [self.h-.34,self.h-4.49,.11]:
                self.brick('open-side' if s<0 else 'far-side',[0,s*(B*.5-.075),z],[L,.15,.275],umber,OAK)
        for j in range(2):
            self.brick('open-side',[17.6+2.13*j,-B*.5+.097,2.51],[2.10,.192,4.45],
                       self.timber(.59)*.568,OAK)
            for h in (1.16,3.94):
                self.brick('open-side',[17.6+2.13*j,-B*.5+.056,h],[1.97,.11,.21],PITCH)

    def harbour(self):
        self.L=16;self.B=6;self.h=1.41
        for row in range(7):
            z=(row+.5)*.44-1.67
            for i in range(33):
                x=(i-16)*1.43+row%2*.713
                self.solid('quay',CUT,[x,1.954,z],[1.41,1.32,.437],rough=.018,
                           c=stone*(.57 if z<.21 else self.r.uniform(.81,1.12)),n=3)
        self.brick('pier',[0,6.219,.02],[47,7.93,2.49],stone,CUT)
        for row in range(11):
            for i in range(32):
                x=(i-15.5)*1.44+.72*(row%2)
                self.brick('paving',[x,1.508+row*.769,1.327],[1.428,.759,.164],stone*self.r.uniform(.81,1.14),CUT)
        # Hourglass bollards and bights of rope.
        for x in [-16.,-9.,-4.,3.6,8.7,14.2]:
            self.profile('mooring-stones',[x,2.,1.393],[[.386,0],[.37,.26],[.259,.404],[.318,.662],
                        [.302,.712],[.023,.763]],stone,CUT,n=14)
            t=lin(.28,13.1,49)
            self.string('round-turn',xyz(x+.314*cos(t),2+.314*sin(t),1.737+.006*t),.033,HEMP)
            self.coil([x+.638,2.67,1.441],.55)
            self.line('end-of-rope',[x+.28,2.16,1.78],[x+.534,2.64,1.453],.035,.062)
        for x in (-12.,.05,7.4,16):
            for i in range(5):
                for j in range(4):
                    self.jar([x+(i-2)*.493+j%2*.137,3.444+j*.497,1.406],self.r.uniform(.88,1.05))
            for j in range(3):
                for i in range(2):
                    self.bale([x-3.38+i*1.053,3.624,1.73+.632*j])
            for i in range(7):
                self.ball('sacks',[x+1.68+(i%3)*.595,2.5+(i//3)*.84,1.576],[.318,.443,.22],
                          self.r.uniform(.62,1.)*V(cream),12,FLAX)
            for s in (-1,1):
                for j in (3.0,6.1):
                    self.bar('arbor',[x+1.46*s,j,1.411],[x+1.46*s,j,4.65],.073,umber,OAK)
            u,v=np.meshgrid(lin(-1,1,21),lin(-1,1,11))
            p=xyz(x+1.49*u,4.553+1.59*v,4.67-.41*(1-u*u)-.08*(1-v*v)+.024*cos(12*u))
            self.grid('suncloth',FLAX,p,u*1.5,v*1.53,cream if x<1 else red)
        for j in range(11):
            x=(j-5)*4
            h=self.r.uniform(3.48,5.18)
            self.brick('sheds',[x,8.462,1.4+h/2],[3.947,3.11,h],stone,CUT)
            self.brick('roof',[x,8.462,1.4+h],[4.05,3.6,.211],umber,OAK)
            self.brick('door',[x,6.881,2.595],[1.88,.134,2.376],umber,OAK)
            for s in (-1,1):self.brick('window',[x+s*1.322,6.86,3.92],[.509,.11,.685],PITCH)
        for x in (-17,4.75,11.46):
            self.brick('bench',[x,2.174,1.629],[1.218,.537,.44],self.timber(),OAK)
            self.mark('bench',x,2.174,1.849,True)
            self.mark('paving',x,3.01,1.409)
    def bale(self,p):
        self.brick('cases',p,[.957,1.13,.612],self.timber(.48),OAK)
        for s in [-1,1]:
            self.brick('bindings',V(p)+X*s*.304,[.064,1.161,.631],PITCH)
            self.brick('bindings',V(p)+Y*s*.367,[.988,.069,.631],PITCH)

def make(key,revision=2):
    m=Craft(key)
    if key=='box':m.store()
    elif key=='quay':m.harbour()
    else:
        m.hull();m.lateworks();m.spars();m.animate()
    if revision==2 and key in ('grain','trader','quay','box'):
        from refit import revise
        m.flush()
        revise(m)
    return m

def build(keys):
    (ROOT/'models').mkdir(exist_ok=True)
    marks={}
    for k in keys:
        m=make(k)
        m.save(k)
        marks[k]=m.people
    if len(marks)==len(FLEET)+1:
        (ROOT/'stations.json').write_text(json.dumps(marks,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':
    build(sys.argv[1:] or [*FLEET,'quay'])
