"""Export Y-up framing and light directions."""
from study import *
out=dict(unit='m',space='glTF',fov='horizontal degrees',direction='towards sun',views={})
for key,(scene,eye,at,fov,lights) in FRAMES.items():
    for t in lights:
        if t=='close' or t=='dawn':table=[inside(t,i/95) for i in range(96)]
        elif t in ('lamp','closed','morning','weave'):table=[inside(t,1)]
        else:table=[outdoor(dict(jamb='noon',rim='evening',flowers='noon',strata='1500',scale='noon').get(t,t))]
        def light(L):
            return dict(sun=gl(L[:3]).round(7).tolist(),solar=L[3:6].astype(float).round(6).tolist(),
                sky=L[6:9].astype(float).round(6).tolist(),exposure=round(float(L[15]),5),
                wheelZ=round(-float(L[18]),6),opening=round(float(L[19]),6))
        out['views'][t]=dict(model='hill' if scene=='hill' else 'garden+chamber',eye=gl(eye).tolist(),
            target=gl(at).tolist(),fov=fov,frames=[light(L) for L in table])
(ROOT/'views.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
