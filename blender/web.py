# renders for the web page: web=ring | aer | clouds | pano | data
import json
exec(compile(open(os.path.join(OUT,'film.py'),encoding='utf-8').read(),'film.py','exec'),globals())
WB=A['web']
if A.get('dev')=='cpu': cy.device='CPU'; cy.denoising_use_gpu=False
SHD=[]
def realize(e):
    col=e.instance_collection; V=[];mats={}; 
    B0=Matrix.Translation(e.location)@e.rotation_euler.to_matrix().to_4x4()@Matrix.Scale(e.scale.x,4)
    for o in col.objects:
        m=o.data; k=m.materials[0].name; v,f=mats.setdefault(k,([],[])); M4=B0@Matrix.Translation(o.location)@o.rotation_euler.to_matrix().to_4x4()@Matrix.Diagonal((*o.scale,1)); n=len(v); v+=[tuple(M4@q.co) for q in m.vertices]; f+=[tuple(i+n for i in p.vertices) for p in m.polygons]
    for k,(v,f) in mats.items():
        me=bpy.data.meshes.new('t'); me.from_pydata(v,[],f); me.materials.append(bpy.data.materials[k]); me.shade_smooth(); ob=bpy.data.objects.new('sampo_senka',me); sc.collection.objects.link(ob); SHD.append(ob)
    bpy.data.objects.remove(e)
def outside():
    apt_mode('doll')
    for c in('hi','tavan'): COL[c].hide_render=False
    COL['Mebel'].hide_render=True; sc.view_settings.exposure=.62
    for i in range(3600):
        a=random.uniform(-1.45,1.45); d=118+430*random.random()**1.35; x,y=d*math.sin(a),d*math.cos(a)
        if y>20 and noise.noise((x*.011,y*.011,3))>-.28: tr_far(x,y,hz(x,y)-.6,random.uniform(.85,1.5)*(1+d/900))
    for e in list(veg.objects):
        if e.type!='EMPTY': continue
        x,y=e.location.x,e.location.y
        if y<-12: realize(e)
        elif 20<y<50 and abs(x)<27: bpy.data.objects.remove(e)
    # parking behind the building, as on the satellite picture
    lay('env'); box('asphalt',-15,15,25.6,43,-.5,-.02,0); box('conc',-15,15,25.3,25.6,-.5,.06,.012)
    for i in range(11): x=-13+i*2.6; quad('paint',(x-.055,37.6,-.014),(x+.055,37.6,-.014),(x+.055,42.6,-.014),(x-.055,42.6,-.014))
    flush(); random.seed(12)
    for i in range(34): put(random.choice(hA),(random.uniform(-15,15),random.uniform(43.6,44.6),random.uniform(.1,.9)),random.uniform(1,1.7),coll=DZ)
    # roof as on the satellite picture: standing seams, skylight, machines
    lay('hi')
    for i in range(45): x=-13.4+i*.609; box('steel' if False else 'roofm',x-.018,x+.018,8.2 if abs(x)<10.7 else 1.9,24.4,13.28,13.335,0)
    box('dframe',-1.7,1.7,9.6,15.2,13.28,13.72,.01)
    for i in range(3):
        for j in range(4): box('dglass',-1.55+i*1.05,-.6+i*1.05,9.75+j*1.35,10.98+j*1.35,13.72,13.75,.004)
    box('panel',-4.6,-2.6,12.6,15.6,13.28,14.6,.01)
    for i in range(4): box('acwhite',4.2+i*1.5,5.2+i*1.5,17.2,17.65,13.36,14.05,.02); lathe_=None
    box('black',4,10,17.0,17.8,13.3,13.36,0)
    flush()
    # the rest of the street and town in front, seen from above and from behind
    box('asphalt',-7,7,-160,-40,-.6,-.135,0); lay('grad'); random.seed(44)
    for x0,x1 in((-160,-7),(7,160)): box('conc',x0,x1,-31.4,-31.1,-.6,.02,.01); box('soil',x0,x1,-40,-31.4,-.6,-.02,0); box('paver',x0,x1,-34.2,-32.6,-.6,.0,0)
    for x in list(range(-150,-9,7))+list(range(12,150,7)): tr_far(x+random.uniform(-1,1),-37+random.uniform(-.8,.8),-.2,random.uniform(.5,.72)); DZ.objects[-1].visible_shadow=False
    box('soil',-160,-7,-160,-40,-.6,-.12,0); box('soil',7,160,-160,-40,-.6,-.12,0); flush()
    for i,(x0,y0,w_,d_,h,m,rf) in enumerate([(-52,-62,16,14,11.8,'cream','tile'),(-30,-64,17,15,14.7,'white','flat'),(12,-64,18,14,11.8,'beige','tile'),(36,-62,16,14,14.7,'salmon','tile'),(58,-66,18,15,11.8,'white','tile'),(-78,-66,18,15,14.7,'beige','flat'),(-48,-92,18,14,14.7,'salmon','tile'),(-26,-94,16,14,11.8,'beige','tile'),(12,-92,16,15,14.7,'white','flat'),(34,-94,18,14,11.8,'cream','tile'),(60,-96,16,14,14.7,'beige','tile'),(-30,-124,18,14,11.8,'white','tile'),(14,-122,18,14,11.8,'salmon','tile'),(-60,-124,18,14,11.8,'cream','tile'),(42,-124,18,14,14.7,'beige','flat')]): house(x0,x0+w_,y0,y0+d_,h,m,rf)
    flush()
    for o in COL['grad'].objects: o.visible_shadow=False
    for i in range(420):
        x=random.uniform(-150,150); y=random.uniform(-158,-42)
        if abs(x)<9 or any(x0-4<x<x0+w_+4 and y0-4<y<y0+d_+4 for x0,y0,w_,d_ in((-52,-62,16,14),(-30,-64,17,15),(12,-64,18,14),(36,-62,16,14),(58,-66,18,15),(-78,-66,18,15),(-48,-92,18,14),(-26,-94,16,14),(12,-92,16,15),(34,-94,18,14),(60,-96,16,14),(-30,-124,18,14),(14,-122,18,14),(-60,-124,18,14),(42,-124,18,14))): continue
        tr_far(x,y,-.3,random.uniform(.6,1.1)); DZ.objects[-1].visible_shadow=False
RK=[(0,(4,-27.6,3.3),(.2,4,6.2)),(35,(19.5,-22.5,7.5),(1.4,6,6)),(65,(30.5,-7,17),(1.8,8.5,5.4)),(90,(34,11,20.5),(1,11.5,5)),(120,(30,32,20),(.5,13,5)),(150,(17,48,16.5),(0,15,5.2)),(180,(0,54,14.5),(0,16,5.4)),(210,(-17,48,16.5),(0,15,5.2)),(240,(-30,32,20),(-.5,13,5)),(270,(-34,11,20.5),(-1,11.5,5)),(300,(-29.5,-9,16),(-1.6,8,5.5)),(330,(-14.5,-25,5.4),(-.4,5.2,6.1)),(360,(4,-27.6,3.3),(.2,4,6.2))]
def ring(a):
    a%=360; n=len(RK)-1; i=next(q for q in range(n) if a<=RK[q+1][0]+1e-9); g=lambda j:Vector((*RK[j%n][1],*RK[j%n][2])) if False else None
    def P(j): v=Vector.Fill(6,0.0); v[:]=(*RK[j%n][1],*RK[j%n][2]); return v
    def T(j): return RK[j%n][0]+360*(j//n)
    h=T(i+1)-T(i); u=(a-T(i))/h; d0=(P(i+1)-P(i-1))/(T(i+1)-T(i-1)); d1=(P(i+2)-P(i))/(T(i+2)-T(i))
    v=P(i)*(2*u**3-3*u*u+1)+d0*(h*(u**3-2*u*u+u))+P(i+1)*(-2*u**3+3*u*u)+d1*(h*(u**3-u*u)); return v[:3],v[3:6]
NR=int(A.get('nr',144))
AK=[(0,(4,-27.6,3.3),(.2,4,6.2),26),(1.1,(3,-38,16),(.2,5,6),26),(2.5,(-3,-58,37),(0,8,4.5),27),(3.0,(-4,-60,39),(0,8.4,4.2),27)]
CK=[(0,(-4,-60,39),(0,8.4,4.2),27),(1.2,(-7,-70,58),(0,11,7),26.4),(2.4,(-12,-88,88),(0,24,16),25),(3.4,(-14,-97,96),(0,33,23),24.5),(3.6,(-14,-97.6,96.5),(0,33.5,23.5),24.5)]
def keyed(K,t):
    n=len(K); D=[]; V=[]
    for k in K: v=Vector.Fill(7,0.0); v[:]=(*k[1],*k[2],k[3]); V.append(v)
    T=[k[0] for k in K]; Z=Vector.Fill(7,0.0); D=[Z]+[(V[i+1]-V[i-1])/(T[i+1]-T[i-1]) for i in range(1,n-1)]+[Z]; t=max(0,min(T[-1],t)); i=next(q for q in range(n-1) if t<=T[q+1]+1e-9); h=T[i+1]-T[i]; u=(t-T[i])/h
    return V[i]*(2*u**3-3*u*u+1)+D[i]*(h*(u**3-2*u*u+u))+V[i+1]*(-2*u**3+3*u*u)+D[i+1]*(h*(u**3-u*u))
def clouds():
    t=NT('oblak'); g=t.n('ShaderNodeNewGeometry'); sp=t.n('ShaderNodeSeparateXYZ'); t.set(sp,0,g.outputs['Position'])
    def dens(off):
        vm=t.n('ShaderNodeVectorMath',{'operation':'ADD'}); t.set(vm,0,g.outputs['Position']); vm.inputs[1].default_value=off
        mp=t.n('ShaderNodeMapping'); t.set(mp,'Vector',vm.outputs[0]); mp.inputs['Scale'].default_value=(.0125,.0125,.026); a=t.noise(1.0,9,mp.outputs[0],.56); return a
    d0=dens((0,0,0)); d1=dens((-5.5,-4.5,3.2)); 
    hgt=t.rng(sp.outputs[2],CZ0,CZ1,0,1); th=t.n('ShaderNodeMapRange'); t.set(th,0,hgt); 
    for i,q in enumerate((0,1,.40,.655)): th.inputs[i+1].default_value=q
    sb=t.n('ShaderNodeMath',{'operation':'SUBTRACT'}); t.set(sb,0,d0); t.set(sb,1,th.outputs[0]); al=t.rng(sb.outputs[0],0,.06,0,.7)
    df=t.n('ShaderNodeMath',{'operation':'SUBTRACT'}); t.set(df,0,d0); t.set(df,1,d1); lit=t.rng(df.outputs[0],-.03,.045,0,1); mh=t.n('ShaderNodeMath',{'operation':'MULTIPLY_ADD'}); t.set(mh,0,lit); mh.inputs[1].default_value=.72; t.set(mh,2,t.rng(hgt,0,1,0,.3))
    c=t.mix(mh.outputs[0],(.30,.27,.40,1),(1.45,.88,.50,1)); cd=t.n('ShaderNodeCameraData'); c=t.mix(t.rng(cd.outputs['View Distance'],150,900,0,.85),c,(1.02,.74,.55,1))
    e=t.n('ShaderNodeEmission'); t.set(e,'Color',c); e.inputs['Strength'].default_value=.62; tr=t.n('ShaderNodeBsdfTransparent'); x=t.n('ShaderNodeMixShader'); t.set(x,0,al); L=t.t.links.new; L(tr.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],t.out.inputs[0]); M['oblak']=t.m
    lay('oblaci'); n=30
    for i in range(n): z=CZ0+(CZ1-CZ0)*i/(n-1); quad('oblak',(-1500,-600,z),(1500,-600,z),(1500,2400,z),(-1500,2400,z))
    flush(); cy.transparent_max_bounces=48
    for o in COL['oblaci'].objects: o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
CZ0,CZ1=50,74
PN=dict(dnevna=(4.75,6.85,1.5),kujna=(1.5,8.3,1.5),spalna=(9.95,5.98,1.5),soba1=(3.1,1.62,1.5),soba2=(2.75,4.2,1.5),banja1=(6.3,3.4,1.5),banja2=(10.15,3.25,1.5),hodnik=(8.35,4.55,1.5))
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view as wv
    c=wv(sc,fo_,Vector(p)); return [round(c.x,5),round(1-c.y,5),round(c.z,3)]
EXT=1.15
def wide(p,q,lens): aim(p,q,lens/EXT); fc.shift_x=(EXT-1)/(2*EXT); r.resolution_x=int(round(H_*16/9*EXT/2)*2); r.resolution_y=H_
if WB in('ring','aer','clouds'): outside()
if WB=='ring':
    fs=[int(q) for q in A['only'].split(',')] if 'only' in A else range(NR)
    for f in fs:
        p,q=ring(360*f/NR); wide(p,q,26); a_=360*f/NR; sc.view_settings.exposure=.62+.62*ss(1-(abs(a_-180)-35)/75)
        for o in SHD: o.visible_camera=not(285<360*f/NR<347)   # the camera flies through these two crowns, they are out of the frame there
        shoot('ring_%03d'%f)
if WB=='geo':
    import json,time as _t
    outside()
    m=bpy.data.materials.new('poz'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=nt.nodes.new('ShaderNodeNewGeometry'); v=nt.nodes.new('ShaderNodeVectorMath'); v.operation='ADD'; v.inputs[1].default_value=(3000,3000,3000); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(g.outputs['Position'],v.inputs[0]); nt.links.new(v.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0])
    try: m.cycles.emission_sampling='NONE'
    except Exception: pass
    bpy.context.view_layer.material_override=m; cy.samples=1; cy.use_adaptive_sampling=False; cy.use_denoising=False; cy.max_bounces=0; cy.transparent_max_bounces=0; cy.pixel_filter_type='BOX'; cy.filter_width=.01; r.film_transparent=True; cy.sample_clamp_direct=0; cy.use_light_tree=False
    sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.view_settings.exposure=0; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='32'; r.image_settings.exr_codec='ZIP'
    for l in list(sc.collection.all_objects):
        if l.type=='LIGHT': l.hide_render=True
    if A.get('geo')=='ring':
        C_={}; e_=lambda u:.5*(u*u*(3-2*u))+.5*(u**3*(u*(6*u-15)+10)); ts=set(k/2 for k in range(288))
        for a0,b0 in((0,20),(144,127),(20,72),(72,127),(164,127),(0,72)):
            N_=int(round((.85+abs(b0-a0)*2.5*.0118)*60)); ts|={round((a0+(b0-a0)*e_(k/(N_-1)))%144,4) for k in range(N_)}
        for q in sorted(ts):
            a_=360*q/144; p,z=ring(a_); wide(p,z,26); r.resolution_x=1840; r.resolution_y=900; bpy.context.view_layer.update()
            for o in SHD: o.visible_camera=not(285<a_<347)
            P=fo_.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1840,y=900)@fo_.matrix_world.inverted(); C_['%.4f'%q]=[list(x) for x in P]
            fn=os.path.join(FD,'r_%08.4f'%q)
            if not os.path.exists(fn+'.exr'): r.filepath=fn; bpy.ops.render.render(write_still=True)
        json.dump(C_,open(os.path.join(FD,'..','cam_ring.json'),'w')); print('RINGGEO',len(ts),flush=True); import sys as _s; _s.exit()
    C_={}; ts=sorted({round(q,3) for q in ([k*.4 for k in range(181)]+list(range(73)))}); P0,P1=int(A.get('p0',0)),int(A.get('p1',999))
    for q in ts[P0:P1]:
        v=keyed(AK,q/24); wide(v[:3],v[3:6],v[6]); r.resolution_x=1840; r.resolution_y=900; bpy.context.view_layer.update()
        P=fo_.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1840,y=900)@fo_.matrix_world.inverted(); C_['%.1f'%q]=[list(x) for x in P]
        fn=os.path.join(FD,'p_%05.1f'%q); t=_t.time()
        if not os.path.exists(fn+'.exr'): r.filepath=fn; bpy.ops.render.render(write_still=True); print('G',q,round(_t.time()-t,1),flush=True)
    json.dump(C_,open(os.path.join(FD,'..','cam_%d.json'%P0),'w'))
if WB=='aer':
    for f in range(0,73,STEP): v=keyed(AK,f/24); wide(v[:3],v[3:6],v[6]); shoot('aer_%03d'%f)
if WB=='clouds':
    clouds()
    for f in (int(q) for q in A['only'].split(',')) if 'only' in A else range(0,87,STEP): v=keyed(CK,f/24); wide(v[:3],v[3:6],v[6]); shoot('clouds_%03d'%f)
    if 'only' not in A:   # pictures half way between the ring frames, for smooth turns; the clouds are hidden again
        COL['oblaci'].hide_render=True; cy.transparent_max_bounces=24
        for f in range(NR):
            a_=360*(f+.5)/NR; p,q=ring(a_); wide(p,q,26); sc.view_settings.exposure=.62+.62*ss(1-(abs(a_-180)-35)/75)
            for o in SHD: o.visible_camera=not(285<a_<347)
            shoot('half_%03d'%f)
if WB=='pano':
    apt_mode('dnevna'); random.seed(3)
    for e in list(VW.objects):
        if e.type=='EMPTY': tr_far(e.location.x,e.location.y,-.3,e.scale.x); DZ.objects[-1].visible_shadow=False; bpy.data.objects.remove(e)
    fc.type='PANO'; tgt=fc if hasattr(fc,'panorama_type') else fc.cycles; tgt.panorama_type='EQUIRECTANGULAR'; tgt.longitude_min=-math.pi; tgt.longitude_max=math.pi; tgt.latitude_min=-math.pi/2; tgt.latitude_max=math.pi/2
    try: cy.denoising_use_gpu=False
    except Exception: pass
    PW=int(A.get('pw',6144)); r.resolution_x=PW; r.resolution_y=PW//2
    for n in (A['rooms'].split(',') if 'rooms' in A else PN): p=PN[n]; a=AW(p); aim(a,a+Vector((0,1,0)),20); shoot('pano_'+n)
if WB=='data':
    r.resolution_x=1920; r.resolution_y=1080; D={'ring':[],'nr':NR}
    FQ=[(4,-.05,2.95),(14.02,-.05,2.95),(14.02,-.05,5.42),(4,-.05,5.42)]; RQ=[(14.05,0,2.95),(14.05,12,2.95),(14.05,12,5.42),(14.05,0,5.42)]
    for f in range(NR): p,q=ring(360*f/NR); aim(p,q,26); bpy.context.view_layer.update(); D['ring'].append({'f':[proj(x)[:2] for x in FQ] if p[1]<-1 else None,'s':[proj(x)[:2] for x in RQ] if p[0]>15 else None})
    aim(Vector((15.4,6,21.35)).lerp(Vector((9.05,6,3.25)),.045)+Vector((0,-.35,0)),(9.05,6,3.25),31.2); bpy.context.view_layer.update()
    CC=dict(dnevna=(5.9,7.3),kujna=(1.6,7.6),spalna=(10.3,7.6),soba1=(3.2,1.5),soba2=(2.6,4.4),banja1=(6.7,3.2),banja2=(10.4,3.1),hodnik=(8.4,4.4)); D['top']={k:proj(AW((*v,.6)))[:2] for k,v in CC.items()}; D['pano']=PN
    json.dump(D,open(os.path.join(OUT,'web_data.json'),'w'))
if WB=='data' and 'noflat' not in A:
    apt_mode('doll'); H_=1080; cy.samples=220; cy.adaptive_threshold=.012; wide(Vector((15.4,6,21.35)).lerp(Vector((9.05,6,3.25)),.045)+Vector((0,-.35,0)),(9.05,6,3.25),31.2); shoot('flat_000')
print('WEBDONE',flush=True)
if WB=='clouds' and 'only' not in A:   # last in the queue, in a process of its own: the falling furniture at 60 pictures a second
    import subprocess
    subprocess.Popen([bpy.app.binary_path,'-b','--factory-startup','-P',os.path.join(OUT,'build.py'),'--','out='+OUT,'light=gold','apt=1','dir=kadri','w=1920','film=ext','sub=1','spp=60','thr=.022'],stdout=open(os.path.join(OUT,'log_drop.txt'),'a'),stderr=subprocess.STDOUT,creationflags=0x08000000 if os.name=='nt' else 0)
