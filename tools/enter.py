# flight into the flat -> enter.mp4, enter_s.mp4 at 60 fps
# camera and lifting floors: exact in-between pictures; falling furniture: drop_K.jpg (film=ext sub=1), K = 1/60 s
import os; os.environ['WH']='1920,1080'
from flow import *; from encode import enc,put,fin
from multiprocessing import Pool
X=os.path.join(WORK,'enter'); os.makedirs(X,exist_ok=True); FIRST=182   # film frame where the camera passes ring frame 0
def one(k):
    import enter_exact as E; global G
    try: G
    except NameError: G=E.E()
    cv2.setNumThreads(1); p=os.path.join(X,'x_%04d.jpg'%k)
    if k%5 and not os.path.exists(p): cv2.imwrite(p,G.at(round(FIRST+k*.4,3)),[1,98])
if __name__=='__main__':
    if os.path.exists(os.path.join(GEO,'cam_enter.json')):
        with Pool(2) as p: p.map(one,range(430),chunksize=25)
    r=Ring(os.path.join(FILM,'ext_%04d.jpg'),378,False,FIRST); N=int(377/.4)+1; miss=0
    L=enc('enter',('8M','3500k'),('14M','6M'),((1920,1080),(1280,720)))
    for k in range(N):
        f=k*.4; x=os.path.join(X,'x_%04d.jpg'%k); d=os.path.join(FILM,'drop_%04d.jpg'%(k+455))
        if k%5==0: im=r.img(k*2//5)
        elif os.path.exists(x): im=cv2.imread(x)
        elif os.path.exists(d): im=cv2.LUT(cv2.imread(d),lut)
        elif 171.5<f<316.5: im=r.img(int(f+1e-6)); miss+=1     # not rendered yet: repeat the last real picture
        else: im=r.at(f+1e-9)
        put(L,im)
    fin(L); print('enter',N,'frames, not rendered yet:',miss)
