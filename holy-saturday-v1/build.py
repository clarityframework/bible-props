"""Export five independently replaceable settings and their placement cards."""
from pathlib import Path
import json
from show import VIEWS
from places import *
from export import GLB
from view import direction

PARTS={'room':(room,16,'戸を閉じた食卓',['空席','かんぬき','barred door'],['meal','latch','lamp']),
       'herbs_board':(herbs_board,12,'香料の調合台',['すり鉢','香油','袋','mortar','spice'],['mix','mortar']),
       'tomb':(tomb,64,'封をした墓の前庭',['石','封','たき火','seal','tomb'],['garden','stamp']),
       'lane':(lane,35,'店じまいの坂',['戸','坂道','灯','shutters','oil lamp'],['shops','stall']),
       'hill':(hill,48,'神殿の丘の遠景',['東の丘','遠景','temple','skyline'],['ridge'])}
CAPTIONS=['食卓と空席','戸とかんぬき','油灯だけの寄り','台と乳鉢','香料と袋','円盤と交代の場所','粘土とひも','閉じた店','窓の灯','列柱と本殿']
def card(name,s):
    f,seed,ja,words,labels=PARTS[name]
    hours={'room':['dusk','night'],'lane':['night','dusk'],'tomb':['day','night','dusk'],
           'herbs_board':['dusk','night'],'hill':['day','dusk','night']}[name]
    mode={'dusk':'start','night':'blue','day':'day'}[hours[0]]
    views=[]
    for i,key in enumerate(labels):
        _,eye,look,fov,_=VIEWS[key]
        ind=[k for *_,keys in PARTS.values() for k in keys].index(key)
        hour='night' if key in ['lamp','stall'] else 'dusk' if key=='stamp' else hours[0]
        views.append(dict(eye=list(eye),look=list(look),lens=round(18/np.tan(np.deg2rad(fov/2)),6),
                          hour=hour,says=CAPTIONS[ind]))
    return dict(name=name,kind='place',ja=ja,words=words,module='places.py',
               call=f'{name}(seed={seed})',world='bible',hours=hours,
               size_m=np.ptp(np.concatenate([p.p for p in s.parts]).astype(float),axis=0).round(6).tolist(),
               ground=f"ground('{name}',x,y) -> z",stand=s.stand,seat=s.seat,views=views,
               light={'lamps':[list(p) for p in s.lights],'sun':direction(mode).tolist()},
               never=['考古学的な確定図として使わない','遠景の建物を接写しない'] if name=='hill' else
                      ['実際の配置を確定する証拠には使わない'],
               **{'from':'数式生成。条件と座標は SOURCES.md、利用条件は LICENSE'})
if __name__=='__main__':
    folder=Path('assets')
    folder.mkdir(exist_ok=True)
    for name,(f,seed,*_) in PARTS.items():
        s=f(seed)
        p=folder/(name+'.glb')
        q=p.with_suffix('.new')
        GLB(s).write(q)
        q.replace(p)
        Path(name+'.part.json').write_text(json.dumps(card(name,s),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
