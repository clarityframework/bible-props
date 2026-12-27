"""Verify the displayed star count and pairs in the delivered set."""
import numpy as np
from scipy.ndimage import label,center_of_mass
from PIL import Image
from show import SET,Path

def check():
    def frame(name):
        path=Path('stills')/(name+'.jpg')
        im=Image.open(path)
        assert im.size==(1920,1080) and not im.getexif() and path.stat().st_size<1000000
        return np.asarray(im,dtype=float)
    for arg in SET:frame(arg)
    for key,a,b in [('shops','evening','blue'),('meal','start','late'),('garden','day','blue'),
                  ('mix','start','late'),('ridge','day','blue')]:
        delta=np.mean(abs(frame(key+'-'+a)-frame(key+'-'+b)))
        assert delta>2.
        print(key,round(delta,2))
    top=frame('ridge-blue')[:325]
    stars,count=label(top.min(axis=2)>169)
    assert count==3
    print('stars',[(round(x),round(y)) for y,x in center_of_mass(stars>0,stars,[1,2,3])])
if __name__=='__main__':check()
