# exact in-between pictures of the film while the camera flies and the upper floors lift
import json,os,sys; from paths import *; from geo import *
W,H=1920,1080
C=json.load(open(os.path.join(GEO,'cam_enter.json'))); key=lambda f:'%.1f'%f
class E:
    def __init__(s): s.I={};s.X={}
    def img(s,i):
        if i not in s.I:
            if len(s.I)>4: s.I.pop(next(iter(s.I)))
            s.I[i]=cv2.LUT(cv2.imread(os.path.join(FILM,'ext_%04d.jpg'%i)),lut)
        return s.I[i]
    def pos(s,f):
        k=key(f)
        if k not in s.X:
            if len(s.X)>5: s.X.pop(next(iter(s.X)))
            P=np.array(C[k]['P'],np.float64); U=np.array(C[k]['up']); a=exr(os.path.join(GEO,'enter','a_%05.1f.exr'%f)); X=(a[...,:3]-3000.).astype(np.float32); sky=a[...,3]<.5; w=X@P[3,:3].astype(np.float32)+np.float32(P[3,3]); w[sky]=1e6; idd=np.zeros((H,W),np.uint8); idd[sky]=2
            if not C[k]['gone']:
                b=exr(os.path.join(GEO,'enter','b_%05.1f.exr'%f)); Xb=(b[...,:3]-3000.).astype(np.float32); hit=b[...,3]>.5; wb=(Xb+U.astype(np.float32))@P[3,:3].astype(np.float32)+np.float32(P[3,3]); m=hit&(wb<w); X[m]=Xb[m]; w[m]=wb[m]; idd[m]=1
            q=idd==2
            if q.any():
                Q=np.linalg.inv(P); gx_=(np.arange(W)+.5)/W*2-1; gy_=1-(np.arange(H)+.5)/H*2; Gx,Gy=np.meshgrid(gx_,gy_); un=lambda z:(lambda h:h[:,:3]/h[:,3:])(np.stack([Gx[q],Gy[q],np.full(q.sum(),z),np.ones(q.sum())],-1)@Q.T); A=un(-1.);B=un(.9999); d=B-A; X[q]=(A+d/np.linalg.norm(d,axis=1,keepdims=True)*1e5).astype(np.float32)
            s.X[k]=(X,idd,w,cv2.erode(w,np.ones((3,3),np.uint8)))
        return s.X[k]
    def at(s,f):
        i=int(f+1e-6); t=f-i
        if t<1e-3: return s.img(i)
        X,idd,_,_=s.pos(f); out=[];vis=[]
        for q in(i,i+1):
            P=np.array(C[key(q)]['P'],np.float64); U=np.array(C[key(q)]['up']); Y=X.astype(np.float64).copy(); Y[idd==1]+=U
            c=Y.reshape(-1,3)@P[:,:3].T+P[:,3]; w=c[:,3]; u=((c[:,0]/w+1)*W/2-.5).reshape(H,W).astype(np.float32); v=((1-c[:,1]/w)*H/2-.5).reshape(H,W).astype(np.float32); D=w.reshape(H,W).astype(np.float32)
            Xq,iq,_,mn=s.pos(q); R=cv2.remap(Xq,u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=(9e8,)*3); ir=cv2.remap(iq,u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=9); ok=(ir==idd)&((idd==2)|(np.abs(X-R).max(2)<.06+.006*np.abs(D)))
            edge=cv2.remap(mn,u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)<D*.96-.15; ins=(u>-.5)&(u<W-.5)&(v>-.5)&(v<H-.5)
            vis.append(ok.astype(np.float32)*ins*np.where(edge,.02,1)+1e-3*ins+1e-6); out.append(cv2.remap(s.img(q),u,v,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE))
        a=cv2.GaussianBlur(vis[0].astype(np.float32),(0,0),.7)*(1-t); b=cv2.GaussianBlur(vis[1].astype(np.float32),(0,0),.7)*t; m=cv2.merge([b/(a+b+1e-9)]*3); return cv2.convertScaleAbs(out[0]*(1-m)+out[1]*m)
