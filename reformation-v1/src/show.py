from view import *
from objects import ITEMS,X
L[3]=[[-.96,.29,.82],[1.25,1.052,.793],[.447,.413,.389],[.23,.315,.54],[.75,.9,1.2],.78,.005]
def aim(name,eye,at,deg,mode=4,files=None):
    shots[name]=(files or [name.split('-')[0]],eye,at,deg,mode)
for key,z,reach in zip(ITEMS,[.005,.132,.176,.152,.044,.006,.03,.048],[.136,.48,.56,.512,.155,.214,.336,.642]):
    for i in (0,1):
        pos=V([.338 if key=='chain' and not i else (.119 if key=='chain' else .0),.013 if key=='spectacles' else 0,z])
        dirs=[[.42,-1.26,.544],[-.77,-.601,1.111]]
        if key in ['letter','spectacles','chain','pocket']:dirs=[[-.06,-.76,1.223],[.51,-1.133,.601]]
        eye=pos+V(dirs[i])*reach
        a,b=([74,62] if key=='chain' else [58,57])
        if key=='chain' and i:eye=pos+V(dirs[i])*.421
        if key=='quill':eye+=X*.077+V([0,.053,.079]);pos+=X*.043
        aim(key+'-'+str(i),eye,pos,[a,b][i],3,[key,'desk'])
aim('en',[-.003,-.09,.7],[0,0,0],63,3,['pages'])
aim('de',[1.097,-.09,.7],[1.1,0,0],63,3,['pages'])
aim('en-detail',[0,-.112,.429],[0,.055,0],51,3,['pages'])
aim('de-detail',[1.101,-.123,.424],[1.1,.055,0],51,3,['pages'])
def plates(path,keys,w=576,aa=2,ao=4):
    path.mkdir(exist_ok=True,parents=True)
    for key in keys:
        a=picture(key,w,aa,ao,frame.get(key,0))
        Image.fromarray(a).save(path/(key+'.jpg'),quality=95,subsampling=0)
        print(key,flush=True)
aim('shop-0',[-2.81,-3.46,1.71],[.12,-.228,1.467],71,4,['shop','press'])
aim('shop-1',[2.93,-2.6,2.235],[-.644,.05,1.418],83,4,['shop','press'])
aim('case',[2.32,-.673,1.835],[1.87,.307,.979],67,4,['shop'])
aim('press-0',[-1.73,-2.96,1.51],[0,-.345,1.211],82,4,['shop','press'])
aim('press-1',[-.963,-1.919,1.427],[0,-.936,1.082],58,4,['shop','press'])
aim('cell-0',[1.38,-2.153,1.603],[-.384,.471,1.22],78)
aim('cell-1',[-1.673,-1.89,1.32],[.12,.74,1.186],80)
aim('lecture-0',[2.694,-3.83,2.197],[-.3,1,1.214],71)
aim('lecture-1',[-2.78,-.455,1.72],[.084,1.707,1.541],75)
aim('tower-0',[1.279,-2.36,1.643],[-.361,.688,1.228],74)
aim('tower-1',[-1.363,-.811,1.65],[-.577,.458,.893],63)
aim('supper-0',[2.631,-2.93,1.53],[-.284,.273,1.181],78)
aim('supper-1',[-2.84,-1.71,1.778],[.46,.12,.867],66)
aim('gaol-0',[1.58,-2.12,1.436],[-.41,.47,1.118],85)
aim('gaol-1',[-1.56,-2.094,1.268],[.479,.84,.946],72)
frame={'shop-0':0,'shop-1':174,'press-0':163,'press-1':176}
aim('steps-0',[-3.35,-11.52,2.593],[.054,0,3.176],67,5)
aim('steps-1',[-1.68,-2.016,2.912],[-.408,0,2.65],53,5)
aim('market-0',[1.591,-6.594,1.625],[-.729,3.397,3.25],99,1)
aim('market-1',[-6.238,-3.174,1.549],[.433,3.831,2.206],85,1)
aim('wharf-0',[-4.136,-8.345,2.813],[-.189,.883,1.166],73,5)
aim('wharf-1',[.02,.088,1.503],[.513,1.314,1.008],67,5)
if __name__=='__main__':
    plates(ROOT/'work/first',sys.argv[1:] or shots)
