# in-between pictures from the real position of every point (rendered with web=geo), no guessing
import os
import cv2,numpy as np
W,H=1840,900
x=np.arange(256)/255.; s=np.clip(x+.45*(x-.5)*x*(1-x),0,1); lut=np.stack([np.clip(s*k,0,1)*255 for k in(.97,1.0,1.022)],1).astype(np.uint8).reshape(256,1,3)
gx,gy=np.meshgrid((np.arange(W,dtype=np.float64)+.5)/W*2-1,1-(np.arange(H,dtype=np.float64)+.5)/H*2)
import OpenEXR
def exr(p):
    with OpenEXR.File(p) as f:
        c=f.channels(); k=next(iter(c)); a=c[k].pixels
        if a.ndim==3: return a.astype(np.float32)
        n={q.split('.')[-1]:c[q].pixels for q in c}; return np.stack([n[q] for q in 'RGBA' if q in n],-1).astype(np.float32)
class Geo:
    def __init__(s,img,pos,cam): s.fi,s.fp,s.cam=img,pos,cam; s.I={};s.X={}
    def img(s,i):
        if i not in s.I:
            if len(s.I)>6: s.I.pop(next(iter(s.I)))
            s.I[i]=cv2.resize(cv2.LUT(cv2.imread(s.fi(i)),lut),(W,H),interpolation=cv2.INTER_AREA)
        return s.I[i]
    def pos(s,f):
        k=round(f,3)
        if k not in s.X:
            if len(s.X)>9: s.X.pop(next(iter(s.X)))
            e=exr(s.fp(f))
            P=np.array(s.cam(f)); Q=np.linalg.inv(P); X=(e[...,:3]-3000.).astype(np.float64); sky=e[...,3]<.5 if e.shape[2]>3 else np.zeros((H,W),bool)
            far=np.stack([gx,gy,np.full_like(gx,.9999),np.ones_like(gx)],-1)[sky]@Q.T; near=np.stack([gx,gy,np.full_like(gx,-1.),np.ones_like(gx)],-1)[sky]@Q.T
            a=near[:,:3]/near[:,3:]; b=far[:,:3]/far[:,3:]; d=b-a; X[sky]=a+d/np.linalg.norm(d,axis=1,keepdims=True)*1e5
            s.X[k]=(X.astype(np.float32),sky)
        return s.X[k]
    def near(s,q):
        if ('n',q) not in s.X:
            Xq,_=s.pos(q); P=np.array(s.cam(q)); s.X[('n',q)]=cv2.erode((Xq@P[3,:3].astype(np.float32)+np.float32(P[3,3])),np.ones((3,3),np.uint8))
        return s.X[('n',q)]
    def at(s,f,i,j,t):   # moment f between source pictures i and j, t = share of j
        X,sky=s.pos(f); out=[];vis=[]
        for q in(i,j):
            P=np.array(s.cam(q),dtype=np.float64); c=X.reshape(-1,3).astype(np.float64)@P[:,:3].T+P[:,3]; w=c[:,3]
            u=((c[:,0]/w+1)*W/2-.5).reshape(H,W).astype(np.float32); v=((1-c[:,1]/w)*H/2-.5).reshape(H,W).astype(np.float32)
            Xq,skq=s.pos(q); Y=cv2.remap(Xq,u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=(9e8,)*3); ds=np.abs(X-Y).max(2)
            dist=w.reshape(H,W).astype(np.float32); ok=(ds<.06+.006*np.abs(dist)); 
            k2=cv2.remap(skq.astype(np.uint8),u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=2); ok=np.where(sky,k2==1,ok); 
            # beside a nearer edge the source pixel is already a mix with that edge: use the other picture there
            mn=cv2.remap(s.near(q),u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); edge=mn<dist*.96-.15
            inside=(u>-.5)&(u<W-.5)&(v>-.5)&(v<H-.5); vis.append((ok&inside).astype(np.float32)*np.where(edge,.02,1)+1e-3*inside+1e-6)
            out.append(cv2.remap(s.img(q),u,v,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE))
        a=cv2.GaussianBlur(vis[0],(0,0),.7)*(1-t); b=cv2.GaussianBlur(vis[1],(0,0),.7)*t; m=b/(a+b+1e-9); m=cv2.merge([m]*3)
        return cv2.convertScaleAbs(out[0]*(1-m)+out[1]*m)
