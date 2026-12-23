# finished renders in blender/web_kadri -> pictures and data.js of the page. the flights and turns: turns.py aerial.py clouds.py enter.py
import cv2,numpy as np,os,sys,json,glob
from paths import *
OUT=PAGE
x=np.arange(256)/255.; s=np.clip(x+.45*(x-.5)*x*(1-x),0,1); lut=np.stack([np.clip(s*k,0,1)*255 for k in(.97,1.0,1.022)],1).astype(np.uint8).reshape(256,1,3)
g=lambda im:cv2.LUT(im,lut)
for d in('p6','p4','t'): os.makedirs(f'{OUT}/{d}',exist_ok=True)
rd=lambda f:g(cv2.imread(f))
R=sorted(glob.glob(RAW+'/ring_*.jpg')); print('ring',len(R))
import base64
NP=12 if len(R)>=24 else 1
for nm,(w,h),q in(('large',(1840,900),80),('small',(1104,540),76)):
    P=[[] for _ in range(NP)]
    for i,f in enumerate(R):
        im=rd(f); ok,b=cv2.imencode('.webp',cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA if im.shape[1]>w else cv2.INTER_CUBIC),[cv2.IMWRITE_WEBP_QUALITY,q]); P[i%NP].append(base64.b64encode(b.tobytes()).decode())
    for k,p in enumerate(P): open(f'{OUT}/r-{nm}-{k}.json','w').write('['+',\n'.join('"'+x+'"' for x in p)+']')
base=lambda im:im[:,:round(im.shape[0]*16/9)]
th=lambda im,n:cv2.imwrite(f'{OUT}/t/{n}.jpg',cv2.resize(base(im),(560,315),interpolation=cv2.INTER_AREA),[1,82])
for k,a in dict(front=0,right=50,back=180,left=318).items(): th(rd(R[round(a/360*len(R))%len(R)]),k)
f=1.0
def persp(im,yaw,pit,hf=86,W=560,H=315):
    h,w=im.shape[:2]; fl=W/2/np.tan(np.radians(hf/2)); xs,ys=np.meshgrid((np.arange(W)-W/2+.5)/fl,-(np.arange(H)-H/2+.5)/fl); p=np.radians(pit); Y=ys*np.cos(p)+np.sin(p); Z=-ys*np.sin(p)+np.cos(p); lo=np.degrees(np.arctan2(xs,Z))+yaw; la=np.degrees(np.arctan2(Y,np.hypot(xs,Z)))
    return cv2.remap(im,(((lo/360+.5)%1)*w-.5).astype(np.float32),((.5-la/180)*h-.5).astype(np.float32),cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
LOOK=dict(dnevna=(28,-6),kujna=(-20,-10),spalna=(42,-11),soba1=(-66,-13),soba2=(104,-14),banja1=(-72,-12),banja2=(-72,-12),hodnik=(-84,-8))
for n,(yw,pt) in LOOK.items():
    p=f'{RAW}/pano_{n}.jpg'
    if not os.path.exists(p): print('no',n); continue
    im=rd(p); cv2.imwrite(f'{OUT}/p6/{n}.jpg',im,[1,87]); sm=cv2.resize(im,(4096,2048),interpolation=cv2.INTER_AREA) if im.shape[1]>4096 else im; cv2.imwrite(f'{OUT}/p4/{n}.jpg',sm,[1,84]); th(persp(cv2.resize(im,(2048,1024),interpolation=cv2.INTER_AREA),yw,pt),n)
for a,b in(('aer','air'),('clouds','sky')):   # button pictures of the two high views
    F=sorted(glob.glob(f'{RAW}/{a}_*.jpg'))
    if F: th(rd(F[-1]),b)
fl=RAW+'/flat_000.jpg'
if os.path.exists(fl): cv2.imwrite(f'{OUT}/top.jpg',rd(fl),[1,89])
D=json.load(open(sys.argv[1] if len(sys.argv)>1 else os.path.join(ROOT,'blender','web_data.json'))); D['nr']=len(R) if R else D['nr']; at=D.pop('top'); D['top']={'img':'top.jpg','at':at}; D['packs']=NP
D['ring']=[{k:v for k,v in q.items() if v} for q in D['ring']]
open(f'{OUT}/data.js','w').write('// where the flat is in every frame of the turn (0..1 of the picture), room points from above, camera points in the rooms\nconst TOUR='+json.dumps(D,separators=(',',':'))+';\n')
