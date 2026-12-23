# runs blender/build.py without an installed Blender (pip install bpy). same arguments as after "--"
# example: python tools/run_blender.py light=gold apt=1 cams=hero w=960 spp=32 dev=cpu
import sys,os,runpy
B=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'blender')
a=sys.argv[1:]; sys.argv=['build.py','--']+([] if any(x.startswith('out=') for x in a) else ['out='+B])+a
runpy.run_path(os.path.join(B,'build.py'),run_name='__main__')
