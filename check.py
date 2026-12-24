"""check.py: the gates that a machine can judge.   python check.py chair
It builds the thing with its default knobs and with every set in TRY (a list of at least three knob dicts in the thing's file), and says what is wrong.
What it cannot judge (does it look real?) is judged by people: see JUDGING.md."""
import ast,importlib,json,pathlib,sys,time
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import base as B
MAY={'base','work','build123d','numpy','math','sys','pathlib','json','functools','itertools','scipy'}
def main(name):
    bad=[]; note=[]; src=(HERE/f'{name}.py').read_text(); tree=ast.parse(src); M=importlib.import_module(name); big=float(getattr(M,'BIG',1.))
    for n in ast.walk(tree):
        for m in ([a.name for a in n.names] if isinstance(n,ast.Import) else [n.module or ''] if isinstance(n,ast.ImportFrom) else []):
            if m.split('.')[0] not in MAY: bad.append(f'imports {m}: not one of {sorted(MAY)}. say so in your notes, with the reason')
    if not (M.__doc__ or '').strip(): bad.append('no text at the head of the file: what it is, where its measures come from, the day you read them')
    for a in('KNOBS','form'): hasattr(M,a) or bad.append(f'no {a}')
    tries=[{}]+list(getattr(M,'TRY',[])); len(tries)>=4 or bad.append('TRY needs at least three knob settings'); roles=set()
    for k in tries:
        t=time.time()
        try: q=B.make(name,M.form,k,big=big)
        except Exception as e: bad.append(f'{json.dumps(k)}: {type(e).__name__}: {e}'); continue
        s=time.time()-t; L,I=B.read(q); V=np.vstack([v for v,_,_ in L]); low=float(V[:,2].min()); roles|=set(I['roles']); note.append(f"{json.dumps(k)}: {len(L)} parts, {I['sides']} triangles, {q.stat().st_size/1e6:.1f} MB, {s:.0f} s, size {np.round(np.ptp(V,0),3).tolist()} m")
        if not np.isfinite(V).all(): bad.append(f'{json.dumps(k)}: points that are no numbers')
        if abs(low)>.002*big: bad.append(f'{json.dumps(k)}: its lowest point is at {low*1000:.1f} mm. it must stand or lie on z=0')
        for (v,f,_),n in zip(L,I['parts']):
            e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); c=np.unique(e,axis=0,return_counts=True)[1]
            if (c!=2).mean()>.002: bad.append(f'{json.dumps(k)}: {n} is not closed ({(c!=2).sum()} open edges)')
        if q.stat().st_size>40e6: bad.append(f'{json.dumps(k)}: {q.stat().st_size/1e6:.0f} MB, 40 is the most')
    for r in roles-{'body'}: r in getattr(M,'STUFF',{}) or bad.append(f'role {r} has no material in STUFF')
    for k in list(getattr(M,'WIDEST',{}))[:3]:
        lo,hi=M.WIDEST[k]
        try: M.form(**{k:hi*1.5}); bad.append(f'{k}={hi*1.5}: far too large, and nothing stopped it')
        except B.Misfit: pass
        except Exception as e: bad.append(f'{k}={hi*1.5}: should stop with base.Misfit and a plain reason, not {type(e).__name__}')
    hasattr(M,'WIDEST') or bad.append('no WIDEST: knob -> (least, most)')
    print('\n'.join(note)); print('\n'.join('WRONG  '+b for b in bad) or 'every gate of the machine is passed'); return bool(bad)
if __name__=='__main__': sys.exit(main(sys.argv[1]))
