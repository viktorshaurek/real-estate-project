# in-between pictures by estimating the movement (optical flow). for clouds and as a fallback
import cv2,numpy as np
import os
from paths import *
R=os.path.join(RAW,"ring_%03d.jpg"); W,H=map(int,os.environ.get("WH","1840,900").split(","))
x=np.arange(256)/255.; s=np.clip(x+.45*(x-.5)*x*(1-x),0,1); lut=np.stack([np.clip(s*k,0,1)*255 for k in(.97,1.0,1.022)],1).astype(np.uint8).reshape(256,1,3)
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
class Ring:
    def __init__(s,path=R,n=144,wrap=True,first=0): s.p,s.n,s.w,s.o=path,n,wrap,first; s.im={}; s.fl={}
    def img(s,i):
        i=i%s.n if s.w else max(0,min(s.n-1,i))
        if i not in s.im:
            if len(s.im)>12: s.im.pop(next(iter(s.im)))
            s.im[i]=cv2.resize(cv2.LUT(cv2.imread(s.p%(i+s.o)),lut),(W,H),interpolation=cv2.INTER_AREA)
        return s.im[i]
    def flow(s,i):
        if i not in s.fl:
            if len(s.fl)>4: s.fl.pop(next(iter(s.fl)))
            a,b=[cv2.cvtColor(cv2.resize(s.img(k),(W//2,H//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for k in(i,i+1)]
            d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); d.setPatchStride(3); d.setVariationalRefinementIterations(6)
            up=lambda f:cv2.resize(f,(W,H),interpolation=cv2.INTER_LINEAR)*2
            s.fl[i]=(up(d.calc(a,b,None)),up(d.calc(b,a,None)))
        return s.fl[i]
    def at(s,f):
        i=int(np.floor(f)); t=float(f-i)
        if t<.02: return s.img(i)
        if t>.98: return s.img(i+1)
        A,B=s.flow(i); I0,I1=s.img(i),s.img(i+1)
        f0=-(1-t)*t*A+t*t*B; f1=(1-t)**2*A-t*(1-t)*B
        w=lambda im,f:cv2.remap(im,gx+f[...,0],gy+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        a,b=w(I0,f0),w(I1,f1)
        # where the two do not agree (something is uncovered) trust the nearer picture that is consistent
        ca=np.abs(w(A,f0)+w(B,f1)).sum(2); 
        k=np.clip((ca-6)/18,0,1); m=t+(float(t>.5)-t)*k; m=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)
        m=cv2.merge([m]*3); return cv2.convertScaleAbs(a*(1-m)+b*m)
