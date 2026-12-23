# the 12 turns between front, right, back and left -> m-*.mp4 of the page
# turns.py [front-right,right-back,...]    uses the half_ pictures too when all 144 are there
import sys
from flow import *; from encode import enc,put,fin
import shutil
half=all(os.path.exists(os.path.join(RAW,'half_%03d.jpg'%i)) for i in range(144))
class R288(Ring):
    def img(s,i):
        i%=288
        if i not in s.im:
            if len(s.im)>12: s.im.pop(next(iter(s.im)))
            s.im[i]=cv2.resize(cv2.LUT(cv2.imread(os.path.join(RAW,('half_%03d.jpg' if i%2 else 'ring_%03d.jpg')%(i//2))),lut),(W,H),interpolation=cv2.INTER_AREA)
        return s.im[i]
r=R288(n=288) if half else Ring(); K=r.n/144
P={'front-right':(0,20),'front-left':(144,127),'right-back':(20,72),'back-left':(72,127),'right-left':(164,127),'front-back':(0,72)}   # frames of the 144 ring; app.js ANG has the same places in degrees
e=lambda u:.5*(u*u*(3-2*u))+.5*(u**3*(u*(6*u-15)+10))
for n in (sys.argv[1] if len(sys.argv)>1 else ','.join(P)).split(','):
    a,b=P[n]; N=int(round((.85+abs(b-a)*2.5*.0118)*60)); x,y=n.split('-'); B=[]
    L=enc('m-'+n,('10M','4M'),('16M','6M'))
    for k in range(N): f=r.at((a+(b-a)*e(k/(N-1)))*K); put(L,f); B.append(cv2.imencode('.jpg',f,[1,97])[1])
    fin(L); L=enc('m-'+y+'-'+x,('10M','4M'),('16M','6M'))
    for q in B[::-1]: put(L,cv2.imdecode(q,1))
    fin(L); print(n,N,'frames',flush=True)
