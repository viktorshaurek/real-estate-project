import bpy, math, random, sys, os
from mathutils import Vector, Matrix, noise
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
A=dict(a.split('=',1) for a in argv)
OUT=A.get('out','.'); LIGHT=A.get('light','day'); CAMS=A.get('cams','match').split(','); W=int(A.get('w',960)); SPP=int(A.get('spp',64)); SAVE=A.get('save','')
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
GOLD = LIGHT=='gold'
# ---------------------------------------------------------------- materials
def srgb(r,g,b):
    f=lambda c:(c/255/12.92) if c/255<=.04045 else ((c/255+.055)/1.055)**2.4
    return (f(r),f(g),f(b),1)
class NT:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear()
        s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s,typ,props=None,**inp):
        x=s.t.nodes.new(typ)
        for k,v in (props or {}).items(): setattr(x,k,v)
        for k,v in inp.items(): s.set(x,k.replace('_',' '),v)
        return x
    def set(s,x,k,v):
        i=x.inputs[k] if not isinstance(k,int) else x.inputs[k]
        if hasattr(v,'is_output') : s.t.links.new(v,i)
        else: i.default_value=v
    def mix(s,f,a,b,bt='MIX'):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=bt
        ids={i.identifier:i for i in x.inputs}
        for k,v in(('Factor_Float',f),('A_Color',a),('B_Color',b)):
            if hasattr(v,'is_output'): s.t.links.new(v,ids[k])
            else: ids[k].default_value=v
        return [o for o in x.outputs if o.identifier=='Result_Color'][0]
    def rng(s,v,a,b,c,d):
        x=s.n('ShaderNodeMapRange'); s.set(x,0,v)
        for i,q in enumerate((a,b,c,d)): x.inputs[i+1].default_value=q
        return x.outputs[0]
    def pos(s,scale=(1,1,1)):
        g=s.n('ShaderNodeNewGeometry'); m=s.n('ShaderNodeMapping'); s.set(m,'Vector',g.outputs['Position']); m.inputs['Scale'].default_value=scale
        return m.outputs[0]
    def noise(s,scale,detail=4,vec=None,rough=.55):
        x=s.n('ShaderNodeTexNoise'); s.set(x,'Vector',vec or s.pos()); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough
        return x.outputs[0]
    def bump(s,h,st,dist,normal=None):
        x=s.n('ShaderNodeBump'); s.set(x,'Height',h); x.inputs['Strength'].default_value=st; x.inputs['Distance'].default_value=dist
        if normal: s.set(x,'Normal',normal)
        return x.outputs[0]
    def pr(s,col,rough=.5,metal=0,normal=None,**k):
        p=s.n('ShaderNodeBsdfPrincipled'); s.set(p,'Base Color',col); s.set(p,'Roughness',rough); s.set(p,'Metallic',metal)
        if normal: s.set(p,'Normal',normal)
        for a,b in k.items(): s.set(p,a.replace('_',' '),b)
        s.t.links.new(p.outputs[0],s.out.inputs[0]); return p
M={}
def scale(c,f): return (c[0]*f,c[1]*f,c[2]*f,1)
def plaster(name,col,var=.12,dirt=.35,grain=90):
    t=NT(name); big=t.noise(.45,5); st=t.noise(1,6,t.pos((2.2,2.2,.16)),.65)
    c=t.mix(t.rng(big,.3,.7,0,1),scale(col,1-var),scale(col,1+var))
    c=t.mix(t.rng(st,.52,.78,0,dirt),c,scale(col,.55))
    g=t.noise(grain,3); g2=t.noise(9,4)
    t.pr(c,.88,0,t.bump(g,.35,.004,t.bump(g2,.18,.012))); M[name]=t.m
plaster('wall',srgb(86,85,90),.10,.16); plaster('white',srgb(214,211,203),.05,.22); plaster('cream',srgb(208,199,180),.06,.18)
plaster('wall3',srgb(150,138,120),.08,.2); plaster('beige',srgb(214,196,160),.08,.3); plaster('salmon',srgb(206,170,140),.09,.4); plaster('conc',srgb(158,155,148),.13,.45,60)
plaster('opp',srgb(196,186,168),.1,.3)
def simple(name,col,rough,metal=0,**k):
    t=NT(name); n=t.noise(6,4); t.pr(col,t.rng(n,.3,.7,rough*.8,min(1,rough*1.25)),metal,**k); M[name]=t.m
simple('black',srgb(38,40,44),.42,.35); simple('pvc',srgb(232,231,226),.35); simple('dframe',srgb(34,35,38),.4,.2)
simple('steel',srgb(170,172,175),.3,.9); simple('acwhite',srgb(222,222,218),.45); simple('brass',srgb(196,160,100),.35,.8); simple('num',srgb(226,214,184),.5)
simple('blue',srgb(28,62,150),.4); simple('signw',srgb(235,235,235),.4); simple('roofm',srgb(135,138,140),.45,.5)
# metal cladding, small variation per panel
t=NT('panel'); g=t.n('ShaderNodeNewGeometry'); r=g.outputs['Random Per Island']; base=srgb(60,69,77)
c=t.mix(r,scale(base,.93),scale(base,1.07)); d=t.noise(1.3,6); c=t.mix(t.rng(d,.5,.8,0,.10),c,srgb(92,97,100))
t.pr(c,t.rng(t.noise(3,5),.3,.7,.30,.42),.4,t.bump(t.noise(.7,1),.10,.012)); M['panel']=t.m
# wood soffit slats
t=NT('wood'); r=t.n('ShaderNodeNewGeometry').outputs['Random Per Island']; c=t.mix(r,srgb(74,46,32),srgb(112,72,48)); n=t.noise(1,6,t.pos((1.2,22,22))); c=t.mix(t.rng(n,.35,.7,0,.55),c,srgb(52,32,22)); t.pr(c,.5,0,t.bump(n,.2,.003)); M['wood']=t.m
# awning cloth
t=NT('cloth'); a=t.n('ShaderNodeBsdfDiffuse',Color=srgb(222,196,150)); b=t.n('ShaderNodeBsdfTranslucent',Color=srgb(226,190,136)); x=t.n('ShaderNodeMixShader'); x.inputs[0].default_value=.4; t.t.links.new(a.outputs[0],x.inputs[1]); t.t.links.new(b.outputs[0],x.inputs[2]); t.t.links.new(x.outputs[0],t.out.inputs[0]); M['cloth']=t.m
t=NT('curtain'); a=t.n('ShaderNodeBsdfDiffuse',Color=srgb(236,232,224)); b=t.n('ShaderNodeBsdfTranslucent',Color=srgb(236,230,218)); x=t.n('ShaderNodeMixShader'); x.inputs[0].default_value=.5; tr=t.n('ShaderNodeBsdfTransparent'); y=t.n('ShaderNodeMixShader'); y.inputs[0].default_value=.22
L=t.t.links.new; L(a.outputs[0],x.inputs[1]); L(b.outputs[0],x.inputs[2]); L(x.outputs[0],y.inputs[1]); L(tr.outputs[0],y.inputs[2]); L(y.outputs[0],t.out.inputs[0]); M['curtain']=t.m
def glass(name,tint,ior=1.5,extra=0,wob=.0016):
    t=NT(name); tr=t.n('ShaderNodeBsdfTransparent',Color=tint); gl=t.n('ShaderNodeBsdfAnisotropic') if False else t.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.012
    nb=t.bump(t.noise(.55,2),.25,wob*8); t.set(gl,'Normal',nb)
    fr=t.n('ShaderNodeFresnel',IOR=ior); t.set(fr,'Normal',nb); f=t.rng(fr.outputs[0],0,1,extra,1)
    x=t.n('ShaderNodeMixShader'); t.set(x,0,f); t.t.links.new(tr.outputs[0],x.inputs[1]); t.t.links.new(gl.outputs[0],x.inputs[2]); t.t.links.new(x.outputs[0],t.out.inputs[0]); M[name]=t.m
glass('glass',(.72,.78,.78,1),1.55,.12); glass('rail',(.40,.44,.46,1),1.5,.05,.0012); glass('dglass',(.10,.11,.12,1),1.6,.1); glass('canopy',(.55,.62,.64,1),1.5,.05)
simple('room',srgb(196,186,170),.9); simple('roomfl',srgb(120,92,66),.5)
t=NT('lamp'); e=t.n('ShaderNodeEmission',Color=(1,.66,.34,1),Strength=42 if GOLD else 4); t.t.links.new(e.outputs[0],t.out.inputs[0]); M['lamp']=t.m
t=NT('spot'); e=t.n('ShaderNodeEmission',Color=(1,.7,.4,1),Strength=420 if GOLD else 8); t.t.links.new(e.outputs[0],t.out.inputs[0]); M['spot']=t.m
# asphalt / pavers / soil
t=NT('asphalt'); a=t.noise(1.1,6); b=t.noise(140,3); cr=t.noise(.35,8,rough=.7)
c=t.mix(t.rng(a,.3,.7,0,1),srgb(82,81,80),srgb(96,95,93)); c=t.mix(t.rng(b,.5,.72,0,.75),c,srgb(140,138,134)); c=t.mix(t.rng(cr,.5,.75,0,.3),c,srgb(68,67,66)); vo=t.n('ShaderNodeTexVoronoi',{'feature':'DISTANCE_TO_EDGE'}); t.set(vo,'Vector',t.pos()); vo.inputs['Scale'].default_value=.33
wv=t.noise(.9,5); ck=t.rng(vo.outputs[0],0,.006,1,0); mm=t.n('ShaderNodeMath',{'operation':'MULTIPLY'}); t.set(mm,0,ck); t.set(mm,1,t.rng(wv,.5,.6,0,.8)); c=t.mix(mm.outputs[0],c,srgb(40,39,39))
oil=t.noise(.55,3); c=t.mix(t.rng(oil,.62,.74,0,.3),c,srgb(52,51,51)); dm=t.noise(.22,6,rough=.6)
t.pr(t.mix(t.rng(dm,.5,.72,0,.25),c,srgb(52,51,50)),t.rng(dm,.48,.72,.80,.42),0,t.bump(b,.9,.008,t.bump(a,.2,.02))); M['asphalt']=t.m
t=NT('paint'); n=t.noise(7,8,rough=.75); p1=t.n('ShaderNodeBsdfPrincipled'); p1.inputs['Base Color'].default_value=srgb(206,204,198); p1.inputs['Roughness'].default_value=.7; tr=t.n('ShaderNodeBsdfTransparent'); x=t.n('ShaderNodeMixShader'); t.set(x,0,t.rng(n,.36,.56,0,.92)); t.t.links.new(tr.outputs[0],x.inputs[1]); t.t.links.new(p1.outputs[0],x.inputs[2]); t.t.links.new(x.outputs[0],t.out.inputs[0]); M['paint']=t.m
def pavers(name,c1,c2,w,h):
    t=NT(name); br=t.n('ShaderNodeTexBrick'); t.set(br,'Vector',t.pos()); br.inputs['Color1'].default_value=c1; br.inputs['Color2'].default_value=c2; br.inputs['Mortar'].default_value=srgb(98,94,88); br.inputs['Scale'].default_value=1; br.inputs['Mortar Size'].default_value=.006; br.inputs['Brick Width'].default_value=w; br.inputs['Row Height'].default_value=h
    d=t.noise(.8,6); c=t.mix(t.rng(d,.45,.75,0,.4),br.outputs[0],srgb(120,115,106)); f=t.n('ShaderNodeMath',{'operation':'SUBTRACT'}); f.inputs[0].default_value=1; t.set(f,1,br.outputs[1])
    t.pr(c,.8,0,t.bump(f.outputs[0],.7,.006,t.bump(t.noise(80,3),.25,.003))); M[name]=t.m
pavers('paver',srgb(178,173,164),srgb(160,156,148),.6,.4)
t=NT('soil'); a=t.noise(2.4,7); c=t.mix(t.rng(a,.35,.65,0,1),srgb(74,84,42),srgb(112,98,70)); t.pr(c,.95,0,t.bump(t.noise(18,5),.8,.05)); M['soil']=t.m
t=NT('hill'); a=t.noise(.09,8); c=t.mix(t.rng(a,.35,.65,0,1),srgb(54,76,40),srgb(86,98,58)); c=t.mix(t.rng(t.noise(.12,9,rough=.75),.4,.62,0,.8),c,srgb(38,54,32)); cd=t.n('ShaderNodeCameraData'); hz=t.rng(cd.outputs['View Distance'],80,1100,.05,.72)
p=t.n('ShaderNodeBsdfPrincipled'); t.set(p,'Base Color',c); p.inputs['Roughness'].default_value=.95; t.set(p,'Normal',t.bump(t.noise(.35,8,rough=.7),1,2.5)); e=t.n('ShaderNodeEmission',Color=((.62,.44,.40,1) if GOLD else (.42,.55,.72,1)),Strength=.55 if GOLD else .6); x=t.n('ShaderNodeMixShader'); t.set(x,0,hz); t.t.links.new(p.outputs[0],x.inputs[1]); t.t.links.new(e.outputs[0],x.inputs[2]); t.t.links.new(x.outputs[0],t.out.inputs[0]); M['hill']=t.m
t=NT('bark'); n=t.noise(1,8,t.pos((14,14,2)),.7); c=t.mix(t.rng(n,.35,.65,0,1),srgb(78,64,50),srgb(140,120,98)); t.pr(c,.92,0,t.bump(n,.9,.03)); M['bark']=t.m
def leaf(name,c1,c2):
    t=NT(name); g=t.n('ShaderNodeNewGeometry'); o=t.n('ShaderNodeObjectInfo'); c=t.mix(g.outputs['Random Per Island'],c1,c2); c=t.mix(t.rng(o.outputs['Random'],0,1,0,.35),c,scale(c1,.6))
    p=t.n('ShaderNodeBsdfPrincipled'); t.set(p,'Base Color',c); p.inputs['Roughness'].default_value=.42
    b=t.n('ShaderNodeBsdfTranslucent'); t.set(b,'Color',t.mix(.5,c,srgb(170,190,60))); x=t.n('ShaderNodeMixShader'); x.inputs[0].default_value=.34
    t.t.links.new(p.outputs[0],x.inputs[1]); t.t.links.new(b.outputs[0],x.inputs[2]); t.t.links.new(x.outputs[0],t.out.inputs[0]); M[name]=t.m
leaf('leafA',srgb(40,60,28),srgb(78,100,44)); leaf('leafB',srgb(52,72,32),srgb(100,118,56)); leaf('thuja',srgb(78,120,38),srgb(130,164,62)); leaf('lav',srgb(98,112,82),srgb(134,142,106))
# ---------------------------------------------------------------- geometry collectors
G={}; LAY='lo'; COL={}
def lay(n):
    global LAY
    LAY=n
def coll(n):
    if n not in COL: COL[n]=bpy.data.collections.new(n); sc.collection.children.link(COL[n])
    return COL[n]
def grp(mat,bev=0):
    return G.setdefault((LAY,mat,bev),([],[]))
FC=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def raw(mat,vs,fs,bev=0):
    V,F=grp(mat,bev); b=len(V); V.extend(tuple(v) for v in vs); F.extend(tuple(i+b for i in f) for f in fs)
def box(mat,x0,x1,y0,y1,z0,z1,bev=.006,T=None):
    if x1<x0:x0,x1=x1,x0
    if y1<y0:y0,y1=y1,y0
    vs=[Vector(p) for p in((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))]
    fs=FC
    if T:
        q=[T(v) for v in vs]
        if (q[1]-q[0]).cross(q[3]-q[0]).dot(q[4]-q[0])<0: fs=[f[::-1] for f in FC]
        vs=q
    raw(mat,vs,fs,bev)
def bar(mat,a,b,w,d=None,bev=0):
    a=Vector(a);b=Vector(b); d=d or w; ax=(b-a).normalized(); up=Vector((0,1,0)) if abs(ax.y)<.9 else Vector((1,0,0)); s=ax.cross(up).normalized(); u=s.cross(ax)
    vs=[p+s*i*w/2+u*j*d/2 for p in(a,b) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; raw(mat,vs,FC,bev)
def tube(mat,pts,rad,n=8):
    vs=[];fs=[]
    for k,p in enumerate(pts):
        p=Vector(p); q=Vector(pts[min(k+1,len(pts)-1)])-Vector(pts[max(k-1,0)]); q.normalize(); s=q.cross(Vector((.13,.97,.2))).normalized(); u=q.cross(s); r=rad[k] if isinstance(rad,(list,tuple)) else rad
        vs+= [p+(s*math.cos(a)+u*math.sin(a))*r for a in(2*math.pi*i/n for i in range(n))]
    for k in range(len(pts)-1):
        for i in range(n): j=(i+1)%n; fs.append((k*n+i,k*n+j,k*n+n+j,k*n+n+i))
    raw(mat,vs,fs,-1)
def quad(mat,a,b,c,d,T=None):
    raw(mat,[ (T(Vector(p)) if T else Vector(p)) for p in(a,b,c,d)],[(0,1,2,3)])
# facades: local (u, v inward, z)
FT={'F':lambda v:Vector((v.x,v.y,v.z)),'L':lambda v:Vector((-HW+v.y,v.x,v.z)),'R':lambda v:Vector((HW-v.y,v.x,v.z)),'B':lambda v:Vector((v.x,DEP-v.y,v.z))}
HW=14.0; DEP=24.0
def wall(mat,T,u0,u1,z0,z1,ops,th=.3,v0=0):
    us=sorted({u0,u1,*[o[0] for o in ops],*[o[1] for o in ops]}); zs=sorted({z0,z1,*[o[2] for o in ops],*[o[3] for o in ops]})
    for a,b in zip(us,us[1:]):
        run=None
        for c,d in zip(zs,zs[1:]):
            hole=any(o[0]<=a+1e-6 and o[1]>=b-1e-6 and o[2]<=c+1e-6 and o[3]>=d-1e-6 for o in ops)
            if hole:
                if run is not None: box(mat,a,b,v0,v0+th,run,c,0,T); run=None
            elif run is None: run=c
        if run is not None: box(mat,a,b,v0,v0+th,run,z1,0,T)
def curtain(T,u0,u1,v,z0,z1):
    n=max(6,int((u1-u0)/.035)); vs=[];ph=random.random()*9
    for i in range(n+1):
        u=u0+(u1-u0)*i/n; w=.03*math.sin(i*1.05+ph)+.012*math.sin(i*2.3+ph)
        vs+=[T(Vector((u,v+w,z0))),T(Vector((u,v+w,z1)))]
    raw('curtain',vs,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],-1)
def window(T,o,fr='pvc',sash=1,v0=0,rec=.2,lit=None,sill=True,depth=2.4,cur=None,real=False):
    u0,u1,z0,z1=o; f=.062; v=v0+rec
    B=lambda a,b,c,d,m=fr,v1=v,v2=v+.07:box(m,a,b,v1,v2,c,d,.005,T)
    B(u0,u1,z0,z0+f);B(u0,u1,z1-f,z1);B(u0,u0+f,z0+f,z1-f);B(u1-f,u1,z0+f,z1-f)
    w=(u1-u0-2*f)/sash
    for i in range(sash):
        a=u0+f+i*w; b=a+w; s=.052; q=(v-.018,v+.05)
        B(a+.004,b-.004,z0+f,z0+f+s,fr,*q);B(a+.004,b-.004,z1-f-s,z1-f,fr,*q);B(a+.004,a+s,z0+f+s,z1-f-s,fr,*q);B(b-s,b-.004,z0+f+s,z1-f-s,fr,*q)
        quad('glass',(a+s,v+.02,z0+f+s),(b-s,v+.02,z0+f+s),(b-s,v+.02,z1-f-s),(a+s,v+.02,z1-f-s),T)
    if sill: box('dframe',u0-.03,u1+.03,v0-.045,v,z0-.03,z0,.003,T)
    if real: return
    # room behind
    m=.45; r0,r1,h0,h1=u0-m,u1+m,min(z0-.6,z0-.02) if z0%3.3>.3 else z0-.02,z1+.2; va,vb=v0+.32,v0+.32+depth
    quad('room',(r0,vb,h0),(r1,vb,h0),(r1,vb,h1),(r0,vb,h1),T);quad('room',(r0,va,h0),(r0,vb,h0),(r0,vb,h1),(r0,va,h1),T);quad('room',(r1,va,h0),(r1,vb,h0),(r1,vb,h1),(r1,va,h1),T)
    quad('room',(r0,va,h1),(r1,va,h1),(r1,vb,h1),(r0,vb,h1),T);quad('roomfl',(r0,va,h0),(r1,va,h0),(r1,vb,h0),(r0,vb,h0),T)
    if lit is None: lit=random.random()<(.55 if GOLD else .15)
    if lit:
        c=(u0+u1)/2; quad('lamp',(c-.22,va+1.1,h1-.05),(c+.22,va+1.1,h1-.05),(c+.22,va+1.5,h1-.05),(c-.22,va+1.5,h1-.05),T)
    cur=random.choice([0,1,1,2,2,3]) if cur is None else cur; W_=u1-u0
    if cur==1: curtain(T,u0-.05,u0+W_*.3,v+.2,z0-.25,z1+.08);curtain(T,u1-W_*.3,u1+.05,v+.2,z0-.25,z1+.08)
    if cur==2: curtain(T,u0-.05,u1+.05,v+.2,z0-.25,z1+.08)
    if cur==3: curtain(T,u0-.05,u0+W_*.45,v+.2,z0-.25,z1+.08)
def panels(T,u0,u1,v0,z0,z1,step=1.42,th=.05):
    n=max(1,round((u1-u0)/step)); s=(u1-u0)/n
    for i in range(n): box('panel',u0+i*s+.006,u0+(i+1)*s-.006,v0,v0+th,z0,z1,.004,T)
    box('dframe',u0+.01,u1-.01,v0+.03,v0+th+.05,z0+.01,z1-.01,0,T)
F,Lf,Rt,Bk=FT['F'],FT['L'],FT['R'],FT['B']
# ---------------------------------------------------------------- main volume
XW=[(2.2,1.36,2),(4.64,1.36,2),(6.98,.86,1),(8.87,.86,1),(10.0,.86,1),(11.82,1.08,1)]
opsF0=[];opsF1=[]
for s in(-1,1):
    for x,w,k in XW:
        c=s*x
        if s==1 and k==2 and x>4: c,w=4.8,1.2
        opsF1.append((c-w/2,c+w/2,3.6 if k==2 else 3.85,5.1,k))
        if x>3: opsF0.append((c-w/2,c+w/2,.55,1.95,k))
    opsF0.append((s*2.25-1.1,s*2.25+1.1,0,2.38,0))
wall('wall',F,-HW,HW,-.6,5.5,[o[:4] for o in opsF0+opsF1])
for o in opsF1: window(F,o[:4],'pvc',o[4],real=A.get('apt')=='1' and o[0]>4)
for o in opsF0:
    if o[4]: window(F,o[:4],'pvc',o[4])
SW=[(2.0,1.75,3),(5.2,.9,1),(8.6,.9,1),(10.4,.8,1),(13.2,1.4,2),(16.4,.9,1),(19.4,1.4,2),(21.3,.9,1)]
for T in(Lf,Rt):
    ops=[]; AR=T is Rt
    for y,w,k in SW:
        y+=.9
        if AR and y<12: continue
        ops.append((y-w/2,y+w/2,3.8,5.1,k,'pvc')); g=min(w,1.35); ops.append((y-g/2,y+g/2,.55,1.95,min(k,2),'pvc')); g=min(w,1.3); ops.append((y-g/2,y+g/2,6.75,8.25 if k>1 else 8.1,1,'dframe'))
    if AR:
        for y,w,k in((4.35,1.8,3),(7.37,1.35,2),(10.08,1.8,3)):
            ops.append((y-w/2,y+w/2,3.7,5.15,k,'pvc')); ops.append((y-.6,y+.6,.55,1.95,2,'pvc')); ops.append((y-.55,y+.55,6.75,8.2,1,'dframe'))
    lay('lo'); wall('wall',T,.3,DEP-.3,-.6,5.5,[o[:4] for o in ops if o[2]<6]); lay('hi'); wall('wall',T,.3,DEP-.3,5.5,6.05,[]); wall('wall',T,1.5,DEP-.3,6.05,8.95,[o[:4] for o in ops if o[2]>6])
    for o in ops: lay('hi' if o[2]>6 else 'lo'); window(T,o[:4],o[5],o[4],depth=1.7,real=A.get('apt')=='1' and AR and 3<o[2]<5 and o[0]<11.9)
    lay('hi'); box('steel',1.1,DEP+.05,-.06,.34,8.95,9.04,.004,T)
    for y in(1.35,5.85 if AR else 9.9,17.8):
        lay('lo'); box('black',y-.055,y+.055,-.13,-.02,-.2,5.42,.01,T); lay('hi'); box('black',y-.055,y+.055,-.13,-.02,5.42,8.5,.01,T); box('black',y-.13,y+.13,-.2,-.01,8.5,8.78,.01,T)
        for z in(1,3.2,5.2,7.6): lay('hi' if z>5.4 else 'lo'); box('black',y-.08,y+.08,-.14,0,z,z+.03,.002,T)
lay('lo')
opsB=[]
for z in(.55,3.75,6.8):
    for x in(-11.5,-8,-4.5,-1.5,1.5,4.5,8,11.5): opsB.append((x-.65,x+.65,z,z+1.45,2))
wall('wall',Bk,-HW,HW,-.6,5.5,[o[:4] for o in opsB if o[2]<6]); lay('hi'); wall('wall',Bk,-HW,HW,5.5,8.95,[o[:4] for o in opsB if o[2]>6])
for o in opsB: lay('hi' if o[2]>6 else 'lo'); window(Bk,o[:4],'pvc',2)
lay('lo')
# details on facade
for s in(-1,1): box('signw',s*7.72-.09,s*7.72+.09,-.07,0,4.92,5.1,.008)
for x in(-.62,-.36):
    tube('brass',[(x+.075*math.cos(a),-.03,5.16+.075*math.sin(a)) for a in(2*math.pi*i/20 for i in range(21))],.011)
box('black',.33,.5,-.16,0,0,5.45,.008)
# ---------------------------------------------------------------- balcony level 2
lay('hi'); BF=-.55; bz0,bz1=5.42,6.1
box('white',-HW-.38,HW+.38,BF,0,bz0,bz1,.01)
for s in(-1,1): box('white',s*HW,s*(HW+.38),0,1.2,bz0,bz1,.01)
box('steel',-HW-.41,HW+.41,BF-.03,BF+.12,bz1,bz1+.025,.003)
box('white',-1.05,1.05,BF,BF+.22,bz1,7.0,.01); box('steel',-1.08,1.08,BF-.02,BF+.24,7.0,7.025,.003)
box('white',-.18,.18,BF+.2,1.2,bz1,8.7,.004)
box('black',.33,.5,BF-.1,BF,bz0-.02,7.08,.008); box('black',.33,.5,BF-.02,0,bz0-.14,bz0,.006)
box('conc',-HW,HW,BF+.05,1.3,5.95,6.12,0)
for s in(-1,1):
    x0,x1=1.07,HW+.3; n=10; w=(x1-x0)/n; y=BF+.07
    for i in range(n): box('rail',s*(x0+i*w+.008),s*(x0+(i+1)*w-.008),y,y+.014,bz1+.1,7.02,0)
    box('black',s*x0,s*(x1+.02),y-.03,y+.045,bz1+.03,bz1+.13,.004); box('black',s*x0,s*(x1+.02),y-.018,y+.032,7.01,7.045,.004)
    box('black',s*(x0),s*(x0+.05),y-.03,y+.04,bz1,7.04,.004)
    for i in range(1): box('rail',s*(x1),s*(x1+.014),y+.02+i*1.15,y+1.15+i*1.15,bz1+.1,7.02,0)
    box('black',s*(x1-.03),s*(x1+.04),y,1.2,bz1+.03,bz1+.13,.004); box('black',s*(x1-.02),s*(x1+.03),y,1.2,7.01,7.045,.004)
    for x,w in((12.85,.8),(5.95,.78),(.78,.5)): box('cream',s*x-w/2,s*x+w/2,-.05,.85,6.1,8.5,.008)
T2=lambda v:Vector((v.x,v.y+1.2,v.z))
o2=[(-11.5,-9.8,6.12,8.2,2),(-9.45,-8.6,6.75,8.15,1),(-5.3,-4.45,6.75,8.15,1),(-2.75,-1.05,6.12,8.2,2),(1.05,2.75,6.12,8.2,2),(4.45,5.3,6.75,8.15,1),(8.2,10.0,6.12,8.2,2),(10.9,12.4,6.75,8.15,2)]
wall('wall3',T2,-HW,-.0,6.0,8.9,[o[:4] for o in o2 if o[0]<0]); wall('wall',T2,0,HW,6.0,8.9,[o[:4] for o in o2 if o[0]>0])
for o in o2: window(T2,o[:4],'dframe',o[4],lit=True if GOLD else None,sill=False,cur=random.choice([1,2,3]))
# wood ceiling right, steel trusses left
for i in range(18): y=BF-.05+i*.1; box('wood',.2,HW+.4,y,y+.088,8.48,8.5,0)
box('dframe',-HW-.4,HW+.4,BF-.1,1.25,8.52,8.56,0)
for i in range(16):
    x=-.9-i*.86
    if x<-HW-.4: break
    a,b=8.14,8.44; bar('black',(x,BF,b),(x,1.18,b),.035); bar('black',(x,BF+.1,a+.1),(x,1.18,a-.06),.035)
    P=[(x,BF+.1+k*.26,(b if k%2 else a+.1-.0225*k)) for k in range(7)]
    for p,q in zip(P,P[1:]): bar('black',p,q,.022)
for y in(-.3,.5): bar('black',(-HW-.25,y,8.46),(-.3,y,8.46),.05)
# balcony furniture + spots
for x in(-12.2,-7.4,-3.6,3.6,7.2,12.4): box('spot',x-.05,x+.05,.1,.2,8.465 if x>0 else 8.44,8.475 if x>0 else 8.45,0)
for s,x in((1,7.2),(-1,-7.2)):
    box('dframe',x-.5,x+.5,.1,.75,6.8,6.84,.005)
    for a in(-.45,.45):
        for b in(.15,.7): box('dframe',x+a-.02,x+a+.02,b-.02,b+.02,6.12,6.8,0)
    for a in(-.85,.85): box('conc',x+a-.24,x+a+.24,.2,.65,6.5,6.56,.01); box('conc',x+a+math.copysign(.21,a)-.02,x+a+math.copysign(.21,a)+.02,.2,.65,6.56,6.97,.01)
# ---------------------------------------------------------------- fascia 1 + level 3
f1=BF-.2; X1=HW+.55
panels(F,-X1,X1,f1,8.14,9.02)
for T in(Lf,Rt): panels(T,f1+.05,1.6,-.55,8.14,9.02,1.42)
box('dframe',-X1+.03,X1-.03,f1+.05,1.6,8.88,8.98,0)
box('conc',-HW-.2,HW+.2,1.2,DEP,8.85,9.0,0)
panels(F,-X1+.45,-.35,f1+.3,9.02,9.5)
for y0 in(1.4,): panels(Lf,f1+.35,1.6,-.1,9.02,9.5)
X3=11.6; Y3=4.6; f2=1.5; X2=13.6
T3=lambda v:Vector((v.x,v.y+Y3,v.z))
o3=[(-10.6,-8.2,9.05,11.4,3),(-7.2,-4.9,9.05,11.4,2),(-3.8,-1.4,9.05,11.4,2),(1.4,4.2,9.05,11.4,3),(5.4,8.2,9.05,11.4,3),(9.2,10.8,9.05,11.4,2)]
wall('wall3',T3,-X3,0,9.0,12.75,[o[:4] for o in o3 if o[0]<0]);wall('wall',T3,0,X3,9.0,12.75,[o[:4] for o in o3 if o[0]>0])
for o in o3: window(T3,o[:4],'dframe',o[4],lit=True if GOLD else None,sill=False)
box('wall',-X3,-X3+.3,Y3+.3,DEP-1.5,9.0,12.75,0);box('wall',X3-.3,X3,Y3+.3,DEP-1.5,9.0,12.75,0);box('wall',-X3,X3,DEP-1.8,DEP-1.5,9.0,12.75,0)
# roof 2 (big overhang)
z20,z21=12.35,13.3
panels(F,-X2,X2,f2,z20,z21,1.4)
Ls=lambda v:Vector((-X2+v.y,v.x,v.z)); Rs=lambda v:Vector((X2-v.y,v.x,v.z)); Bs=lambda v:Vector((v.x,DEP+.6-v.y,v.z))
panels(Ls,f2+.05,DEP+.55,0,z20,z21,1.5);panels(Rs,f2+.05,DEP+.55,0,z20,z21,1.5);panels(Bs,-X2,X2,0,z20,z21,1.5)
box('dframe',-X2+.05,X2-.05,f2+.06,DEP+.5,12.95,13.1,0)
for i in range(32): y=f2+.06+i*.1; box('wood',.15,X2-.1,y,y+.088,12.47,12.49,0)
box('wood',X3,X2-.1,Y3,DEP+.4,12.47,12.49,0)
# awning left
for i in range(9):
    x0=-X2+.35+i*1.47; x1=x0+1.43
    if x1>-.2: x1=-.2
    zf,zb=12.42,12.72; n=6
    vs=[];fs=[]
    for k in range(n+1):
        u=k/n; y=f2+.15+u*3.2; z=zf+(zb-zf)*u-.05*math.sin(math.pi*u); vs+=[(x0,y,z),(x1,y,z)]
    for k in range(n): fs.append((2*k,2*k+1,2*k+3,2*k+2))
    raw('cloth',vs,fs); bar('black',(x0-.02,f2+.1,zf-.05),(x0-.02,f2+3.35,zb-.05),.06,.09)
    bar('black',(x0-.02,f2+.2,zf-.1),(x0-.02,f2+1.5,zf-.28),.03);bar('black',(x0-.02,f2+1.5,zf-.28),(x0-.02,f2+2.6,zb-.12),.03)
box('black',-X2+.12,-X2+.27,f2+.12,f2+.27,9.0,z20+.2,.006); box('black',X2-.27,X2-.12,f2+.12,f2+.27,9.0,z20+.2,.006)
# side trusses under roof overhang, left
for i in range(26):
    y=1.6+i*.86; bar('black',(-X2+.1,y,12.55),(-X3,y,12.55),.04);bar('black',(-X2+.1,y,12.4),(-X2+1.1,y,12.1),.03);bar('black',(-X2+1.1,y,12.1),(-X3,y,12.5),.03)
bar('black',(-X2+1.1,1.4,12.1),(-X2+1.1,DEP-.5,12.1),.045)
# stepped top
fa=f2+.28; panels(F,-10.6,10.6,fa,z21,13.88); panels(F,-7.4,7.4,fa+.12,13.88,14.34)
for T,X in((lambda v:Vector((-10.6+v.y,v.x,v.z)),0),(lambda v:Vector((10.6-v.y,v.x,v.z)),0)): panels(T,fa+.05,fa+5,0,z21,13.88)
for T in((lambda v:Vector((-7.4+v.y,v.x,v.z))),(lambda v:Vector((7.4-v.y,v.x,v.z)))): panels(T,fa+.17,fa+5,0,13.88,14.34)
box('roofm',-X2+.06,X2-.06,f2+.4,DEP+.5,13.15,13.28,0);box('roofm',-10.5,10.5,fa+.1,fa+5,13.8,13.86,0)
# divider lattice, AC
for k in range(16): bar('black',(.05,f2+.15+k*.15,9.05),(.05,f2+.15+k*.15,12.4),.03)
for k in range(9):  bar('black',(.05,f2+.1,9.2+k*.35),(.05,f2+2.5,9.2+k*.35),.03)
box('acwhite',.45,1.25,-.25,.08,9.12,9.7,.02); tube('dframe',[(.8+.2*math.cos(a),-.265,9.41+.2*math.sin(a)) for a in(2*math.pi*i/24 for i in range(25))],.012)
for r in(.06,.11,.16): tube('dframe',[(.8+r*math.cos(a),-.265,9.41+r*math.sin(a)) for a in(2*math.pi*i/20 for i in range(21))],.004)
for i in range(12): x=1.4+i*1.12; box('black',x-.012,x+.012,-.42,-.39,9.0,9.9,0)
for z in(9.3,9.6,9.9): box('black',1.4,13.7,-.42,-.39,z-.012,z+.012,0)
# trough of the hedge
box('dframe',1.4,13.7,-.35,.2,9.02,9.3,.01);box('dframe',13.3,13.8,.2,22,9.02,9.3,.01)
# ---------------------------------------------------------------- entrances
lay('lo')
def ent(s,num):
    X=lambda x:s*x
    py=-2.6
    for x,w_ in((1.12,.07),(4.06,.125)): box('black',X(x)-w_,X(x)+w_,py-.16,py+.16,0,3.44,.008)
    box('black',X(.99),X(5.45),py-.06,py+.06,3.32,3.46,.006); box('black',X(1.0),X(5.45),py+.55,py+.62,3.36,3.46,.004)
    for x in(1.1,1.9,2.8,3.7,4.6,5.4): box('black',X(x)-.02,X(x)+.02,py-.25,py+.8,3.46,3.52,0); box('black',X(x)-.015,X(x)+.015,py-.2,py-.17,3.52,3.6,0)
    box('canopy',X(.9),X(5.6),py-.3,py+.85,3.6,3.615,0); box('black',X(.9),X(5.6),py-.32,py-.29,3.585,3.63,0)
    for i in range(5): x=4.42+i*.235; box('black',X(x)-.022,X(x)+.022,py-.14,py+.14,.42,3.34,.004)
    box('conc',X(4.22),X(5.55),py-.22,py+.6,0,.42,.015)
    # stepped inner portals
    for y,x0,x1,z in((-1.75,1.2,4.0,3.2),(-.95,1.25,3.78,2.82)):
        for x in(x0,x1): box('black',X(x)-.05,X(x)+.05,y-.05,y+.05,0,z,.004)
        box('black',X(x0-.1),X(x1+.35),y-.04,y+.04,z-.02,z+.07,.003); box('black',X(x1-.75),X(x1),y-.03,y+.03,z-.42,z-.36,.003)
        for q in(.02,.27,.52): box('black',X(x1-q)-.022,X(x1-q)+.022,y-.03,y+.03,z-.4,z,0)
        for q in(.25,1.1,1.95,2.7): box('black',X(x0+q)-.015,X(x0+q)+.015,y-.35,y+.35,z+.07,z+.12,0)
        box('canopy',X(x0-.12),X(x1+.42),y-.4,y+.42,z+.13,z+.143,0); box('black',X(x0-.12),X(x1+.42),y-.42,y-.39,z+.12,z+.16,0)
        for x in(x1,): box('black',X(x)-.03,X(x)+.03,y,y+.85,z-.05,z+.03,0); box('black',X(x)-.03,X(x)+.03,y,y+.85,z-.42,z-.36,0)
    box('black',X(1.15),X(3.5),-.62,.02,2.72,2.8,.004)
    # door
    c=X(2.25); box('black',c-1.1,c+1.1,.12,.3,2.24,2.38,.005)
    for a in(-1,1): box('black',c+a*1.1,c+a*1.0,.05,.3,0,2.3,.005)
    for a in(-1,1):
        x0,x1=c+a*.01,c+a*.99; lo,hi=min(x0,x1),max(x0,x1)
        box('dframe',lo,lo+.13,.16,.22,.03,2.24,.004);box('dframe',hi-.13,hi,.16,.22,.03,2.24,.004);box('dframe',lo,hi,.16,.22,.03,.32,.004);box('dframe',lo,hi,.16,.22,2.02,2.24,.004)
        for k in range(1,7): box('dframe',lo+.13,hi-.13,.17,.21,.32+k*.2,.34+k*.2,0)
        box('dglass',lo+.1,hi-.1,.185,.195,.3,2.05,0); hx=c+a*.2; tube('steel',[(hx,.07,.75),(hx,.07,1.65)],.016); 
        for z in(.85,1.55): tube('steel',[(hx,.07,z),(hx,.17,z)],.01,6)
    quad('room',(c-1.1,2.6,0),(c+1.1,2.6,0),(c+1.1,2.6,2.6),(c-1.1,2.6,2.6)); quad('roomfl',(c-1.1,.25,.01),(c+1.1,.25,.01),(c+1.1,2.6,.01),(c-1.1,2.6,.01))
    for a in(-1,1): quad('room',(c+a*1.1,.3,0),(c+a*1.1,2.6,0),(c+a*1.1,2.6,2.6),(c+a*1.1,.3,2.6))
    quad('lamp',(c-.4,1,2.5),(c+.4,1,2.5),(c+.4,1.4,2.5),(c-.4,1.4,2.5))
    for x in(1.7,2.8): box('spot',X(x)-.04,X(x)+.04,-.34,-.26,2.705,2.715,0)
    cu=bpy.data.curves.new('n'+num,'FONT'); cu.body=num; cu.size=.26; cu.extrude=.012; cu.align_x='CENTER'; ob=bpy.data.objects.new('Broj '+num,cu); ob.location=(c+(.0),-.02,2.46); ob.rotation_euler=(math.pi/2,0,0); cu.materials.append(M['num']); sc.collection.objects.link(ob)
ent(-1,'37'); ent(1,'35')
# chevron screen
py=-2.6; a,b,z0,z1=-.96,.96,.42,3.18
for x in(a,b): box('black',x-.025,x+.025,py-.025,py+.025,z0,z1,0)
box('black',a,b,py-.025,py+.025,z0,z0+.05,0);box('black',a,b,py-.025,py+.025,z1-.05,z1,0);box('black',-.02,.02,py-.02,py+.02,z0,z1,0)
z=-.75
while z<z1-.1:
    for s in(-1,1):
        p0,p1=(0,z),(s*.96,z+1.12)
        def at(zz): u=(zz-p0[1])/(p1[1]-p0[1]); return (p0[0]+(p1[0]-p0[0])*u,zz)
        q0=at(z0) if p0[1]<z0 else p0; q1=at(z1) if p1[1]>z1 else p1
        if p1[1]>z0: bar('black',(q0[0],py,q0[1]),(q1[0],py,q1[1]),.032,.03)
    z+=.3
box('conc',-1.0,1.0,py-.22,py+.75,0,.42,.015)
# fence on plinth
for s in(-1,1):
    x0,x1=5.62,14.5; y=-2.35
    box('conc',s*x0,s*x1,y-.13,y+.13,-.5,.38,.012); box('conc',s*(x1-.26),s*x1,y,0,-.5,.38,.012)
    n=int((x1-x0)/.125)
    for i in range(n+1): x=s*(x0+(x1-x0)*i/n); box('black',x-.02,x+.02,y-.012,y+.012,.46,1.5,0)
    for z in(.46,1.47): box('black',s*x0,s*x1,y-.02,y+.02,z,z+.04,.002)
    for i in range(5): x=s*(x0+(x1-x0)*i/4); box('black',x-.035,x+.035,y-.035,y+.035,.38,1.56,.004)
    for i in range(17): yy=y+.13*(i+1); box('black',s*(x1-.13)-.012,s*(x1-.13)+.012,yy-.02,yy+.02,.46,1.5,0)
    box('black',s*(x1-.13)-.02,s*(x1-.13)+.02,y,0,1.47,1.51,0)
    for x in(6.5,9.6,12.4): box('blue',s*x-.2,s*x+.2,y-.04,y-.03,1.18,1.48,.002);box('signw',s*x-.15,s*x+.15,y-.043,y-.04,1.22,1.27,0);box('signw',s*x-.06,s*x+.06,y-.043,y-.04,1.31,1.44,0)
# ---------------------------------------------------------------- ground
lay('env'); box('paver',-15.2,15.2,-4.6,0,-.5,0,0); box('conc',-160,160,-4.78,-4.6,-.5,.0,.015)
box('asphalt',-160,160,-40,-4.78,-.6,-.13,0)
box('dframe',-6.1,-5.4,-12.3,-11.6,-.2,-.126,.004)
for x in(-13,-10.4,-7.8,-5.2,5.2,7.8,10.4,13): quad('paint',(x-.055,-9.6,-.127),(x+.055,-9.6,-.127),(x+.055,-4.95,-.127),(x-.055,-4.95,-.127))
box('paver',-160,-15.2,-4.6,-2.6,-.5,-.01,0);box('paver',15.2,160,-4.6,-2.6,-.5,-.01,0)
box('soil',-160,-14.4,-2.6,90,-.5,-.06,0);box('soil',14.4,160,-2.6,90,-.5,-.06,0);box('soil',-14.4,14.4,24,90,-.5,-.06,0)
# white planter with thujas
box('white',-.95,1.25,-5.6,-4.95,-.13,.42,.03)
# neighbours
def house(x0,x1,y0,y1,h,mat,roof):
    ops=[]
    n=int((x1-x0)/2.9)
    for f in range(int(h//2.9)):
        for i in range(n): c=x0+(i+.5)*(x1-x0)/n; ops.append((c-.75,c+.75,.9+f*2.9,2.3+f*2.9))
    T=lambda v:Vector((v.x,v.y+y0,v.z)); wall(mat,T,x0,x1,-.5,h,ops)
    for o in ops: window(T,o,'pvc',2,depth=1.5)
    for x,sg in((x0,1),(x1,-1)):
        U=(lambda v,x=x,sg=sg:Vector((x+sg*v.y,v.x,v.z))); oo=[(y0+2+i*3.4,y0+3.3+i*3.4,.9+f*2.9,2.3+f*2.9) for i in range(int((y1-y0-2)//3.4)) for f in range(int(h//2.9))]
        wall(mat,U,y0+.3,y1,-.5,h,oo)
        for o in oo: window(U,o,'pvc',2,depth=1.5)
    box(mat,x0,x1,y1-.3,y1,-.5,h,0); box('conc',x0-.5,x1+.5,y0-.5,y1+.5,h,h+.2,.02)
    if roof=='tile':
        a,b,c_,d=(x0-.6,y0-.6,h+.2),(x1+.6,y0-.6,h+.2),(x1+.6,y1+.6,h+.2),(x0-.6,y1+.6,h+.2); q=min(x1-x0,y1-y0)/2; ym=(y0+y1)/2; e,g=(x0+q,ym,h+.2+q*.42),(x1-q,ym,h+.2+q*.42)
        raw('tile',[a,b,c_,d,e,g],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)])
    box('black',x0+.25,x0+.35,y0-.1,y0-.01,0,h,0)
    for f in range(1,int(h//2.9)):
        c=x0+(x1-x0)*.72; box('conc',c-1.8,c+1.8,y0-1.1,y0,f*2.9-.12,f*2.9+.05,.01); box('black',c-1.8,c+1.8,y0-1.08,y0-1.05,f*2.9+.95,f*2.9+1.0,0)
        for i in range(25): box('black',c-1.8+i*.15-.008,c-1.8+i*.15+.008,y0-1.07,y0-1.055,f*2.9+.05,f*2.9+.95,0)
t=NT('tile'); wv=t.n('ShaderNodeTexWave'); t.set(wv,'Vector',t.pos()); wv.inputs['Scale'].default_value=1.4; n=t.noise(3,6); t.pr(t.mix(t.rng(n,.3,.7,0,1),srgb(122,66,46),srgb(158,96,70)),.85,0,t.bump(wv.outputs[1],.6,.04)); M['tile']=t.m
house(-35,-20,2.0,16,8.9,'beige','tile'); house(20.5,34,2.4,15,8.9,'salmon','tile')
house(-56,-41,3,16,11.8,'cream','flat'); house(40,55,3,17,11.8,'beige','tile'); house(62,78,2,18,14.7,'white','flat'); house(-80,-63,4,20,14.7,'salmon','flat')
house(-44,-28,34,48,14.7,'beige','tile'); house(24,40,36,50,11.8,'white','tile'); house(50,66,34,50,14.7,'cream','flat')
# ---------------------------------------------------------------- flush meshes
def flush():
    for (ly,mat,bev),(V,F_) in G.items():
        me=bpy.data.meshes.new(mat); me.from_pydata([tuple(v) for v in V],[],F_); me.materials.append(M[mat]); me.update()
        ob=bpy.data.objects.new(f'{ly}|{mat}|{bev}',me); coll(ly.split('|')[0]).objects.link(ob)
        if bev==-1: me.shade_smooth()
        if bev>0:
            m=ob.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2; m.limit_method='ANGLE'
    G.clear()
flush()
# opposite block, only for reflections
for f in range(10):
    z=f*3; box('opp',-34,34,-34,-30,z+2.3,z+3,0)
    for i in range(18): x=-34+i*4; box('opp',x,x+1.7,-34,-30.0,z,z+2.3,0); box('dframe',x+1.7,x+4,-32.2,-32,z,z+2.3,0)
    for i in range(9): x=-32+i*8; box('opp',x,x+4.4,-30,-28.6,z+2.85,z+3,0); box('canopy',x,x+4.4,-28.65,-28.6,z+3,z+3.95,0)
bef=set(sc.objects); flush()
for o in set(sc.objects)-bef: o.visible_camera=False; o.visible_shadow=False; o.visible_diffuse=False; o.name='REF_'+o.name
# ---------------------------------------------------------------- vegetation
def rv(): 
    while 1:
        v=Vector((random.uniform(-1,1),)*1+(random.uniform(-1,1),random.uniform(-1,1)))
        if .02<v.length<1: return v
def clump(name,mat,n,R,ll,lw,droop=.2,shape=None,twigs=True):
    V=[];F_=[];
    for i in range(n):
        p=rv(); p=p.normalized()*(p.length**.45)
        if shape: p=shape(p)
        p=p*R; d=(p.normalized()*.7+rv()*.8+Vector((0,0,-droop))).normalized(); s=d.cross(rv()).normalized(); u=s.cross(d)
        l=ll*random.uniform(.65,1.25); w=lw*random.uniform(.7,1.2); b=len(V)
        V+=[p,p+d*l*.35+s*w*.5+u*l*.06,p+d*l*.35-s*w*.5+u*l*.06,p+d*l*.72+s*w*.36,p+d*l*.72-s*w*.36,p+d*l-u*l*.1]
        F_+=[(b,b+1,b+2),(b+1,b+3,b+4,b+2),(b+3,b+5,b+4)]
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F_); me.materials.append(M[mat]); me.shade_smooth(); return me
veg=bpy.data.collections.new('Zelenilo'); sc.collection.children.link(veg)
def put(me,loc,s=1,rot=None,coll=None):
    coll=coll or veg
    o=bpy.data.objects.new(me.name,me); o.location=loc; o.rotation_euler=rot or (random.uniform(0,6.3),random.uniform(0,6.3),random.uniform(0,6.3)); o.scale=(s,s,s) if not isinstance(s,tuple) else s; coll.objects.link(o); return o
hA=[clump('hedge',m,750,.42,.075,.034,.25) for m in('leafA','leafA','leafB')]
def hedge(p0,p1,h,w,dens,hang=0):
    p0=Vector(p0);p1=Vector(p1); L_=(p1-p0).length; side=Vector((-(p1-p0).y,(p1-p0).x,0)).normalized()
    for i in range(int(L_*dens)):
        t_=random.random(); q=p0.lerp(p1,t_); top=h*(1+.28*noise.noise((q.x*.55,q.y*.55,3)))
        put(random.choice(hA),q+side*random.uniform(-w,w)+Vector((0,0,random.uniform(0,1)**.7*top-hang*random.random()**3)),random.uniform(.55,1.0))
veg_main=veg; veg=coll('hi'); hedge((1.7,-.08,9.25),(13.5,-.08,9.25),.72,.14,17,.05); hedge((13.55,.1,9.3),(13.55,21.5,9.3),.75,.2,15,.8); hedge((12.7,.1,9.5),(13.6,.1,9.5),1.35,.2,22,0); veg=veg_main
# thuja
th=[clump('thuja','thuja',16000,1,.13,.04,-.5,lambda p:Vector((p.x*(1-.75*max(0,p.z)),p.y*(1-.75*max(0,p.z)),p.z))) for _ in range(2)]
for x in(-.55,.15,.85): put(th[int(x>0)],(x,-5.28,.85+random.uniform(-.04,.04)),(.33,.31,.56+random.uniform(-.05,.05)),(0,0,random.uniform(0,6)))
# tufts in planters
def tuft(name,n,h):
    V=[];F_=[]
    for i in range(n):
        a=random.uniform(0,6.28); r=random.random()*.12; b=Vector((math.cos(a)*r,math.sin(a)*r,0)); lean=random.uniform(.1,.6); H=h*random.uniform(.6,1.1); d=Vector((math.cos(a),math.sin(a),0)); s=Vector((-d.y,d.x,0))*.006; k=len(V)
        for j in range(5): u=j/4; c=b+d*lean*H*u*u+Vector((0,0,H*u*(1-.18*u))); V+=[c+s*(1-u*.8),c-s*(1-u*.8)]
        F_+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(4)]
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F_); me.materials.append(M['lav']); return me
tf=[tuft('trava',150,.6) for _ in range(3)]
for s in(-1,1):
    for i in range(16): put(random.choice(tf),(s*random.uniform(4.3,5.5),random.uniform(-2.7,-2.1),.42),random.uniform(.6,1.1),(0,0,random.uniform(0,6)))
    for i in range(8): put(random.choice(hA),(s*(4.75)+random.uniform(-.25,.25),-2.3+random.uniform(-.2,.2),.85+random.uniform(-.2,.35)),random.uniform(.45,.7))
for i in range(26): put(random.choice(tf),(random.uniform(-.9,.9),random.uniform(-2.7,-2.0),.42),random.uniform(.6,1.1),(0,0,random.uniform(0,6)))
for i in range(10): put(random.choice(hA),(random.uniform(-.35,.35),-2.2+random.uniform(-.2,.2),random.uniform(.7,1.5)),random.uniform(.4,.65))
# trees
lc=[clump('krosna',m,230,.62,.13,.06,.35) for m in('leafA','leafB','leafA')]
def tree(name,H,seed,leaves=True):
    random.seed(seed); col=bpy.data.collections.new(name); tips=[]
    def grow(p,d,L_,r,lev):
        pts=[p.copy()];rad=[r]; n=6
        for k in range(n):
            d=(d+rv()*(.10+.05*lev)+Vector((0,0,.05))).normalized(); p=p+d*L_/n; pts.append(p.copy()); rad.append(r*(1-.45*(k+1)/n))
            if lev>=2 and k>=2: tips.append(p.copy())
        tube('bark',pts,rad,10 if lev<2 else 5)
        if lev<4:
            for c in range(random.randint(2,3) if lev else random.randint(4,5)):
                a=random.uniform(0,6.28); s=d.cross(Vector((.3,.8,.1))).normalized(); u=s.cross(d); sp=random.uniform(.45,.85); nd=(d*math.cos(sp)+(s*math.cos(a)+u*math.sin(a))*math.sin(sp)).normalized()
                k=random.randint(3,n); grow(pts[k],nd,L_*random.uniform(.6,.8),rad[k]*.68,lev+1)
    grow(Vector((0,0,0)),Vector((0,0,1)),H*.36,H*.022,0)
    V,F_=G.pop((LAY,'bark',-1)); me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F_); me.materials.append(M['bark']); me.shade_smooth(); col.objects.link(bpy.data.objects.new(name,me))
    if leaves:
        for q in random.sample(tips,min(len(tips),520)): put(random.choice(lc),q+rv()*.25,random.uniform(.6,1.15),coll=col)
    return col
tr=[tree('Drvo1',9.5,3),tree('Drvo2',8.5,11),tree('Drvo3',7,21)]
def inst(col,loc,s,r):
    e=bpy.data.objects.new('i_'+col.name,None); e.instance_type='COLLECTION'; e.instance_collection=col; e.location=loc; e.scale=(s,s,s); e.rotation_euler=(0,0,r); veg.objects.link(e); return e
random.seed(5)
for i,(x,y,s) in enumerate([(-17.2,3.5,.85),(-17.4,11,.95),(-16.9,18,.9),(17.2,1.8,.62),(17.4,8,.85),(17,15,.9),(-24,24,1.2),(-12,31,1.25),(-2,33,1.2),(8,31,1.3),(18,29,1.2),(28,24,1.2),(-34,22,1.2),(38,14,1.1),(-39,8,1.1),(-27.5,-15.2,1.12),(-18.1,-16.6,.95),(-22.5,.2,.8),(21.3,-.4,.66),(30,-.6,.8),(37,1,.95),(-37.5,0,.95),(46,-.5,.85),(59,0,1),(-59,0,1),(81,0,1)]+[(random.uniform(-110,120),random.uniform(52,150),random.uniform(1,1.5)) for _ in range(170)]): inst(tr[i%3],(x,y,-.1),s,random.uniform(0,6))
for s in(-1,1):
    for i in range(110): put(random.choice(hA),(s*random.uniform(15,18.6),random.uniform(-1.6,20),random.uniform(0,.9)),random.uniform(.7,1.5))
# hills
NX,NY=130,90; vs=[];fs=[]
for j in range(NY):
    for i in range(NX):
        x=-1100+2200*i/(NX-1); y=-160+1160*j/(NY-1); h=math.hypot(x,y); k=min(1,max(0,(y+40)/200)); q=(noise.noise((x*.004,y*.003,1))*.55+noise.noise((x*.012,y*.012,5))*.2)
        vs.append((x,y,-.75+max(0,h-120)*.235*(.8+q)*k+(3*noise.noise((x*.03,y*.03,9)) if h>150 else 0)*k))
for j in range(NY-1):
    for i in range(NX-1): fs.append((j*NX+i,j*NX+i+1,j*NX+NX+i+1,j*NX+NX+i))
raw('hill',vs,fs,-1); flush()
if A.get('apt')=='1': exec(compile(open(os.path.join(OUT,'apt.py'),encoding='utf-8').read(),'apt.py','exec'),globals())
# ---------------------------------------------------------------- light
el,az=(13,-52) if GOLD else (42,-38)      # az: angle from facade normal (street side), minus = from the left
el_,az_=math.radians(el),math.radians(az)
sd=Vector((math.sin(az_)*math.cos(el_),-math.cos(az_)*math.cos(el_),math.sin(el_)))
su=bpy.data.lights.new('Sonce','SUN'); su.energy=6.2 if GOLD else 4.8; su.angle=math.radians(.6); su.color=(1,.66,.38) if GOLD else (1,.95,.87)
so=bpy.data.objects.new('Sonce',su); so.rotation_euler=(-sd).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(so)
w=bpy.data.worlds.new('Nebo'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear()
sky=nt.nodes.new('ShaderNodeTexSky'); en=[e.identifier for e in sky.bl_rna.properties['sky_type'].enum_items]
for q in('MULTIPLE_SCATTERING','NISHITA','SINGLE_SCATTERING'):
    if q in en: sky.sky_type=q; break
sky.sun_disc=False; sky.sun_elevation=el_; sky.sun_rotation=math.atan2(sd.x,sd.y)
bg=nt.nodes.new('ShaderNodeBackground'); ow=nt.nodes.new('ShaderNodeOutputWorld')
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.4); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.1; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.58; no.inputs['Distortion'].default_value=.35
rp=nt.nodes.new('ShaderNodeMapRange'); rp.inputs[1].default_value=.49; rp.inputs[2].default_value=.76; rp.inputs[3].default_value=0; rp.inputs[4].default_value=.6
mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; ids={i.identifier:i for i in mx.inputs}; K=nt.links.new
K(tc.outputs['Generated'],mp.inputs[0]);K(mp.outputs[0],no.inputs['Vector']);K(no.outputs[0],rp.inputs[0]);K(rp.outputs[0],ids['Factor_Float']);K(sky.outputs[0],ids['A_Color'])
SK=float(A.get('sky',.16 if GOLD else .12)); CL=1/SK
ids['B_Color'].default_value=(1.0*CL,.72*CL,.52*CL,1) if GOLD else (1.0*CL,1.0*CL,1.02*CL,1)
res=[o for o in mx.outputs if o.identifier=='Result_Color'][0]
if GOLD:
    sp=nt.nodes.new('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'],sp.inputs[0]); g1=nt.nodes.new('ShaderNodeMapRange'); g1.interpolation_type='SMOOTHSTEP'
    for i,q in enumerate((-.02,.46,.86,0)): g1.inputs[i+1].default_value=q
    K(sp.outputs[2],g1.inputs[0]); m2=nt.nodes.new('ShaderNodeMix'); m2.data_type='RGBA'; i2={i.identifier:i for i in m2.inputs}; K(g1.outputs[0],i2['Factor_Float']); K(res,i2['A_Color']); i2['B_Color'].default_value=(1.05*CL,.56*CL,.30*CL,1); res=[o for o in m2.outputs if o.identifier=='Result_Color'][0]
K(res,bg.inputs[0]); bg.inputs[1].default_value=SK; K(bg.outputs[0],ow.inputs[0])
# ---------------------------------------------------------------- cameras
def cam(name,loc,yaw,pitch,lens,ar,sy=0):
    c=bpy.data.cameras.new(name); c.lens=lens; c.sensor_width=36; c.sensor_fit='HORIZONTAL'; c.shift_y=sy; c.clip_end=2000; o=bpy.data.objects.new(name,c); o.location=loc; o.rotation_euler=(math.radians(90+pitch),0,math.radians(-yaw)); o['ar']=ar; sc.collection.objects.link(o); return o
C={'match':cam('match',(-1.35,-11.2,2.7),2.8,6.6,36*472/1919,1919/945),
   'hero':cam('hero',(-14.0,-23.5,2.7),28.5,0,26,16/9,.14),
   'left':cam('left',(-23,-8.5,2.6),47,9,17,1919/940),
   'right':cam('right',(19.5,-10.5,2.6),-42,9,18,1919/940),
   'front':cam('front',(0,-27,3.0),0,0,27,16/9,.105)}
if A.get('apt')=='1': C.update(apt_cams())
r=sc.render; r.engine='CYCLES'; cy=sc.cycles
p=bpy.context.preferences.addons['cycles'].preferences; dev='CPU'
for typ in('OPTIX','CUDA'):
    try:
        p.compute_device_type=typ; p.get_devices()
        for d in p.devices: d.use=(d.type==typ)
        if any(d.use for d in p.devices): dev='GPU'; break
    except Exception as e: print('dev',e)
cy.device=dev; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.012; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=9; cy.transparent_max_bounces=24; cy.glossy_bounces=4; cy.diffuse_bounces=4; cy.sample_clamp_indirect=6; cy.caustics_reflective=False; cy.caustics_refractive=False
r.use_persistent_data=True
sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except Exception as e: print(e)
sc.view_settings.exposure=float(A.get('ev',.35 if GOLD else .3))
r.image_settings.file_format='PNG' if A.get('fmt')=='png' else 'JPEG'; r.image_settings.quality=94
sc.camera=C['hero']; r.resolution_x=1920; r.resolution_y=1080
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,SAVE),compress=True)
if A.get('film'):
    exec(compile(open(os.path.join(OUT,A.get('fpy','film.py')),encoding='utf-8').read(),A.get('fpy','film.py'),'exec'),globals()); CAMS=[]
for c in CAMS:
    if c not in C: continue
    if A.get('apt')=='1': apt_mode(c)
    sc.camera=C[c]; r.resolution_x=W; r.resolution_y=int(W/C[c]['ar']); r.filepath=os.path.join(OUT,f"{A.get('tag','t')}_{c}_{LIGHT}"); bpy.ops.render.render(write_still=True); print('DONE',c,flush=True)
print('ALLDONE',flush=True)
