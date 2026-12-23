# reference photo above, render below, same crop, height lines every 50 px
# usage: compare_photo.py PHOTO RENDER OUT.jpg [x0 y0 x1 y1]   (crop in pixels of the photo)
import cv2,numpy as np,sys
r=cv2.imread(sys.argv[1]); h,w=r.shape[:2]; m=cv2.resize(cv2.imread(sys.argv[2]),(w,h),interpolation=cv2.INTER_AREA)
x0,y0,x1,y1=map(int,sys.argv[4:8]) if len(sys.argv)>7 else (0,0,w,h)
a,b=r[y0:y1,x0:x1].copy(),m[y0:y1,x0:x1].copy()
for im in(a,b):
    for y in range(0,im.shape[0],50): cv2.line(im,(0,y),(im.shape[1],y),(0,255,255) if y%100==0 else (0,160,160),1)
cv2.imwrite(sys.argv[3],np.vstack([a,b]))
