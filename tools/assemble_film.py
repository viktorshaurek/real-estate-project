# clips + wide room pictures -> finished film
# usage: assemble_film.py SRC OUT.mp4 W H PPD CRF     final: 1920 1080 20 18
# SRC holds shot_ext/dnevna/kujna/spalna.mp4 and pan_*.jpg; PPD = pixels per degree of the pan pictures
# pan pictures cover +-66 deg sideways and +-34 deg up/down: |start or end angle| + hf/2 must stay under 66
import cv2,numpy as np,subprocess,sys,math
S,OUT,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); PPD=float(sys.argv[5]); CRF=sys.argv[6]; FPS=24; X=10
sm=lambda t:t*t*(3-2*t)
def clip(n):
    c=cv2.VideoCapture(f'{S}/shot_{n}.mp4')
    while 1:
        ok,f=c.read()
        if not ok: return
        yield f if f.shape[1]==W else cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC)
def pan(n,a0,a1,N=58,hf=78,pit=-3):
    im=cv2.imread(f'{S}/pan_{n}.jpg'); h,w=im.shape[:2]; f=W/2/math.tan(math.radians(hf/2)); xs,ys=np.meshgrid((np.arange(W)-W/2+.5)/f,(np.arange(H)-H/2+.5)/f); cp,sp=math.cos(math.radians(pit)),math.sin(math.radians(pit))
    for i in range(N):
        t=i/(N-1); a=math.radians(a0+(a1-a0)*(.5*t+.5*sm(t))); z=1-.05*t; x,y=xs*z,ys*z; Z=cp+y*sp*1.0; Y=-y*cp+sp; lon=np.arctan2(x,Z)+a; lat=np.arctan2(Y,np.hypot(x,Z))
        yield cv2.remap(im,((np.degrees(lon)*PPD)+w/2-.5).astype(np.float32),(h/2-.5-np.degrees(lat)*PPD).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
end=[]
def ext():
    for i,f in enumerate(clip('ext')):
        if i<92: end.append(cv2.imencode('.png' if W<1000 else '.jpg',f,[1,97] if W>=1000 else [])[1])
        yield f
def outro():
    for e in end[::-1]: yield cv2.imdecode(e,1)
seq=[ext(),clip('dnevna'),clip('kujna'),clip('spalna'),pan('soba1',-9,13),pan('soba2',-15,12),pan('banja1',-20,14,hf=86),pan('banja2',-22,16,hf=86),pan('hodnik',-14,14),outro()]
x=np.arange(256)/255.; s=np.clip(x+.45*(x-.5)*x*(1-x),0,1); lut=np.stack([np.clip(s*k,0,1)*255 for k in(.97,1.0,1.022)],1).astype(np.uint8).reshape(256,1,3)
rng=np.random.default_rng(3); G=[cv2.merge([rng.normal(0,1.5,(H,W)).astype(np.int8)]*3).astype(np.int16) for _ in range(6)]
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','medium' if W>1000 else 'veryfast','-crf',CRF,'-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
n=0; marks=[]
def put(f,fade=1.0):
    global n
    f=cv2.LUT(f,lut)
    if fade<1: f=cv2.convertScaleAbs(f,alpha=fade)
    f=cv2.add(f,G[n%6],dtype=cv2.CV_8U); ff.stdin.write(cv2.cvtColor(f,cv2.COLOR_BGR2RGB).tobytes()); n+=1
tail=[]
for k,c in enumerate(seq):
    buf=[]; i=0; marks.append(round(n/FPS,2))
    for f in c:
        if i<len(tail): t=sm((i+1)/(len(tail)+1)); f=cv2.addWeighted(tail[i],1-t,f,t,0)
        i+=1; buf.append(f)
        if len(buf)>X: g=buf.pop(0); put(g,min(1,(n+1)/14))
    tail=buf
for i,f in enumerate(tail): put(f,1-sm((i+1)/len(tail)))
ff.stdin.close(); ff.wait(); print('frames',n,'sec',n/FPS,'marks',marks,'rc',ff.returncode)
