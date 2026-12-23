# flight above the clouds -> sky.mp4, sky_r.mp4 (backwards) and the small versions
import os; os.environ.setdefault('WH','2208,1080')
from flow import *; from encode import enc,put,fin
r=Ring(os.path.join(RAW,'clouds_%03d.jpg'),87,False); B=[]; L=enc('sky')
for k in range(int((r.n-1)*2.5)+1): f=r.at(min(r.n-1,k*.4)+1e-9); put(L,f); B.append(cv2.imencode('.jpg',f,[1,97])[1])
fin(L); L=enc('sky_r')
for q in B[::-1]: put(L,cv2.imdecode(q,1))
fin(L); print('clouds',len(B))
