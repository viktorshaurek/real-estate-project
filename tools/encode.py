# frames -> 60 fps mp4 of the page, large and small (_s)
import subprocess,os
from paths import PAGE
def enc(o,br=('11M','4500k'),mx=('18M','7M'),sz=((1840,900),(1104,540))):
    return [((w,h),subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','60','-i','-','-c:v','libx264','-preset','medium','-b:v',b,'-maxrate',m,'-bufsize','18M','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60','-bf','2','-movflags','+faststart',os.path.join(PAGE,f'{o}{x}.mp4')],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)) for x,(w,h),b,m in zip(('','_s'),sz,br,mx)]
def put(L,f):
    import cv2
    for (w,h),p in L: p.stdin.write(cv2.cvtColor(f if f.shape[1]==w else cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).tobytes())
def fin(L):
    for _,p in L: p.stdin.close(); assert p.wait()==0
