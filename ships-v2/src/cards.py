"""Recreate a ship or a wharf and place a figure in design coordinates."""
from measure import *
from vessels import make,FLEET
from plates import SHOTS,L
from ast import parse, literal_eval, Name, Call
import json
from numpy import cos,sin

INDEX={
    'trader':('縞帆の商船',['商船','縞帆','trader'],'12','マストの立つ甲板'),
    'grain':('穀物船',['麦袋','穀物船','grain ship'],'11','船尾楼と船倉'),
    'quay':('石の岸',['港','係留','quay'],'13','荷を下ろす場所と家の入口'),
    'box':('三層の箱舟',['箱舟','木造','ark'],'3a','貯蔵室と長い通路')
}
def part(key='trader',level=1):
    if key not in INDEX or level not in (range(1,4) if key=='box' else [1]):raise ValueError()
    m=make(key)
    m.level=level
    if key=='box':m.people=m.people[(level-1)*2:level*2]
    return m

def ground(obj,x,y):
    """The local walking surface beneath each mark. Coordinates on seats
    intentionally return the seat itself. Use the specified level on the ark."""
    marks=obj.people
    z=min(marks,key=lambda a:(a['xyz_m'][0]-x)**2+(a['xyz_m'][1]-y)**2)['xyz_m'][2]
    mount(obj.key)
    d=ray([[x,y,z+.18]],[0,0,-1])[0]
    if d>1.:raise ValueError('outside marked surface')
    return float(z+.18-d)

def build():
    for key,(ja,words,label,says) in INDEX.items():
        p=np.vstack([p for _,_,p,f in meshdata(key)])
        dims=np.ptp(p,axis=0).round(5).tolist()
        for level in range(1,4 if key=='box' else 2):
            obj=part(key,level)
            suffix='-'+str(level) if key=='box' else ''
            name=key+suffix
            if key=='box':label='3'+'abc'[level-1]
            _,eye,look,fov,mode,*_=SHOTS[label]
            lens=18/np.tan(np.deg2rad(fov/2))
            card=dict(name=name,ja=ja+suffix,words=words,kind='place' if key=='quay' else 'prop',
                module='src/cards.py',call=f'part(key={key!r},level={level})',
                world='bible',hours=['day','night'] if key!='quay' else ['day'],
                size_m=dims,ground='ground(obj,x,y) -> z',stand=[],seat=[],
                views=[dict(eye=eye,look=look,lens=round(float(lens),5),hour='day',says=says)],
                light=dict(sun=unit(V(L[mode][0])).tolist()),
                never=['波に乗った姿勢に静止時の座標を直接足さない','実船の設計には使わない'])
            card['from']='同梱の数式とメッシュ。出典と参照条件は資料.md'
            for row in obj.people:
                x,y,z=V(row['xyz_m']).round(6).tolist()
                angle=0 if row['forward_x']==1 else 180
                if row['action']=='sit':card['seat'].append([x,y,z,angle])
                else:card['stand'].append([x,y,angle])
            (ROOT/(name+'.part.json')).write_text(json.dumps(card,ensure_ascii=False,indent=2)+'\n')

def figure(pos,angle):
    # Metre-height landmark mannequin with two 22 cm soles, knees, shoulders and crown.
    a=np.deg2rad(angle)
    feet=V([[x,s*.096+y,0] for x in [-.11,0,.11] for s in [-1,1] for y in [-.031,.031]])
    body=V([[0,-.096,.476],[0,.096,.476],[0,0,.94],[0,.19,1.397],[0,-.19,1.397],[0,0,1.7]])
    pts=np.vstack([feet,body])@V([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])+pos
    return pts

def verify():
    files=sorted(ROOT.glob('*.part.json'))
    assert len(files)==6
    for path in files:
        card=json.loads(path.read_text())
        c=parse(card['call'],mode='eval').body
        assert card['module']=='src/cards.py' and isinstance(c,Call) and isinstance(c.func,Name) and c.func.id=='part' and not c.args
        obj=part(**{kw.arg:literal_eval(kw.value) for kw in c.keywords})
        assert card['name']==path.name[:-10]
        assert np.allclose(card['size_m'],np.ptp(np.vstack([p for _,_,p,f in meshdata(obj.key)]),axis=0))
        assert len(obj.people)==len(card['stand'])+len(card['seat'])
        for kind in ['stand','seat']:
            for x,y,*extra in card[kind]:
                station=next(a for a in obj.people if np.allclose(a['xyz_m'][:2],[x,y]))
                z=station['xyz_m'][2]
                if kind=='seat':assert abs(z-extra[0])<1.e-5
                assert abs(z-ground(obj,x,y))<.01
                man=figure([x,y,z],extra[-1])
                assert np.isclose(np.ptp(man[:,2]),1.7)
                err=max(abs(ray(man[:12]+[0,0,.12],[0,0,-1])-.12))
                assert err<.01,(obj.key,x,y,err)
                height=min(ray(man[:12]+[0,0,.01],[0,0,1]))
                assert height>1.69,(obj.key,x,y,height)
                yield card['name'],kind,'sole_mm',round(1000*float(err),5)
        for v in card['views']:
            eye=V(v['eye']);d=unit(V(v['look'])-eye)
            r=unit(np.cross(d,[0,0,1]))
            directions=V([d+18/v['lens']*(x*r+.5625*y*np.cross(r,d)) for x in [-1,0,1] for y in [-1,0,1]])
            paths=ray(eye,directions)
            drop=ray([eye],[0,0,-1])[0]
            assert min(paths)>.32 and paths[4]>2.8 and abs(drop-1.6)<.001,(v,paths,drop)
            yield card['name'],'view','centre_depth_m',round(float(paths[4]),4)

if __name__=='__main__':
    build()
    for row in verify():print(*row)
