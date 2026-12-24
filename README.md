# bible-props

Real things of the ancient world, built from numbers the way a maker would build them: a stool with tenons in mortises, not a picture of a stool. One Python file is one thing. Its knobs (period, size, material, seed) turn it into many.

The bench checks that the parts fit, turns them into nets of triangles, wears them a little, and draws a test picture in light that is really followed.

## Install
Python 3.13 (3.11 or newer should do; 3.13 is what this was tested on).

    python -m venv venv
    venv/bin/python -m pip install -r requirements.txt "bpy==5.3.1"

`bpy` is Blender as a Python package. If it cannot be installed where you work, `look.py --plain` draws a grey picture of the shape with numpy alone; say in your notes that you never saw the thing in light.

## First command

    venv/bin/python look.py chair

draws `chair_day.png` in one to two minutes on four slow cores. It should look like `pictures/chair_day.jpg`.

    venv/bin/python look.py chair '{"w":0.6,"slats":2}' --light evening
    venv/bin/python look.py chair --light night --close --at 0.1,0.1,0.45
    venv/bin/python check.py chair

## What is here
| file | what it is |
|---|---|
| `base.py` | Part, the fit check, the nets, the wear. Do not change it; if it stands in your way, write down where and why |
| `work.py` | the maker's hands: posts, rails with tenons, rods, boards, pegs, turned pieces, rounded edges |
| `chair.py` | a finished example, written straight on base.py |
| `stool.py` | a shorter finished example, written with work.py. Start from this shape |
| `look.py` | materials, light, camera. It draws, it never builds |
| `check.py` | the gates a machine can judge |
| `HOW_WE_BUILD.md` | the order we really work in, with the chair, and what failed |
| `orders/` | one page for each thing to build, and an empty page for later ones |
| `JUDGING.md` | how the result is judged |
| `AGENTS.md` | the rules for whoever builds here |

## The shape of a thing's file

```python
"""sword.py: what it is. Where every measure comes from, with the address and the day you read it. What is only our own guess."""
from work import *
KNOBS =dict(period='gladius',length=None,wear=.5)          # every knob with its default. metres
WIDEST=dict(length=(.20,1.25))                             # beyond this it stops
TRY   =[dict(period='sickle'),dict(period='dagger'),dict(length=.9,period='iron')]     # check.py builds these too
STUFF =dict(blade=('iron',None),grip=('bone',None))        # role -> (material, '#colour' or None)
def form(**k):
    k={**KNOBS,**k}; within(k,WIDEST); W=Work()
    W.solid('blade',solid,(1,0,0),worn=.1,role='blade')    # name, build123d solid, the way it runs, how much it is worn, role
    return W.done()                                        # -> (parts, joints)
if __name__=='__main__': main('sword',form)
```

Materials in `look.py`: wood, iron, steel, bronze, gold, leather, bone, clay, stone, brick, plaster. You may add one (for example glazed brick) in a file of your own named `look_more.py`, not in `look.py`.
Metres everywhere. z is up, the ground is z=0, the front of the thing looks to +y. For walls and gates put `BIG=8.` in the file and call `main('towngate',form,BIG)`: tolerances and wear grow with it.

## Licences
The code, the texts and the pictures here were made for this project. No licence is given: you may read them, all rights are reserved. The pictures show only things made by this code. Measures are facts and carry their source.
build123d is Apache-2.0, Open CASCADE under it LGPL 2.1 with its exception, numpy and scipy are BSD, Blender (`bpy`) is GPL. They are installed, not copied here.
