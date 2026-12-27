from arcade import *

def palace(m):
    marble(m)
    pavement(m)
    vault(m)
    outer(m)
    galleries(m)
    drum(m)
    if '--shell' not in __import__('sys').argv:
        from assembly import meeting
        meeting(m)
