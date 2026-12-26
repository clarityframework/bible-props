"""The three conditions of the dressed wall stones. Measurements and wear
are artistic choices (ours) apart from the 8–10 cm draft in the Herod brief.
"""
import numpy as np
from studio import smooth


def allocation(rng, n):
    """Shuffle integer quotas rather than deciding each block by a coin flip."""
    a, b = round(.4*n), round(.8*n)
    return rng.permutation(np.repeat([0,1,2], [a,b-a,n-b]))


def breakage(rng, u, v, bounds, condition, idx, chips, grit):
    """Corner losses and individual tapered split paths in metres."""
    result = np.zeros_like(u)
    for number, (left, right, bottom, top) in enumerate(bounds):
        damage = condition[number]
        if damage == 0 or (damage == 1 and rng.random() < .53):
            continue
        i,j = np.searchsorted(u[0],[left-.035,right+.035])
        k,l = np.searchsorted(v[:,0],[bottom-.035,top+.035])
        region = np.s_[k:l,i:j]
        x,y = u[region], v[region]
        width, height = right-left, top-bottom
        cut = np.zeros_like(x)
        split = damage == 2 and rng.random() < .61
        for corner in rng.choice(4,1+int(damage==2 and not split),replace=False):
            a = x-left if corner & 1 else right-x
            b = top-y if corner & 2 else y-bottom
            span = rng.uniform(.22,.48) if damage==2 else rng.uniform(.08,.20)
            plane = a + b*rng.uniform(.68,2.3) + .032*chips[region]+.013*grit[region]
            cut += min(.084,span*.27)*smooth((span-plane)/(.68*span))
        if split:
            # A tilted fracture with a broken widening mouth and an occasional fork.
            t = (y-bottom)/height
            if rng.random() < .5:
                t = 1-t
            a = rng.uniform(.22,.78)*width
            run = rng.uniform(-.64,.64)*min(width,1.35)
            offset = np.interp(t,np.linspace(0,1,10),rng.normal(0,.043,10))
            dx = x-left-a-run*t-offset-.011*chips[region]-.005*grit[region]
            length = rng.uniform(.59,1.35)
            w = rng.uniform(.012,.028)*smooth((length-t)/.36)
            fissure = smooth(1-np.abs(dx)/(w+.0002))
            lip = smooth(1-np.abs(dx)/(w*2.6+.0002))
            cut += (.028*fissure+.016*lip)*smooth((length-t)/.25)
            if rng.random()<.64:
                branch = t-rng.uniform(.13,.44)
                vein = dx+branch*rng.choice([-1,1])*rng.uniform(.24,.8)
                cut += .025*smooth(1-np.abs(vein)/.018)*smooth(branch*35)*smooth(1-branch*2)
        result[region] += (idx[region] == number)*cut
    return result


def dress(u,v,bounds,idx,du,dv,margin,old,datum,depth,marks,scars,
          broad,layer,chips,grain,grit,fossil,wash,tone,iron,roughness):
    # Keep the bonding pattern and the downstream gate and tree seeds independent.
    rng = np.random.default_rng([804, len(bounds), int(abs(broad[0,0])*1e6)])
    n = len(bounds)
    def per(lo,hi):
        return rng.uniform(lo,hi,n).astype('f')[idx]

    condition = allocation(rng,n)
    state = condition[idx]
    print('Curtain / flank: retained, worn, fractured',np.bincount(condition),flush=True)
    wear = np.choose(state,[.03,.58,.69]).astype('f')
    wear = np.clip(wear+(.08+.42*wear)*(old-.5)+per(-.045,.095),0,1)
    texture = rng.permutation(np.arange(n)%3)[idx]
    coarse = np.choose(texture,[.32,.64,1.18]).astype('f')*per(.78,1.15)
    porous = np.choose(texture,[.18,1.31,.53]).astype('f')
    # An actual level draft. At the weathered end the shoulder loses its arris.
    dist = np.minimum(du,dv)
    edge = dist-margin-(.003+.023*wear)*chips-(.002+.009*wear)*grain
    rise = smooth(edge/(.021+.103*wear))
    centre = smooth(edge/.21)
    relief = .65*datum + .0014*broad
    amplitude = (.036+.54*depth)*(1-.38*wear)
    relief += rise*(amplitude+.011*centre+.008*broad+.005*layer)
    relief += (.00051+.0020*wear+rise*coarse*.0058)*(chips+.53*grain+.31*grit)
    relief += .00082*marks*(1-rise)*(1-wear)
    relief -= scars*(.28+.51*rise+.74*wear)
    # Retain the narrow joint channel, allowing losses only in local patches.
    joint = smooth(1-np.maximum(dist,0)/.008)
    broken = smooth((chips+.49*grain+.24*layer-1.07)*.93)
    lip = smooth(1-np.maximum(0,dist+.002*grain+.0015*grit)/(.014+.023*wear+.051*broken))
    relief -= .012*joint+lip*(.009+.010*wear+.025*broken)
    relief -= breakage(rng,u,v,bounds,condition,idx,chips,grit)
    pores = np.maximum(0,grain+.79*grit+.44*chips-1.37)
    relief -= np.minimum(.032,.014*pores**1.41)*porous*(.17+.36*wear+.78*rise)
    # Segregated limestone beds. The flecks are inclusions, not occlusion.
    types = rng.permutation(np.arange(n)%3)
    palette = np.array([[.558,.45,.30],[.409,.391,.35],[.586,.526,.434]],dtype='f')
    rgb = palette[types[idx]]
    strength = .39+.42*rise+.28*wear
    flecks = .071*fossil+.037*grain+.047*broad+.043*layer+.024*grit
    strength_tone = (.47+.55*tone)*(1+strength*flecks)
    patina = smooth(.55*broad+.31*fossil+.28*chips-.32)
    soil = smooth((.94-v+.12*chips+.16*broad)/1.02)
    under_ledge = smooth((v.max()-v-.16)/.18)*smooth((v-v.max()+1.54)/1.11)
    runoff = under_ledge*smooth(.76*wash+.12*grain-.34)
    strength_tone *= (1-.19*patina-.13*runoff-.35*soil)
    tint = iron*.54+.16*soil
    rgb *= strength_tone[...,None]
    rgb *= np.stack((1+.30*tint,1-.37*tint,1-1.27*tint),-1)
    # This channel also controls sub-centimetre bump amplitude in the rock shader.
    rough = np.clip(.48+.145*wear+rise*(.09+.233*coarse)+.12*(roughness-.74),.47,.97)
    return relief,np.dstack((rgb,rough))
