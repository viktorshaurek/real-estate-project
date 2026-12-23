# film=ext | film=dolly | film=pan
import time
FPS=24; SH=A['film']; FD=os.path.join(OUT,A.get('dir','kadri')); os.makedirs(FD,exist_ok=True)
STEP=int(A.get('step',1)); F0=int(A.get('f0',0)); F1=int(A.get('f1',10**6))
sc.render.fps=FPS; cy.adaptive_threshold=float(A.get('thr',.02)); r.dither_intensity=1.0
try: cy.denoising_use_gpu=True
except Exception as e: print(e)
cy.use_light_tree=True
def ss(t): t=max(0,min(1,t)); return t*t*t*(t*(6*t-15)+10)
def cr(P,t):
    n=len(P)-1; t=max(0,min(.999999,t))*n; i=int(t); u=t-i; p=[Vector(P[max(0,min(n,i+k))]) for k in(-1,0,1,2)]
    return .5*((2*p[1])+(p[2]-p[0])*u+(2*p[0]-5*p[1]+4*p[2]-p[3])*u*u+(3*p[1]-p[0]-3*p[2]+p[3])*u*u*u)
fc=bpy.data.cameras.new('film'); fo_=bpy.data.objects.new('film',fc); sc.collection.objects.link(fo_); fc.sensor_width=36; fc.sensor_fit='HORIZONTAL'; fc.clip_start=.03; fc.clip_end=2500; fo_.rotation_mode='QUATERNION'; sc.camera=fo_
H_=int(round(W*9/16/2)*2); r.resolution_x=W; r.resolution_y=H_
# leaves without glints, they would sparkle in motion
for mn in('leafA','leafB'):
    for nd in M[mn].node_tree.nodes:
        if nd.type=='BSDF_PRINCIPLED': nd.inputs['Roughness'].default_value=.85; nd.inputs['Specular IOR Level'].default_value=.12
# distant trees as single light meshes, a real wooded hill
import numpy as np
def far(col,k):
    V=[];F_=[]; T_=[o for o in col.objects if o.data.name.startswith('krosna')]; random.seed(k)
    for o in random.sample(T_,min(len(T_),58)):
        m=o.data; M4=Matrix.Translation(o.location)@o.rotation_euler.to_matrix().to_4x4()@Matrix.Scale(o.scale.x*1.75,4); n=len(V); V+=[tuple(M4@v.co) for v in m.vertices]; F_+=[tuple(i+n for i in p.vertices) for p in m.polygons]
    me=bpy.data.meshes.new('daleku'); me.from_pydata(V,[],F_); me.materials.append(M['leafA' if k%2 else 'leafB']); me.shade_smooth(); return me
FT_=[far(c,i) for i,c in enumerate(tr)]; random.seed(31); DZ=bpy.data.collections.new('daleku'); sc.collection.children.link(DZ)
def tr_far(x,y,z,s_): o=bpy.data.objects.new('d',random.choice(FT_)); o.location=(x,y,z); o.scale=(s_,)*3; o.rotation_euler=(0,0,random.uniform(0,6)); DZ.objects.link(o)
for e in list(veg.objects):
    if e.type=='EMPTY' and e.location.y>50: tr_far(e.location.x,e.location.y,-.3,e.scale.x*1.05); bpy.data.objects.remove(e)
def hz(x,y):
    h=math.hypot(x,y); k=min(1,max(0,(y+40)/200)); q=(noise.noise((x*.004,y*.003,1))*.55+noise.noise((x*.012,y*.012,5))*.2); return -.75+max(0,h-120)*.235*(.8+q)*k+(3*noise.noise((x*.03,y*.03,9)) if h>150 else 0)*k
if SH=='ext':
    for i in range(3600):
        a=random.uniform(-1.45,1.45); d=118+430*random.random()**1.35; x,y=d*math.sin(a),d*math.cos(a)
        if y>20 and noise.noise((x*.011,y*.011,3))>-.28: tr_far(x,y,hz(x,y)-.6,random.uniform(.85,1.5)*(1+d/900))
def aim(p,q,lens): fo_.location=p; fo_.rotation_quaternion=(Vector(q)-Vector(p)).to_track_quat('-Z','Y'); fc.lens=lens
def shoot(name):
    fp=os.path.join(FD,name); ext='.jpg' if r.image_settings.file_format=='JPEG' else '.png'
    if os.path.exists(fp+ext): return
    r.filepath=os.path.join(FD,'_tmp_%s_%d'%(SH,os.getpid())); t=time.time(); bpy.ops.render.render(write_still=True); os.replace(r.filepath+ext,fp+ext); print('F',name,round(time.time()-t,1),flush=True)
if SH=='ext':
    apt_mode('doll')
    for c in('hi','tavan'): COL[c].hide_render=False
    # --- upper floors as one block
    up=bpy.data.objects.new('gore',None); sc.collection.objects.link(up)
    for c in('hi','tavan'):
        for o in COL[c].all_objects:
            if o.parent is None: o.parent=up
    # --- furniture groups
    GR={}
    for o in COL['Mebel'].objects:
        n=o.name.split('|')[1]
        if n.startswith('luster'): o.hide_render=True; continue
        GR.setdefault(n,[]).append(o)
    def pri(n):
        for k,ws in enumerate((('kilim','patika'),('panel','tv_zid'),('kujna_dolna','kauc','krevet','garderober','komoda','polica','lavabo_1','lavabo_2','peralna','frizider','tus'),('kujna_ploca','kujna_gorna','biro','trpezariska','masicka','klupa','wc','orman'),('stol_','stolica','fotelja','nokna'))):
            if n.startswith(ws) and not n.endswith(('_ogledalo','_dekor')): return k
        return 5
    EM={}
    for n,L in GR.items():
        bb=[o.matrix_world@Vector(c) for o in L for c in o.bound_box]; lo=Vector([min(v[i] for v in bb) for i in range(3)]); hi_=Vector([max(v[i] for v in bb) for i in range(3)]); c=Vector(((lo.x+hi_.x)/2,(lo.y+hi_.y)/2,lo.z))
        e=bpy.data.objects.new('E_'+n,None); e.location=c; sc.collection.objects.link(e)
        for o in L: o.parent=e; o.matrix_parent_inverse=Matrix.Translation(-c)
        EM[n]=(e,c,L)
    order=sorted(EM,key=lambda n:(pri(n),EM[n][1].y*.8+(14-EM[n][1].x)*.35)); random.seed(4)
    FLY=int(15.0*FPS); DROP0=FLY-6; SPAN=int(5.4*FPS); DUR=int(.62*FPS); start={n:DROP0+SPAN*(i/(len(order)-1))**.92 for i,n in enumerate(order)}; tilt={n:(random.uniform(-.10,.10),random.uniform(-.10,.10)) for n in order}
    DONE=DROP0+SPAN+DUR; LON=DONE+4; END=DONE+int(2.6*FPS); print('GROUPS',len(order),'END',END,flush=True)
    def drop(n,f):
        e,c,L=EM[n]; t=(f-start[n])/DUR; vis=t>0
        for o in L: o.hide_render=not vis
        if not vis: return
        H=4.6
        if t<1: z=H*(1-t*t); s_=ss(min(1,t/.34)); k=1-t
        else:
            q=(t-1)*DUR/FPS; T1=.24; h1=.10 if c.z<FL+1 else .02
            if q<T1: x=q/T1; z=4*h1*x*(1-x); k=.12*x*(1-x)*4
            elif q<T1+.14: x=(q-T1)/.14; z=4*h1*.18*x*(1-x); k=0
            else: z=0;k=0
            s_=1
        if n.startswith(('kilim','patika')): z*=.5
        e.location=c+Vector((0,0,z)); e.rotation_euler=(tilt[n][0]*k,tilt[n][1]*k,0); e.scale=(s_,)*3
    lts=[(o.data,o.data.energy) for o in COL['svetla'].objects]
    KN=[(0,(-20,-46,23),(1,8,8),27),(2.2,(-17,-33.5,10.5),(0,6,7.2),26.4),(4.0,(-14.5,-25.2,3.8),(0,4.6,6.4),26),(5.8,(-6.5,-27.2,3.1),(0,4,6.3),26),(7.6,(4,-27.6,3.3),(.2,4,6.2),26),(9.2,(13.5,-25,4.4),(1.5,4,6),26),(10.6,(20.3,-19.3,8.8),(3.6,4.5,5.4),26.5),(12.2,(22.3,-9,17),(6.5,5.3,4.4),28.5),(13.8,(19,1.6,22.4),(8.6,5.8,3.5),30.6),(15.0,(15.4,6,21.35),(9.05,6,3.25),31.2)]
    KT=[k[0] for k in KN]; KV=[Vector.Fill(7) for k in KN]
    for v,k in zip(KV,KN): v[:]=(*k[1],*k[2],k[3])
    KD=[Vector.Fill(7,0.0)]+[(KV[i+1]-KV[i-1])/(KT[i+1]-KT[i-1]) for i in range(1,len(KN)-1)]+[Vector.Fill(7,0.0)]
    def path(t):
        t=max(0,min(KT[-1],t)); i=max(0,min(len(KT)-2,next((q for q in range(len(KT)-1) if t<=KT[q+1]),len(KT)-2))); h=KT[i+1]-KT[i]; u=(t-KT[i])/h
        return KV[i]*(2*u**3-3*u*u+1)+KD[i]*(h*(u**3-2*u*u+u))+KV[i+1]*(-2*u**3+3*u*u)+KD[i+1]*(h*(u**3-u*u))
    PP=[KN[-1][1]]; TT=[KN[-1][2]]; LR=(int(10.2*FPS),int(13.6*FPS))
    def state(f):
        u=f/FLY
        if u<1: v=path(f/FPS); aim(v[:3],v[3:6],v[6])
        else:
            q=(f-FLY)/(END-FLY); q=ss(q); a=Vector(PP[-1]); b=Vector(TT[-1]); p=a.lerp(b,.045*q)+Vector((0,-.35*q,0)); aim(p,b,31.2)
        t=(f-LR[0])/(LR[1]-LR[0]); t=max(0,min(1,t)); up.location=(-75*max(0,(t-.12)/.88)**2.6,14*max(0,(t-.12)/.88)**2.6,5.5*ss(t/.55)); COL['hi'].hide_render=COL['tavan'].hide_render=(t>=1)
        for n in order: drop(n,f)
        on=.16+.84*max(1-ss((f-LR[0]+10)/(LR[1]-LR[0])),ss((f-LON)/10))
        for l,e in lts: l.energy=e*on
        sc.view_settings.exposure=.62+.18*ss((f-LR[0])/(LR[1]-LR[0]))
    if A.get('geo')=='enter':
        import json
        for c in('hi','tavan'):
            for o in COL[c].all_objects: o.pass_index=1
        m=bpy.data.materials.new('poz'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; g=N('ShaderNodeNewGeometry'); oi=N('ShaderNodeObjectInfo'); off=N('ShaderNodeVectorMath'); off.operation='SCALE'; v=N('ShaderNodeVectorMath'); v.operation='ADD'; v2=N('ShaderNodeVectorMath'); v2.operation='ADD'; v2.inputs[1].default_value=(3000,3000,3000); e=N('ShaderNodeEmission'); o_=N('ShaderNodeOutputMaterial'); L=nt.links.new
        L(oi.outputs['Object Index'],off.inputs['Scale']); L(g.outputs['Position'],v.inputs[0]); L(off.outputs[0],v.inputs[1]); L(v.outputs[0],v2.inputs[0]); L(v2.outputs[0],e.inputs[0]); L(e.outputs[0],o_.inputs[0])
        bpy.context.view_layer.material_override=m; cy.samples=1; cy.use_adaptive_sampling=False; cy.use_denoising=False; cy.max_bounces=0; cy.transparent_max_bounces=0; cy.pixel_filter_type='BOX'; cy.filter_width=.01; r.film_transparent=True; cy.use_light_tree=False
        r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='32'; r.image_settings.exr_codec='ZIP'
        for l in list(sc.collection.all_objects):
            if l.type=='LIGHT': l.hide_render=True
        C_={}; state(182.0); off.inputs[0].default_value=(0,0,0); fc.shift_x=0; r.resolution_x=1920; r.resolution_y=1080; LAY_=A.get('lay','a')
        import time as _t
        for c in list(sc.collection.children_recursive):
            top=c.name in(COL['hi'].name,COL['tavan'].name)
        hid={o.name for c in('hi','tavan') for o in COL[c].all_objects}
        for o in sc.collection.all_objects:
            if o.type in('MESH','EMPTY') and not o.hide_render: o.hide_render=(o.name in hid)==(LAY_=='a')
        for q in sorted({round(182+k*.4,3) for k in range(431)}|set(range(182,356))):
            v=path(q/FPS) if q<FLY else None; t=(q-LR[0])/(LR[1]-LR[0]); t=max(0,min(1,t)); U=Vector((-75*max(0,(t-.12)/.88)**2.6,14*max(0,(t-.12)/.88)**2.6,5.5*ss(t/.55)))
            aim(v[:3],v[3:6],v[6]); bpy.context.view_layer.update()
            P=fo_.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1920,y=1080)@fo_.matrix_world.inverted(); C_['%.1f'%q]=dict(P=[list(x) for x in P],up=list(U),gone=t>=1)
            if LAY_=='b':
                if t>=1: continue
                fo_.location=fo_.location-U
            fn=os.path.join(FD,LAY_+'_%05.1f'%q); T0=_t.time()
            if not os.path.exists(fn+'.exr'): r.filepath=fn; bpy.ops.render.render(write_still=True); print('G',q,round(_t.time()-T0,2),flush=True)
        json.dump(C_,open(os.path.join(FD,'..','cam_enter.json'),'w')); print('ENTERGEO',flush=True); import sys as _s; _s.exit()
    if 'sub' in A:   # 60 pictures a second while the furniture falls: drop_K is the moment K/60 s (every fifth one is already an ext frame)
        try: import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
        except Exception: pass
        for k in range(int(DROP0/.4)-1,int(DONE/.4)+3):
            if k%5: state(k*.4); shoot('drop_%04d'%k)
        open(os.path.join(OUT,'GOTOVO_60.txt'),'w').write('ok')
    else:
        for f in range(max(0,F0),min(END,F1)+1,STEP): state(f); shoot('ext_%04d'%f)
elif SH in('dolly','pan'):
    apt_mode('dnevna')
    for e in list(VW.objects):
        if e.type=='EMPTY': n_=len(DZ.objects); tr_far(e.location.x,e.location.y,-.3,e.scale.x); o=DZ.objects[-1]; o.visible_shadow=False; bpy.data.objects.remove(e)
    if SH=='dolly':
        D=dict(dnevna=((8.3,9.05,1.42),(4.6,4.7,1.1),(7.9,8.3,1.42),(4.5,5.0,1.1),20,80),
               kujna=((6.3,6.75,1.4),(1.4,8.0,1.05),(5.2,6.75,1.4),(1.0,7.9,1.05),21,66),
               spalna=((9.36,5.75,1.45),(11.2,8.3,.85),(9.5,6.35,1.42),(11.1,8.3,.85),18,66))
        for nm in A['rooms'].split(','):
            p0,q0,p1,q1,ln,N=D[nm]
            for f in range(max(0,F0),min(N-1,F1)+1,STEP):
                u=f/(N-1); u=.5*u+.5*(u*u*(3-2*u)); aim(AW(Vector(p0).lerp(Vector(p1),u)),AW(Vector(q0).lerp(Vector(q1),u)),ln); fc.shift_y=-.0; shoot('%s_%04d'%(nm,f))
    else:
        # one very clean wide picture per room, the pan is cut out of it afterwards
        P_=dict(soba1=((4.95,1.75,1.45),(1.2,1.2)),soba2=((4.25,4.2,1.45),(.9,4.3)),banja1=((6.05,3.85,1.5),(7.0,2.35)),banja2=((9.62,3.72,1.5),(10.9,2.7)),hodnik=((8.3,6.0,1.5),(8.75,2.6)))
        PPD=float(A.get('ppd',20)); LO,LA=66,34; fc.type='PANO'
        tgt=fc if hasattr(fc,'panorama_type') else fc.cycles
        tgt.panorama_type='EQUIRECTANGULAR'; tgt.longitude_min=math.radians(-LO); tgt.longitude_max=math.radians(LO); tgt.latitude_min=math.radians(-LA); tgt.latitude_max=math.radians(LA)
        r.resolution_x=int(2*LO*PPD); r.resolution_y=int(2*LA*PPD)
        for nm in A['rooms'].split(','):
            p,q=P_[nm]; a=AW(p); b=AW((q[0],q[1],p[2])); aim(a,b,20); shoot('pan_'+nm)
print('FILMDONE',flush=True)
