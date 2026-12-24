"""look.py: a test picture of ONE thing, in light that is really followed (Blender's Cycles, from the free `bpy` package).

    python look.py chair                                   the thing in chair.py, default knobs, by day
    python look.py chair '{"w":0.6,"slats":2}' --light evening
    python look.py sword --light night --close             nearer, for the faults
    python look.py towngate --place street --size 1920

--light  day | evening | night        --place  room | street (street for walls, gates, anything over 3 m)
--yaw    where we stand round the thing, degrees (default 32)      --pitch  how far we look down (default 20)
--close  frames a third of the thing  --at x,y,z  what the close picture looks at
--size   width in points (960)        --spp  rays a point (64)      --out file.jpg or .png     --seed  other wood, other knocks
--stuff '{"grip":["bone","#d8c8a4"]}'     another material or colour for a role, without touching the thing's file
--plain  no Blender: a grey picture by numpy alone, only to see the shape

The thing's file gives:  KNOBS (dict), form(**knobs) -> (parts, joints), and if it is not all wood STUFF: role -> (material, colour).
A part's role is part.role ('body' when nothing is said). BIG = 8 or so in the file of a wall or a gate (see base.py).
The light, the grain, the dirt in the joints come from here. NEVER paint light, shadow or age into the thing itself."""
import warnings; warnings.filterwarnings('ignore',category=DeprecationWarning)
import argparse,importlib,json,math,pathlib,sys,time
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import base as B
A=np.array

# ------------------------------------------------------------------ the net, ready for light
def split(V,F,Q,deg=32.):
    """points on a sharp border are doubled, so that light does not run round a corner"""
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); a=np.linalg.norm(n,axis=1); n=n/(a[:,None]+1e-20)
    G=F.copy(); X=[V]; W=[Q]; m=len(V); lim=math.cos(math.radians(deg)); at=[[] for _ in range(len(V))]
    N=np.zeros_like(V); np.add.at(N,F.ravel(),np.repeat(n*a[:,None],3,0)); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-20
    easy=np.ones(len(V),bool); np.logical_and.at(easy,F.ravel(),(np.repeat(n,3,0)*N[F.ravel()]).sum(1)>math.cos(math.radians(deg/2)))
    for t,k in zip(*np.nonzero(~easy[F])): at[F[t,k]].append((t,k))
    for i in np.flatnonzero(~easy):
        left=at[i]; first=True
        while left:
            g=[left[0]]; grow=True
            while grow:
                more=[z for z in left if z not in g and max(float(n[z[0]]@n[y[0]]) for y in g)>lim]; g+=more; grow=bool(more)
            left=[z for z in left if z not in g]
            if first: first=False; continue
            for t,k in g: G[t,k]=m
            X.append(V[i:i+1]); W.append(Q[i:i+1]); m+=1
    return np.vstack(X),G,np.vstack(W)
def marks(V,F,g):
    """for the materials: 0 a corner that is worn round, 1 a hollow, 2 and 3 where in the thickness of the stick this point lies"""
    N=B.normals(V,F); g=g/np.linalg.norm(g); S=np.linalg.svd(g[None])[2][1:]; flat=np.max(np.abs(np.c_[N@g,N@S[0],N@S[1]]),1); t=np.clip((.995-flat)/.14,0,1)
    if (t>.3).mean()>.85: t=t*0
    e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); e=np.vstack([e,e[:,::-1]]); d=V[e[:,1]]-V[e[:,0]]; l=np.linalg.norm(d,axis=1)+1e-9; h=np.zeros(len(V)); w=np.zeros(len(V))
    np.add.at(h,e[:,0],(d*N[e[:,0]]).sum(1)/l**2); np.add.at(w,e[:,0],1/l); h=np.clip((h/np.maximum(w,1e-9)-.06)/.30,0,1); c=V-.5*(V.max(0)+V.min(0)); return np.c_[t,h,c@S[0],c@S[1]]

# ------------------------------------------------------------------ materials
def lin(h): h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return [((x+.055)/1.055)**2.4 if x>.04 else x/12.92 for x in c]
class Nodes:
    """a few words for a tree of shader nodes"""
    def __init__(s,name):
        import bpy; s.m=bpy.data.materials.new(name); s.t=s.m.node_tree; s.t.nodes.clear(); s.b=s('BsdfPrincipled'); o=s('OutputMaterial'); s.t.links.new(s.b.outputs[0],o.inputs[0])
    def __call__(s,kind,**k):
        n=s.t.nodes.new('ShaderNode'+kind); [setattr(n,a,v) for a,v in k.items()]; return n
    def put(s,sock,v): s.t.links.new(v,sock) if hasattr(v,'bl_idname') else setattr(sock,'default_value',v)
    def f(s,op,a,b=None): n=s('Math',operation=op); s.put(n.inputs[0],a); b is None or s.put(n.inputs[1],b); return n.outputs[0]
    def mul(s,a,b): return s.f('MULTIPLY',a,b)
    def add(s,a,b): return s.f('ADD',a,b)
    def sub(s,a,b): return s.f('SUBTRACT',a,b)
    def top(s,a,b): return s.f('MAXIMUM',a,b)
    def step(s,a,lo,hi): n=s('MapRange',interpolation_type='SMOOTHSTEP'); s.put(n.inputs[0],a); n.inputs[1].default_value=lo; n.inputs[2].default_value=hi; return n.outputs[0]
    def mix(s,f,a,b,how='MIX'):
        n=s('Mix',data_type='RGBA',blend_type=how); s.put(n.inputs[0],f)
        for i,c in((6,a),(7,b)): s.put(n.inputs[i],(*[min(1.,x) for x in c[:3]],1.) if isinstance(c,(list,tuple)) else c)
        return n.outputs[2]
    def vec(s,x,y,z): n=s('CombineXYZ'); [s.put(n.inputs[i],v) for i,v in enumerate((x,y,z))]; return n.outputs[0]
    def noise(s,v,scale,detail=3.,rough=.55): n=s('TexNoise'); s.put(n.inputs['Vector'],v); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; return n.outputs[0]
    def read(s,name): a=s('Attribute'); a.attribute_name=name; q=s('SeparateXYZ'); s.t.links.new(a.outputs['Vector'],q.inputs[0]); return (*q.outputs,a.outputs['Alpha'])
    def pos(s): return s('NewGeometry').outputs['Position']
    def bump(s,h,dist,strength=1.,on=None):
        n=s('Bump'); s.put(n.inputs['Height'],h); n.inputs['Distance'].default_value=dist; n.inputs['Strength'].default_value=strength; on is None or s.put(n.inputs['Normal'],on); return n.outputs['Normal']
    def done(s,**k):
        for a,v in k.items(): s.put(s.b.inputs[a.replace('_',' ')],(*v[:3],1.) if isinstance(v,(list,tuple)) else v)
        return s.m
    def dirt(s,big): far=s.read('grain')[2]; return s.top(s.step(far,.006*big,.0012*big),s.read('mark')[1])      # dark where another part is near, and in every hollow
def wood(name,col,big):
    """the rings of the tree go through the whole stick: long flames on the face, lines on the side, arcs on the sawn end"""
    s=Nodes(name); c=lin(col); a,_,_,_=s.read('grain'); t,h,b_,c_=s.read('mark'); p=s.pos(); board=s.f('FLOOR',s.f('DIVIDE',a,4.)); al=s.sub(a,s.mul(board,4.)); w=s('TexWhiteNoise',noise_dimensions='1D'); s.put(w.inputs['W'],board); q=s('SeparateXYZ'); s.put(q.inputs[0],w.outputs['Color']); r1,r2,r3=q.outputs
    bend=s.noise(s.vec(s.mul(al,1.6),s.add(s.mul(b_,5.),s.mul(board,7.1)),s.mul(c_,5.)),1.); y=s.add(b_,s.sub(s.mul(r1,.09),.045)); z=s.add(c_,s.add(.03,s.mul(r2,.07))); r=s.add(s.f('SQRT',s.add(s.mul(y,y),s.mul(z,z))),s.mul(bend,.034))
    f=s.f('FRACT',s.add(s.mul(r,300.),s.mul(s.noise(s.vec(s.mul(r,55.),board,3.),1.,2.),2.6))); ring=s.mul(s.mul(s.step(f,.10,.90),s.step(f,1.,.90)),s.add(.15,s.mul(s.step(s.noise(s.vec(s.mul(al,3.),s.mul(b_,30.),s.add(board,s.mul(c_,30.))),1.),.35,.65),.70))); fib=s.noise(s.vec(s.mul(al,9.),s.mul(b_,900.),s.mul(c_,900.)),1.,3.,.6); cloud=s.noise(p,5.5,4.,.6)
    b=s.mix(s.mul(ring,.55),[x*1.42 for x in c],[x*.45 for x in c]); b=s.mix(.3,b,s.mix(s.step(fib,.3,.7),[.55]*3,[1.]*3),'MULTIPLY'); tone=s.add(.72,s.mul(r3,.28)); b=s.mix(1.,b,s.vec(tone,tone,tone),'MULTIPLY'); b=s.mix(.6,b,s.mix(s.step(cloud,.3,.72),[.5,.48,.47],[1.,1.,1.]),'MULTIPLY')
    e=s.mul(t,s.step(s.noise(p,16.,4.),.36,.58)); b=s.mix(s.mul(e,.42),b,[x*1.45+.02 for x in c]); b=s.mix(s.mul(s.dirt(big),.88),b,[x*.07 for x in c])
    return s.done(Base_Color=b,Roughness=s.sub(s.add(.34,s.mul(s.step(cloud,.3,.75),.32)),s.mul(e,.08)),Specular_IOR_Level=.42,Normal=s.bump(s.add(s.mul(ring,.35),s.mul(fib,.5)),.0004,.9,s.bump(s.noise(p,13.,2.),.0022,.7)))
def metal(name,col,big,old,rough,rust=.0):
    """bright where it is rubbed, dull and dark in the hollows, never one even shine"""
    s=Nodes(name); c=lin(col); p=s.pos(); n=s.noise(p,14.,4.); fine=s.noise(p,190.,4.,.65); d=s.top(s.dirt(big),s.mul(s.step(n,.50,.74),.45)); d=s.top(d,s.mul(s.step(fine,.58,.72),.35)); e=s.mul(s.read('mark')[0],s.step(s.noise(p,33.),.45,.65)); ho=s.noise(s.vec(*[s.mul(q,k) for q,k in zip(s.read('mark')[2:],(900.,900.))],s.mul(s.read('grain')[0],25.)),1.)
    b=s.mix(s.mul(n,.5),c,[x*.72 for x in c]); b=s.mix(s.mul(d,.8),b,lin(old)); sp=s.mul(s.step(s.noise(p,46.,5.,.7),.62-.2*rust,.76-.2*rust),min(1.,rust*2)); b=s.mix(sp,b,lin('#5a2f18')); b=s.mix(s.mul(e,.35),b,[x*1.35 for x in c])
    me=s.sub(1.,s.top(s.mul(d,.5),sp)); ro=s.add(s.add(rough,s.mul(n,.18)),s.add(s.mul(d,.22),s.mul(sp,.3))); return s.done(Base_Color=b,Metallic=me,Roughness=ro,Normal=s.bump(ho,.00006,.6,s.bump(fine,.0003,.5,s.bump(s.noise(p,26.,2.),.0012,.5))))
def iron(name,col,big): return metal(name,col,big,'#2a211b',.30,.22)
def steel(name,col,big): return metal(name,col,big,'#3a332c',.20,.05)
def bronze(name,col,big): return metal(name,col,big,'#33291a',.24)
def gold(name,col,big): return metal(name,col,big,'#3a1f0c',.18)
def dull(name,col,big,rough=.6,pit=0.,grainy=60.,relief=.0012,spec=.35):
    """leather, bone, clay: colour in clouds, dirt in the hollows, light corners"""
    s=Nodes(name); c=lin(col); p=s.pos(); n=s.noise(p,9./big,5.,.6); g=s.noise(p,grainy,4.,.62); e=s.mul(s.read('mark')[0],s.step(s.noise(p,20./big),.4,.6)); b=s.mix(s.step(n,.3,.7),[x*.62 for x in c],[x*1.15 for x in c]); b=s.mix(s.mul(s.step(g,.5,.7),.35),b,[x*.55 for x in c]); b=s.mix(s.mul(e,.35),b,[x*1.5+.01 for x in c]); b=s.mix(s.mul(s.dirt(big),.8),b,[x*.14 for x in c])
    return s.done(Base_Color=b,Roughness=s.add(rough,s.mul(g,.2)),Specular_IOR_Level=spec,Normal=s.bump(g,relief,.8,s.bump(n,relief*5*big,.4)))
def leather(name,col,big): return dull(name,col,big,.48,0.,240.,.0006,.45)
def bone(name,col,big): return dull(name,col,big,.34,0.,60.,.0002,.5)
def clay(name,col,big): return dull(name,col,big,.80,0.,120.,.0010,.18)
def stone(name,col,big,soft=False):
    """a colour of its own for every stone (from the number of the part), layers, pits, rain streaks, earth splashed up from the ground"""
    s=Nodes(name); c=lin(col); p=s.pos(); q=s('SeparateXYZ'); s.put(q.inputs[0],p); x,y,z=q.outputs; w=s('ObjectInfo').outputs['Random']; k=1./big; own=s.f('FRACT',s.mul(w,7.31)); large=s.noise(p,.9,5.,.62); mid=s.noise(p,7.,5.,.62); fine=s.noise(p,46.,5.,.68); pit=s.step(s.noise(p,75.,3.,.6),.60,.68); e=s.read('mark')[0]
    b=s.mix(w,[v*.70 for v in c],[v*1.16 for v in c]); b=s.mix(s.mul(s.step(own,.62,.95),.40),b,[v*m for v,m in zip(c,(.92,.70,.48))]); b=s.mix(s.mul(s.step(mid,.46,.62),.45),b,[v*m for v,m in zip(c,(.66,.60,.52))]); b=s.mix(s.mul(s.step(large,.48,.64),.45),b,[v*m for v,m in zip(c,(.50,.47,.43))]); b=s.mix(s.mul(s.step(fine,.42,.62),.20),b,[v*.55 for v in c]); b=s.mix(s.mul(pit,.0 if soft else .5),b,[v*.25 for v in c]); b=s.mix(s.mul(e,.22),b,[v*1.24 for v in c])
    b=s.mix(s.mul(s.dirt(big),.78),b,[v*m for v,m in zip(c,(.22,.17,.115))]); wet=s.mul(s.step(s.add(z,s.mul(mid,.05*big)),.09*big,.01*big),.6); b=s.mix(wet,b,[v*m for v,m in zip(c,(.42,.35,.27))])
    return s.done(Base_Color=b,Roughness=s.add(.80,s.mul(fine,.2)),Specular_IOR_Level=.22,Normal=s.bump(s.sub(fine,s.mul(pit,0. if soft else .8)),.0042 if not soft else .003,.85,s.bump(mid,.012,.55)))
def brick(name,col,big): return stone(name,col,big,True)
def plaster(name,col,big=1.):
    s=Nodes(name); c=lin(col); p=s.pos(); large=s.noise(p,.9,4.,.6); mid=s.noise(p,5.,5.,.62); fine=s.noise(p,120.); b=s.mix(s.step(large,.3,.7),[x*.70 for x in c],[x*1.08 for x in c]); b=s.mix(s.mul(s.step(mid,.35,.75),.34),b,[x*.66 for x in c]); return s.done(Base_Color=b,Roughness=.9,Specular_IOR_Level=.2,Normal=s.bump(fine,.0014,.6,s.bump(mid,.016,.7,s.bump(large,.05,.6))))
earth=plaster
MADE=dict(wood=(wood,'#7a5236'),iron=(iron,'#8a8580'),steel=(steel,'#a9a7a3'),bronze=(bronze,'#b98a4a'),gold=(gold,'#d6a24a'),leather=(leather,'#5a3420'),bone=(bone,'#d8c9a8'),clay=(clay,'#b5835a'),stone=(stone,'#cdbb96'),brick=(brick,'#a98660'),plaster=(plaster,'#cdbb9c'))

# ------------------------------------------------------------------ light and camera
def scene(parts,about,stuff,o,big):
    import bpy,mathutils; V3=mathutils.Vector; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; made={}
    def mesh(name,V,F,m,at=None):
        g=bpy.data.meshes.new(name); g.from_pydata(V.tolist(),[],F.tolist()); g.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); g.materials.append(m)
        for k,q in(at or {}).items(): g.attributes.new(k,'FLOAT_COLOR','POINT').data.foreach_set('color',q.astype(np.float32).ravel())
        x=bpy.data.objects.new(name,g); sc.collection.objects.link(x); return x
    roles=about.get('roles') or ['body']*len(parts); lo=np.min([v.min(0) for v,_,_ in parts],0); hi=np.max([v.max(0) for v,_,_ in parts],0)
    for i,((V,F,x),r,g) in enumerate(zip(parts,roles,about['grain'])):
        kind,col=(stuff.get(r) or stuff.get('body') or ('wood',None)); kind,col=kind,col or MADE[kind][1]
        if (kind,col) not in made: made[kind,col]=MADE[kind][0](f'{kind}{len(made)}',col,big)
        v,f,q=split(V,F,x['q']); mesh(f'part{i}',v,f,made[kind,col],dict(grain=np.c_[q,np.ones(len(q))],mark=marks(v,f,A(g,float))))
    street=o.place=='street'; wide=float(max(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])); u=max(wide,.25); m=.5*(lo+hi)
    r=30*u; mesh('ground',A([[-r,-r,0],[r,-r,0],[r,r,0],[-r,r,0.]]),A([[0,1,2,3]]),earth('earth','#a8946f'))
    if not street: d=lo[1]-1.1*u; mesh('wall',A([[-r,d,0],[r,d,0],[r,d,r],[-r,d,r]]),A([[0,1,2,3]]),plaster('wallstuff','#cdbb9c'))
    # we stand at +y and look towards -y; the sun and the lamp stand on our right (-x)
    def lamp(name,kind,**k): l=bpy.data.lights.new(name,kind); [setattr(l,a,v) for a,v in k.items()]; x=bpy.data.objects.new(name,l); sc.collection.objects.link(x); return x
    W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; bg=[n for n in W.node_tree.nodes if n.type=='BACKGROUND'][0]; sky,k={'day':((.72,.86,1.),.55),'evening':((.62,.72,1.),.16),'night':((.30,.42,.80),.012)}[o.light]; bg.inputs[0].default_value=(*sky,1); bg.inputs[1].default_value=k
    if o.light!='night':
        high,round_,e,col=(48,-38,4.2,(1.,.95,.86)) if o.light=='day' else (13,-62,3.4,(1.,.66,.36)); h_,a_=math.radians(high),math.radians(90-round_); to=V3((math.cos(h_)*math.cos(a_),math.cos(h_)*math.sin(a_),math.sin(h_))); lamp('sun','SUN',energy=e,angle=math.radians(.9),color=col).rotation_euler=to.to_track_quat('Z','Y').to_euler()
    else: s_=u if u<3 else u*.6; x=lamp('fire','POINT',energy=45*s_*s_,shadow_soft_size=.02*s_,color=(1.,.55,.22)); x.location=(m[0]-1.05*s_,hi[1]+.55*s_,lo[2]+(1.0*s_ if u<3 else 2.4))
    cam=bpy.data.cameras.new('c'); c=bpy.data.objects.new('c',cam); sc.collection.objects.link(c); sc.camera=c; cam.lens=60; cam.sensor_width=36; cam.clip_end=4000
    y_,p_=math.radians(o.yaw),math.radians(o.pitch if o.pitch is not None else (3 if street else 20)); out=A([math.sin(y_)*math.cos(p_),math.cos(y_)*math.cos(p_),math.sin(p_)]); right=np.cross(-out,[0,0,1.]); right/=np.linalg.norm(right); up=np.cross(right,-out); C=A([[x,y,z] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])]); tan=18/60.
    mid=A([float(q) for q in o.at.split(',')]) if o.at else m; q=C-mid; need=max(np.max(np.abs(q@right)/tan+q@out),np.max(np.abs(q@up)/(tan*9/16)+q@out))*1.18
    if o.close: need/=3.
    e=mid+out*need; e[2]=max(e[2],.02); c.location=e; c.rotation_euler=(V3(mid.tolist())-V3(e.tolist())).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES'; q=sc.cycles; q.samples=o.spp; q.use_denoising=True; q.denoiser='OPENIMAGEDENOISE'; q.max_bounces=6; q.sample_clamp_indirect=4.; q.seed=7; R=sc.render; R.resolution_x,R.resolution_y,R.resolution_percentage=o.size,o.size*9//16,100; R.image_settings.file_format='JPEG' if o.out.lower().endswith(('.jpg','.jpeg')) else 'PNG'; R.image_settings.quality=90; [setattr(R,a,False) for a in dir(R) if a.startswith('use_stamp_')]; R.filepath=str(pathlib.Path(o.out).resolve())
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure={'day':0.,'evening':.35,'night':0.}[o.light]
    bpy.ops.render.render(write_still=True)
def plain(parts,o):
    """no Blender: triangles, one light, grey. For the shape only"""
    import struct,zlib; W,H=o.size,o.size*9//16; V=np.vstack([v for v,_,_ in parts]); n=np.cumsum([0]+[len(v) for v,_,_ in parts]); F=np.vstack([f+k for (_,f,_),k in zip(parts,n)]); y,p=math.radians(o.yaw),math.radians(20 if o.pitch is None else o.pitch); out=A([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]); r=np.cross(-out,[0,0,1.]); r/=np.linalg.norm(r); up=np.cross(r,-out); Q=np.c_[V@r,V@up,V@out]; k=min(W/np.ptp(Q[:,0]),H/np.ptp(Q[:,1]))*.88; X=(Q[:,0]-.5*(Q[:,0].max()+Q[:,0].min()))*k+W/2; Y=H/2-(Q[:,1]-.5*(Q[:,1].max()+Q[:,1].min()))*k
    N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-20; L=A([-.5,.55,.67]); s=np.clip(N@L,0,1)*170+55; D=np.full((H,W),-1e9); P=np.full((H,W),30.)
    for i in np.flatnonzero(N@out>0):
        a,b,c=F[i]; x0,x1=int(max(0,min(X[a],X[b],X[c]))),int(min(W-1,max(X[a],X[b],X[c]))+1); y0,y1=int(max(0,min(Y[a],Y[b],Y[c]))),int(min(H-1,max(Y[a],Y[b],Y[c]))+1); d=(Y[b]-Y[c])*(X[a]-X[c])+(X[c]-X[b])*(Y[a]-Y[c])
        if abs(d)<1e-12 or x1<=x0 or y1<=y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); u=((Y[b]-Y[c])*(gx-X[c])+(X[c]-X[b])*(gy-Y[c]))/d; v=((Y[c]-Y[a])*(gx-X[c])+(X[a]-X[c])*(gy-Y[c]))/d; z=u*Q[a,2]+v*Q[b,2]+(1-u-v)*Q[c,2]; ok=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(z>D[y0:y1,x0:x1]); D[y0:y1,x0:x1][ok]=z[ok]; P[y0:y1,x0:x1][ok]=s[i]
    raw=b''.join(b'\0'+row.tobytes() for row in P.astype(np.uint8)); ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); pathlib.Path(o.out).write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',W,H,8,0,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('thing'); a.add_argument('knobs',nargs='?',default='{}'); a.add_argument('--light',choices=('day','evening','night'),default='day'); a.add_argument('--place',choices=('room','street'),default='room'); a.add_argument('--yaw',type=float,default=32); a.add_argument('--pitch',type=float); a.add_argument('--close',action='store_true'); a.add_argument('--at'); a.add_argument('--size',type=int,default=960); a.add_argument('--spp',type=int,default=64); a.add_argument('--seed',type=int,default=1); a.add_argument('--wear',type=float,default=.5); a.add_argument('--stuff',default='{}'); a.add_argument('--out'); a.add_argument('--plain',action='store_true')
    o=a.parse_args(); M=importlib.import_module(o.thing); big=float(getattr(M,'BIG',1.)); o.out=o.out or f'{o.thing}_{o.light}.png'; t=time.time(); q=B.make(o.thing,M.form,json.loads(o.knobs),wear=o.wear,seed=o.seed,big=big); parts,about=B.read(q); print(q.name,len(parts),'parts',about['sides'],'triangles',f'{time.time()-t:.1f} s')
    if o.plain: plain(parts,o)
    else: scene(parts,about,{**getattr(M,'STUFF',{}),**json.loads(o.stuff)},o,big)
    print(o.out,f'{time.time()-t:.1f} s')
