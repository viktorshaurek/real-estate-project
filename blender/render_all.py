# keeps the PC awake while it runs, resumes where it stopped
import subprocess,os,sys,time,ctypes
D=os.path.dirname(os.path.abspath(__file__)); B=sys.argv[sys.argv.index('--')+1]
try: ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
except Exception: pass
Q=['light=gold','apt=1','dir=kadri','w=1920']
def run(tag,*a):
    for t in range(4):
        with open(os.path.join(D,'log_%s.txt'%tag),'a') as L: subprocess.run([B,'-b','--factory-startup','-P',os.path.join(D,a[0]),'--']+list(a[1:]),stdout=L,stderr=subprocess.STDOUT,creationflags=0x08000000 if os.name=='nt' else 0)
        if 'DONE' in open(os.path.join(D,'log_%s.txt'%tag),errors='ignore').read()[-900:]: break
        time.sleep(5)
K=os.path.join(D,'kadri')
run('ext','build.py','out='+D,*Q,'film=ext','spp=60','thr=.022')
subprocess.run([B,'-b','--factory-startup','-P',os.path.join(D,'enc.py'),'--','dir='+K,'out='+D,'names=ext'],stdout=open(os.path.join(D,'log_enc.txt'),'w'),stderr=subprocess.STDOUT,creationflags=0x08000000 if os.name=='nt' else 0)
run('pan','build.py','out='+D,*Q,'film=pan','rooms=soba1,soba2,banja1,banja2,hodnik','ppd=20','spp=200','thr=.01')
run('dolly','build.py','out='+D,*Q,'film=dolly','rooms=dnevna,kujna,spalna','spp=72','thr=.022')
subprocess.run([B,'-b','--factory-startup','-P',os.path.join(D,'enc.py'),'--','dir='+K,'out='+D,'names=dnevna,kujna,spalna'],stdout=open(os.path.join(D,'log_enc.txt'),'a'),stderr=subprocess.STDOUT,creationflags=0x08000000 if os.name=='nt' else 0)
open(os.path.join(D,'GOTOVO.txt'),'w').write('ok')
