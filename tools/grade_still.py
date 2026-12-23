# soft glow + warm contrast for a finished still. usage: grade_still.py IN.png OUT.jpg [neutral]
import cv2,numpy as np,sys
im=cv2.imread(sys.argv[1]); h,w=im.shape[:2]
q=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(215,215,215,0)); q=cv2.GaussianBlur(q,(0,0),w/4/90)
im=cv2.addWeighted(im,1,cv2.resize(q,(w,h)),.6,0)
x=np.arange(256)/255.; s=np.clip(x+.5*(x-.5)*x*(1-x),0,1); g=(1,1,1) if 'neutral' in sys.argv else (1.05,1.015,.985)
cv2.imwrite(sys.argv[2],cv2.LUT(im,np.stack([np.clip(s*k,0,1)*255 for k in g],1).astype(np.uint8).reshape(256,1,3)),[1,94])
