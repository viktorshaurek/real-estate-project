# waits for the film, then renders everything the web page needs; resumes where it stopped
import subprocess,os,sys,time,ctypes
D=os.path.dirname(os.path.abspath(__file__)); B=sys.argv[sys.argv.index('--')+1]
try: ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
except Exception: pass
while not os.path.exists(os.path.join(D,'GOTOVO.txt')): time.sleep(10)
W=os.path.join(D,'web_kadri')
def run(tag,need,*a):
    for t in range(4):
        with open(os.path.join(D,'log_w_%s.txt'%tag),'a') as L: subprocess.run([B,'-b','--factory-startup','-P',os.path.join(D,'build.py'),'--','out='+D,'light=gold','apt=1','fpy=web.py','film=web','dir=web_kadri']+list(a),stdout=L,stderr=subprocess.STDOUT,creationflags=0x08000000 if os.name=='nt' else 0)
        n=len([f for f in os.listdir(W) if f.startswith(tag+'_')]) if os.path.isdir(W) else 0
        if n>=need: return True
        time.sleep(5)
    return False
run('data',0,'web=data')
run('ring',144,'web=ring','w=1920','spp=60','thr=.022')
if not run('pano',8,'web=pano','pw=6144','spp=150','thr=.014'): run('pano',8,'web=pano','pw=4096','spp=170','thr=.014')
run('aer',73,'web=aer','w=1920','spp=60','thr=.022')
run('clouds',87,'web=clouds','w=1920','spp=64','thr=.022')
open(os.path.join(D,'GOTOVO_WEB.txt'),'w').write('ok')
