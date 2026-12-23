# where things are; every folder can be changed with an environment variable of the same name
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e=lambda n,*d:os.environ.get(n) or os.path.join(ROOT,*d)
RAW =e('RAW','blender','web_kadri')   # pictures for the page: ring_, half_, aer_, clouds_, pano_, flat_
FILM=e('FILM','blender','kadri')      # film frames: ext_, drop_, pan_
GEO =e('GEO','work','geo')            # positions of every point (tools/README)
WORK=e('WORK','work')
PAGE=e('PAGE','docs')                 # the page itself
for d in(WORK,PAGE): os.makedirs(d,exist_ok=True)
