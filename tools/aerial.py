# aerial flight with exact in-between pictures -> up.mp4, up_r.mp4. positions first: see tools/README.md
import json,sys,os; from paths import *; from geo import *; from encode import *; from multiprocessing import Pool
c=json.load(open(os.path.join(GEO,'cam_0.json'))); A=os.path.join(RAW,'aer_%03d.jpg')
g=Geo(lambda i:A%i,lambda f:os.path.join(GEO,'aer','p_%05.1f.exr'%f),lambda f:c['%.1f'%f])
def one(k):
    cv2.setNumThreads(1); f=round(k*.4,3); i=int(f+1e-6); t=f-i; q=g.img(i) if t<1e-3 else g.at(f,i,i+1,t); return cv2.imencode('.jpg',q,[1,98])[1]
if __name__=='__main__':
    with Pool(2) as p: B=p.map(one,range(181),chunksize=10)
    for n,o in(('up',B),('up_r',B[::-1])):
        L=enc(n)
        for b in o: put(L,cv2.imdecode(b,1))
        fin(L)
