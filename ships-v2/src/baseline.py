"""Rebuild the local comparison meshes in their own directory."""
import form, shutil
from vessels import ROOT, FLEET, make

if __name__=='__main__':
    out=ROOT/'work'/'reference'
    (out/'models').mkdir(parents=True,exist_ok=True)
    shutil.copytree(ROOT/'textures',out/'textures',dirs_exist_ok=True)
    form.ROOT=out
    for key in [*FLEET,'quay']:
        make(key,revision=1).save(key)
