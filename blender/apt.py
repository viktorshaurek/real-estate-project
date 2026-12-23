# ================= Stan, desno, prv kat =================
FL=2.95; X0=4.0; CH=2.5
def AW(p): return Vector((X0+p[1],p[0],FL+p[2]))
def PL(u,v,z=0,rot=0,tx=0,ty=0):
    m=Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Rotation(math.radians(ty),4,'Y')@Matrix.Rotation(math.radians(tx),4,'X')
    return lambda p:AW(m@Vector(p)+Vector((u,v,z)))
I=PL(0,0)
def FU(n): lay('Mebel|'+n)
# ---------- materials
def fabric(name,c1,c2,sc_=260,bs=.5,sheen=.35):
    t=NT(name); n=t.noise(sc_,3); vo=t.n('ShaderNodeTexVoronoi'); t.set(vo,'Vector',t.pos()); vo.inputs['Scale'].default_value=sc_*.7
    c=t.mix(t.rng(n,.35,.65,0,1),c1,c2); big=t.noise(3,4); c=t.mix(t.rng(big,.35,.65,0,.25),c,scale(c1,.82))
    p=t.pr(c,.95,0,t.bump(vo.outputs[0],bs,.004,t.bump(t.noise(14,4),.12,.01))); p.inputs['Sheen Weight'].default_value=sheen; M[name]=t.m
fabric('i_boucle',srgb(222,212,196),srgb(240,233,221),170,.9); fabric('i_linen',srgb(236,232,224),srgb(248,245,240),420,.25,.2); fabric('i_taupe',srgb(150,134,118),srgb(178,162,144),300,.5); fabric('i_terra',srgb(150,88,62),srgb(176,108,78),300,.5); fabric('i_green',srgb(44,86,74),srgb(62,110,94),320,.45); fabric('i_grey',srgb(122,118,114),srgb(150,146,140),300,.5); fabric('i_blue',srgb(62,82,118),srgb(84,106,142),320,.4)
fabric('i_rug',srgb(206,194,174),srgb(232,223,206),90,1.0); fabric('i_plum',srgb(98,82,92),srgb(122,104,114),320,.4)
def woodm(name,c1,c2,c3,ax,rough=.42,gl=1.0):
    t=NT(name); sc3={'x':(1.1,16,16),'y':(16,1.1,16),'z':(16,16,1.1)}[ax]; r=t.n('ShaderNodeNewGeometry').outputs['Random Per Island']
    vm=t.n('ShaderNodeVectorMath',{'operation':'ADD'}); t.set(vm,0,t.pos(sc3)); cb=t.n('ShaderNodeCombineXYZ'); ml=t.n('ShaderNodeMath',{'operation':'MULTIPLY'}); t.set(ml,0,r); ml.inputs[1].default_value=37; 
    for i in range(3): t.set(cb,i,ml.outputs[0])
    t.set(vm,1,cb.outputs[0]); v=vm.outputs[0]; n=t.noise(1.0,7,v,.62); f=t.noise(5,4,v,.6)
    c=t.mix(t.rng(n,.3,.7,0,1),c1,c2); c=t.mix(t.rng(f,.5,.72,0,.5),c,c3); c=t.mix(t.rng(r,0,1,0,.22),c,c3)
    t.pr(c,t.rng(f,.3,.7,rough*.85,rough*1.2),0,t.bump(f,.12,.002)); M[name]=t.m
for a in 'xyz':
    woodm('i_walnut_'+a,srgb(112,76,52),srgb(84,55,37),srgb(58,37,25),a); woodm('i_oak_'+a,srgb(202,172,134),srgb(184,150,110),srgb(150,117,82),a)
# oak plank floor
t=NT('i_floor'); g=t.n('ShaderNodeNewGeometry'); sp=t.n('ShaderNodeSeparateXYZ'); t.set(sp,0,g.outputs['Position']); cb=t.n('ShaderNodeCombineXYZ'); t.set(cb,0,sp.outputs[1]); t.set(cb,1,sp.outputs[0])
br=t.n('ShaderNodeTexBrick',{'offset':.37}); t.set(br,'Vector',cb.outputs[0]); br.inputs['Color1'].default_value=(0,0,0,1); br.inputs['Color2'].default_value=(1,1,1,1); br.inputs['Mortar'].default_value=(.5,.5,.5,1); br.inputs['Scale'].default_value=1; br.inputs['Mortar Size'].default_value=.0016; br.inputs['Mortar Smooth'].default_value=.3; br.inputs['Brick Width'].default_value=1.9; br.inputs['Row Height'].default_value=.19
sx=t.n('ShaderNodeSeparateColor'); t.set(sx,0,br.outputs[0]); rr=sx.outputs[0]; ml=t.n('ShaderNodeMath',{'operation':'MULTIPLY'}); t.set(ml,0,rr); ml.inputs[1].default_value=53
c2=t.n('ShaderNodeCombineXYZ'); t.set(c2,2,ml.outputs[0]); vm=t.n('ShaderNodeVectorMath',{'operation':'ADD'}); t.set(vm,0,t.pos((15,1.0,1))); t.set(vm,1,c2.outputs[0])
n=t.noise(1.0,8,vm.outputs[0],.62); f=t.noise(6,4,vm.outputs[0]); c=t.mix(t.rng(n,.3,.7,0,1),srgb(196,164,126),srgb(170,136,99)); c=t.mix(t.rng(f,.5,.75,0,.45),c,srgb(132,100,70)); c=t.mix(t.rng(rr,0,1,0,.38),c,srgb(150,120,90)); c=t.mix(br.outputs[1],c,srgb(70,50,36))
iv=t.n('ShaderNodeMath',{'operation':'SUBTRACT'}); iv.inputs[0].default_value=1; t.set(iv,1,br.outputs[1]); t.pr(c,t.rng(f,.3,.7,.28,.42),0,t.bump(iv.outputs[0],.5,.002,t.bump(f,.08,.002))); M['i_floor']=t.m
def tilem(name,c1,c2,gr,w,h,rough,wall_=True,vein=.4):
    t=NT(name); g=t.n('ShaderNodeNewGeometry'); sp=t.n('ShaderNodeSeparateXYZ'); t.set(sp,0,g.outputs['Position']); ad=t.n('ShaderNodeMath',{'operation':'ADD'}); t.set(ad,0,sp.outputs[0]); t.set(ad,1,sp.outputs[1]); cb=t.n('ShaderNodeCombineXYZ')
    t.set(cb,0,ad.outputs[0] if wall_ else sp.outputs[0]); t.set(cb,1,sp.outputs[2] if wall_ else sp.outputs[1])
    br=t.n('ShaderNodeTexBrick',{'offset':.0}); t.set(br,'Vector',cb.outputs[0]); br.inputs['Color1'].default_value=c1; br.inputs['Color2'].default_value=c2; br.inputs['Mortar'].default_value=gr; br.inputs['Scale'].default_value=1; br.inputs['Mortar Size'].default_value=.0022; br.inputs['Brick Width'].default_value=w; br.inputs['Row Height'].default_value=h
    n=t.noise(1.6,9,t.pos((1,1,4)),.65); c=t.mix(t.rng(n,.45,.62,0,vein),br.outputs[0],scale(c1,.72)); iv=t.n('ShaderNodeMath',{'operation':'SUBTRACT'}); iv.inputs[0].default_value=1; t.set(iv,1,br.outputs[1]); t.pr(c,rough,0,t.bump(iv.outputs[0],.5,.002)); M[name]=t.m
tilem('i_trav',srgb(214,200,178),srgb(222,209,188),srgb(176,164,146),1.2,.6,.38); tilem('i_slate',srgb(58,56,55),srgb(66,64,62),srgb(36,35,34),.6,.6,.42,False,.5)
def stone(name,base,vein,s_=1.2,rough=.18):
    t=NT(name); w=t.noise(s_,10,rough=.6); vo=t.noise(s_*2.3,8,rough=.7); 
    a=t.n('ShaderNodeMath',{'operation':'ABSOLUTE'}); sb=t.n('ShaderNodeMath',{'operation':'SUBTRACT'}); t.set(sb,0,w); sb.inputs[1].default_value=.5; t.set(a,0,sb.outputs[0]); f=t.rng(a.outputs[0],0,.018,.85,0); c=t.mix(t.rng(vo,.3,.7,0,.6),base,scale(base,1.35)); t.pr(t.mix(f,c,vein),rough); M[name]=t.m
stone('i_black',srgb(30,29,29),srgb(150,140,126)); stone('i_marble',srgb(226,221,213),srgb(150,134,112),1.0,.16); stone('i_travs',srgb(196,178,150),srgb(150,128,98),1.5,.4)
plaster('i_white',srgb(238,234,227),.015,.02,60); plaster('i_warm',srgb(206,192,172),.04,.05,40)
simple('i_ceil',srgb(243,240,235),.9); simple('i_trim',srgb(240,238,233),.45); simple('i_cash',srgb(190,178,160),.38); simple('i_bmetal',srgb(24,24,25),.35,.6); simple('i_gold',srgb(190,150,96),.25,1); simple('i_chrome',srgb(200,200,200),.12,1); simple('i_ceram',srgb(243,242,239),.1); simple('i_vase',srgb(176,150,124),.6); simple('i_vase2',srgb(70,62,56),.55); simple('i_screen',srgb(12,13,15),.12); simple('i_alu',srgb(168,170,172),.35,.9); simple('i_bblk',srgb(26,26,27),.5); simple('i_paper',srgb(235,228,214),.8); simple('i_wash',srgb(238,238,236),.25)
t=NT('i_mirror'); t.pr((.9,.9,.9,1),.015,1); M['i_mirror']=t.m
def emi(name,col,st):
    t=NT(name); e=t.n('ShaderNodeEmission',Color=col,Strength=st); t.t.links.new(e.outputs[0],t.out.inputs[0]); M[name]=t.m
emi('i_led',(1,.83,.63,1),13); emi('i_bulb',(1,.80,.58,1),16); emi('i_down',(1,.87,.72,1),40); emi('i_lap',(.55,.7,1,1),1.6)
t=NT('i_shade'); a=t.n('ShaderNodeBsdfTranslucent',Color=srgb(246,232,208)); b=t.n('ShaderNodeBsdfDiffuse',Color=srgb(238,228,210)); x=t.n('ShaderNodeMixShader'); x.inputs[0].default_value=.4; t.t.links.new(a.outputs[0],x.inputs[1]); t.t.links.new(b.outputs[0],x.inputs[2]); t.t.links.new(x.outputs[0],t.out.inputs[0]); M['i_shade']=t.m
glass('i_glass',(.93,.96,.95,1),1.5,.03,.0002)
def art(name,cs,s_):
    t=NT(name); n=t.noise(s_,2,rough=.4); r=t.n('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; t.set(r,0,n); e=r.color_ramp.elements; e[0].position=0; e[0].color=cs[0]; e[1].position=.44; e[1].color=cs[1]
    for p_,c in zip((.52,.6),cs[2:]): q=e.new(p_); q.color=c
    t.pr(r.outputs[0],.8,0,t.bump(t.noise(120,2),.2,.002)); M[name]=t.m
art('i_art1',[srgb(228,216,196),srgb(196,146,108),srgb(110,72,54),srgb(236,228,214)],1.3); art('i_art2',[srgb(232,224,210),srgb(120,128,112),srgb(62,72,66),srgb(206,180,142)],1.1)
# ---------- shapes
def rb(mat,x0,x1,y0,y1,z0,z1,r=.03,T=I,bul=0,n=3,sub=1,nz=0,nf=5):
    dim=((x0,x1),(y0,y1),(z0,z1)); r=min(r,*[(b-a)/2.001 for a,b in dim]); ax=[]
    for a,b in dim: s_=[a+r*i/n for i in range(n)]+[a+r+(b-a-2*r)*i/sub for i in range(sub+1)]+[b-r+r*i/n for i in range(1,n+1)]; ax.append(s_)
    N=[len(a)-1 for a in ax]; idx={};V=[];F_=[]; cx,cy=(x0+x1)/2,(y0+y1)/2; sd=random.random()*50
    def vt(i,j,k):
        if (i,j,k) in idx: return idx[i,j,k]
        P=Vector((ax[0][i],ax[1][j],ax[2][k])); c=Vector([min(max(P[a],dim[a][0]+r),dim[a][1]-r) for a in range(3)]); d=P-c; q=c+d.normalized()*r if d.length>1e-9 else P
        if bul and q.z>(z0+z1)/2: q.z+=bul*(1-((q.x-cx)/((x1-x0)/2))**2)*(1-((q.y-cy)/((y1-y0)/2))**2)
        if nz: w=noise.noise_vector(q*nf+Vector((sd,0,0))); q=q+w*nz
        idx[i,j,k]=len(V); V.append(T(q)); return idx[i,j,k]
    for a,b,c in((0,1,2),(1,2,0),(2,0,1)):
        for e in(0,N[c]):
            for i in range(N[a]):
                for j in range(N[b]):
                    def K_(p,q): l=[0,0,0]; l[a]=p;l[b]=q;l[c]=e; return vt(*l)
                    f=(K_(i,j),K_(i+1,j),K_(i+1,j+1),K_(i,j+1)); F_.append(f if e==0 else f[::-1])
    raw(mat,V,F_,-1)
def shell(mat,f,ns,nt_,th,T=I):
    P=[[Vector(f(i/ns,j/nt_)) for j in range(nt_+1)] for i in range(ns+1)]; V=[];F_=[]; w=nt_+1
    NN=[]
    for i in range(ns+1):
        for j in range(w):
            a=P[min(i+1,ns)][j]-P[max(i-1,0)][j]; b=P[i][min(j+1,nt_)]-P[i][max(j-1,0)]; NN.append(a.cross(b).normalized())
    for sg in(0,1):
        for i in range(ns+1):
            for j in range(w): V.append(T(P[i][j]+NN[i*w+j]*th*sg))
    o=(ns+1)*w
    for i in range(ns):
        for j in range(nt_): a=i*w+j; F_.append((a,a+1,a+w+1,a+w)); F_.append((o+a,o+a+w,o+a+w+1,o+a+1))
    for i in range(ns):
        for j in(0,nt_): a=i*w+j; F_.append((a,a+w,o+a+w,o+a))
    for j in range(nt_):
        for i in(0,ns): a=i*w+j; F_.append((a,a+1,o+a+1,o+a))
    raw(mat,V,F_,-1)
def lathe(mat,prof,T,n=48,bev=-1):
    V=[];F_=[]
    for r,z in prof: V+=[T((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)) for i in range(n)]
    for k in range(len(prof)-1):
        for i in range(n): j=(i+1)%n; F_.append((k*n+i,k*n+j,k*n+n+j,k*n+n+i))
    raw(mat,V,F_,bev)
def disc(mat,r,z0,z1,T,e=.006,n=56): lathe(mat,[(0.0001,z0),(r-e,z0),(r-e*.3,z0+e*.3),(r,z0+e),(r,z1-e),(r-e*.3,z1-e*.3),(r-e,z1),(.0001,z1)],T,n)
def tb(mat,pts,r,T=I,n=8): tube(mat,[T(Vector(p)) for p in pts],r,n)
def cushion(mat,w,h,th,T,n=16):
    V=[];F_=[]; sd=random.random()*40
    for sg in(1,-1):
        for i in range(n+1):
            for j in range(n+1):
                x=2*i/n-1;y=2*j/n-1; k=((1-abs(x)**2.6)*(1-abs(y)**2.6))**.5; X=w/2*x*(1-.05*math.cos(math.pi*y/2)); Y=h/2*y*(1-.05*math.cos(math.pi*x/2)); q=noise.noise((X*7+sd,Y*7,sg)); V.append(T((X,Y,sg*(th/2*k*(1+.12*q)+.004))))
    m=n+1;o=m*m
    for i in range(n):
        for j in range(n): a=i*m+j; F_.append((a,a+m,a+m+1,a+1)); F_.append((o+a,o+a+1,o+a+m+1,o+a+m))
    for i in range(n):
        for a,b in((i*m,(i+1)*m),(i*m+n,(i+1)*m+n),(i,i+1),(n*m+i,n*m+i+1)): F_.append((a,b,o+b,o+a))
    raw(mat,V,F_,-1)
B_=lambda m,x0,x1,y0,y1,z0,z1,b=.003,T=I: box(m,x0,x1,y0,y1,z0,z1,b,T)
# ---------- shell of the flat
lay('apt'); U1,V1=12.0,10.0
B_('i_floor',.3,U1-.2,.2,V1-.3,-.03,0,0)
def pw(u0,u1,v0,v1,doors=(),mat='i_white',base=True):
    H=2.5; al=(u1-u0)>(v1-v0); a0,a1=(u0,u1) if al else (v0,v1); cur=a0
    def seg_(a,b,z0,z1):
        if b-a<1e-4: return
        (B_(mat,a,b,v0,v1,z0,z1,0) if al else B_(mat,u0,u1,a,b,z0,z1,0))
        if base and z0==0:
            for w0,w1 in(((v0-.012,v0),(v1,v1+.012)) if al else ((u0-.012,u0),(u1,u1+.012))): (B_('i_trim',a,b,w0,w1,0,.075,.002) if al else B_('i_trim',w0,w1,a,b,0,.075,.002))
    for d0,d1 in doors: seg_(cur,d0,0,H); seg_(d0,d1,2.1,H); cur=d1
    seg_(cur,a1,0,H)
def dleaf(u,v,al,w,mat='i_trim',dark=False,side=1):
    # door in wall centred (u,v), al: wall runs along u
    T=PL(u,v,0,0 if al else 90); fr='i_bblk' if dark else 'i_trim'
    for s_ in(-1,1): B_(fr,s_*(w/2-.03),s_*(w/2+.045),-.066,.066,0,2.069,.003,T)
    B_(fr,-w/2-.045,w/2+.045,-.066,.066,2.07,2.145,.003,T); B_(mat,-w/2+.034,w/2-.034,-.02,.022,.006,2.066,.002,T)
    for s_ in(-1,1):
        tb('i_bmetal',[(side*(w/2-.1),s_*.022,1.03),(side*(w/2-.1),s_*.065,1.03),(side*(w/2-.22),s_*.065,1.03)],.009,T); disc('i_bmetal',.026,0,.008,PL(u+(side*(w/2-.1) if al else -s_*.022),v+(s_*.022 if al else side*(w/2-.1)),1.03,0 if al else 90,-90*s_ if True else 0),.002,20)
# party walls
pw(.3,5.85,0,.2); pw(5.65,5.85,.2,2.16); pw(5.85,12,1.96,2.16,[(7.86,8.78)]); pw(11.8,12,2.16,9.7)
dleaf(8.32,2.06,True,.92,'i_walnut_z',True)
pw(.3,5.65,2.75,2.85,[(4.76,5.58)]); dleaf(5.17,2.8,True,.82)
pw(4.6,4.7,2.85,4.86,[(3.8,4.62)]); dleaf(4.65,4.21,False,.82)
pw(.3,3.75,5.75,5.85)
def diag(p,q,th):
    d=Vector((q[0]-p[0],q[1]-p[1])); L_=d.length; T=PL(p[0],p[1],0,math.degrees(math.atan2(d.y,d.x))); B_('i_white',-.02,L_+.02,-th/2,th/2,0,2.5,0,T)
    for s_ in(-1,1): B_('i_trim',0,L_,s_*th/2,s_*(th/2+.012),0,.075,.002,T)
    return T,L_
diag((4.65,4.84),(3.72,5.8),.1); diag((9.2,5.35),(8.6,6.1),.1)
pw(5.65,5.75,2.16,4.25,[(3.3,4.06)]); dleaf(5.7,3.68,False,.76); pw(5.75,7.75,4.15,4.25); pw(7.65,7.75,2.16,4.15)
pw(9.25,9.35,2.16,4.1); pw(9.35,10.75,4.0,4.1,[(9.5,10.26)]); dleaf(9.88,4.05,True,.76); pw(10.65,10.75,4.1,5.4); pw(10.75,11.8,4.85,4.95)
pw(9.2,10.65,5.3,5.4,[(9.34,10.12)]); dleaf(9.73,5.35,True,.78); pw(8.55,8.65,6.08,9.7)
pw(5.6,6.0,8.95,9.7); pw(2.9,3.0,8.95,9.7); pw(8.65,9.02,9.0,9.7)
# inner lining of the outside walls + window boards
fo=[(o[0]-X0,o[1]-X0,o[2]-FL,o[3]-FL) for o in opsF1 if o[0]>4]
wall('i_white',lambda p:AW((p.y,p.x,p.z)),.2,9.7,0,2.5,fo,.015,.3)
so_=[(4.35,1.8),(7.37,1.35),(10.08,1.8)]; so2=[(y-w/2,y+w/2,3.7-FL,5.15-FL) for y,w in so_]
wall('i_white',lambda p:AW((p.x,V1-p.y,p.z)),.3,11.8,0,2.5,so2,.015,.3)
for a,b,c,d in fo: B_('i_trim',.24,.36,a-.04,b+.04,c-.025,c,.004)
for a,b,c,d in so2: B_('i_trim',a-.04,b+.04,9.655,9.76,c-.025,c,.004)
B_('i_trim',.315,.327,.2,5.75,0,.075,.002); B_('i_trim',3.0,8.55,9.673,9.685,0,.075,.002)
# bathroom finishes
def liner(u0,u1,v0,v1,skip):
    e=.009; h=2.5
    for nm,(a,b,c,d) in dict(t=(u0,u1,v0,v0+e),b=(u0,u1,v1-e,v1),l=(u0,u0+e,v0,v1),r=(u1-e,u1,v0,v1)).items():
        if nm in skip:
            d0,d1=skip[nm]
            if nm in 'tb': B_('i_trav',a,d0,c,d,0,h,0);B_('i_trav',d1,b,c,d,0,h,0);B_('i_trav',d0,d1,c,d,2.14,h,0)
            else: B_('i_trav',a,b,c,d0,0,h,0);B_('i_trav',a,b,d1,d,0,h,0);B_('i_trav',a,b,d0,d1,2.14,h,0)
        else: B_('i_trav',a,b,c,d,0,h,0)
liner(5.75,7.65,2.16,4.15,{'l':(3.255,4.105)}); B_('i_slate',5.75,7.65,2.16,4.15,0,.005,0)
B_('i_slate',9.35,11.8,2.16,4.0,0,.005,0); B_('i_slate',10.75,11.8,4.0,4.85,0,.005,0)
e=.009; B_('i_trav',9.35,11.8,2.16,2.16+e,0,2.5,0);B_('i_trav',9.35,9.35+e,2.16,4.0,0,2.5,0);B_('i_trav',11.8-e,11.8,2.16,4.85,0,2.5,0);B_('i_trav',10.75,11.8,4.85-e,4.85,0,2.5,0);B_('i_trav',10.75,10.75+e,4.0,4.85,0,2.5,0);B_('i_trav',9.35,9.455,4.0-e,4.0,0,2.5,0);B_('i_trav',10.305,10.75,4.0-e,4.0,0,2.5,0);B_('i_trav',9.455,10.305,4.0-e,4.0,2.14,2.5,0)
# ceiling + downlights (hidden in the view from above)
lay('tavan'); B_('i_ceil',.3,11.8,.2,9.7,2.5,2.56,0)
DL=[(1.2,1.45),(2.9,1.45),(4.6,1.45),(1.2,4.3),(2.6,4.3),(3.8,4.0),(5.2,3.5),(5.2,4.8),(6.6,5.0),(8.4,2.9),(8.4,4.2),(8.1,5.6),(1.3,6.6),(1.3,8.4),(1.9,8.9),(4.2,6.6),(4.3,8.6),(6.9,6.0),(6.2,8.2),(8.0,8.6),(9.8,4.7),(10.0,6.0),(9.6,8.9),(11.2,9.2),(6.3,3.6),(7.2,2.8),(9.9,3.1),(11.2,4.3),(11.1,2.9)]
for a,b in DL: T=PL(a,b,2.5,0,180); lathe('i_trim',[(.034,-.002),(.045,.004),(.05,.0)],T,24); lathe('i_down',[(.0001,.0),(.034,.0)],T,24)
lay('cap'); 
for a in((-13.7,X0,.3,DEP-.3),(X0,13.7,U1,DEP-.3),(X0,X0+1.96,5.85,U1)): box('wall',a[0],a[1],a[2],a[3],5.28,5.4,0)
# ---------- curtains
def curt(T,a,b,z0,z1,mat='curtain'):
    n=int((b-a)/.02); V=[];ph=random.random()*9
    for i in range(n+1):
        x=a+(b-a)*i/n
        for z,k in((z0,1.25),((z0+z1)/2,1.0),(z1,.7)): V.append(T((x,(.032*math.sin(i*.62+ph)+.012*math.sin(i*1.37+ph*2))*k,z)))
    raw(mat,V,[(3*i+k,3*i+3+k,3*i+4+k,3*i+1+k) for i in range(n) for k in(0,1)],-1)
fabric('i_drape',srgb(196,182,160),srgb(210,197,176),420,.25,.2)
FU('zavesi_dnevna')
Tb=PL(0,9.54)
for a,b in((3.05,3.5),(5.2,5.58),(6.05,6.6),(8.15,8.52)): curt(Tb,a,b,.02,2.47,'i_drape')
for a,b in((3.4,3.72),(4.98,5.3),(6.5,6.78),(7.95,8.25)): curt(PL(0,9.6),a,b,.02,2.47)
B_('i_trim',3.02,5.58,9.52,9.67,2.46,2.499,.002); B_('i_trim',6.02,8.54,9.52,9.67,2.46,2.499,.002)
FU('zavesi_spalna')
for a,b in((9.06,9.32),(10.95,11.4)): curt(Tb,a,b,.02,2.47,'i_drape')
curt(PL(0,9.6),9.25,9.5,.02,2.47); curt(PL(0,9.6),10.7,11.05,.02,2.47); B_('i_trim',9.03,11.79,9.52,9.67,2.46,2.499,.002)
FU('zavesi_detski')
Tl=PL(.42,0,0,90)
for a,b in((.24,.5),(1.35,1.62)): curt(Tl,a,b,.95,2.47,'i_drape')
for a,b in((2.9,3.12),(5.3,5.72)): curt(Tl,a,b,.95,2.47,'i_drape')
# ---------- furniture pieces
def legs(mat,pts,h,r,T,z0=0,sp=0):
    for x,y in pts: tb(mat,[(x*(1+sp),y*(1+sp),z0),(x,y,h)],r,T)
def desk(name,u,v,w,rot=0,d=.62):
    FU(name); T=PL(u,v,0,rot); rb('i_oak_y',-w/2,w/2,-d/2,d/2,.72,.75,.006,T,n=2)
    for s_ in(-1,1):
        for y in(-d/2+.05,d/2-.05): tb('i_bmetal',[(s_*(w/2-.06),y,0),(s_*(w/2-.06),y,.72)],.014,T)
        tb('i_bmetal',[(s_*(w/2-.06),-d/2+.05,.7),(s_*(w/2-.06),d/2-.05,.7)],.012,T)
    L=PL(u,v,.75,rot); rb('i_alu',-.17,.17,-.02,.21,0,.014,.005,L,n=2); B_('i_bblk',-.145,.145,.0,.115,.014,.0155,0,L)
    a=math.radians(rot); q=lambda p:L((p[0],-.03-math.sin(.3)*p[2],.014+math.cos(.3)*p[2])); B_('i_alu',-.17,.17,-.004,.004,0,.225,0,lambda p:q(p)-Vector((0,0,0))); raw('i_lap',[L((x,-.022-math.sin(.3)*z,.016+math.cos(.3)*z)) for x,z in((-.16,.01),(.16,.01),(.16,.215),(-.16,.215))],[(0,1,2,3)])
    X=w/2-.2; disc('i_bmetal',.075,0,.015,PL(*(Vector((X,-.12,0)).to_2d()@Matrix.Rotation(-a,2)+Vector((u,v))),.75),.003); tb('i_bmetal',[(X,-.12,.01),(X,-.12,.36),(X-.16,-.04,.42)],.007,L); lathe('i_bmetal',[(.02,.42),(.055,.36),(.052,.36),(.018,.415)],lambda p:L((p[0]+X-.17,p[1]-.035,p[2]-.0)),24); lathe('i_bulb',[(.0001,.372),(.03,.372)],lambda p:L((p[0]+X-.17,p[1]-.035,p[2])),16)
    for k in range(4): B_(['i_terra','i_paper','i_green','i_plum'][k],-X-.02+k*.032,-X+.008+k*.032,-.22,-.06,0,.2+.02*(k%2),.002,L)
def ochair(name,u,v,rot):
    FU(name); T=PL(u,v,0,rot)
    for k in range(5): a=2*math.pi*k/5; tb('i_bmetal',[(0,0,.1),(.29*math.cos(a),.29*math.sin(a),.06)],.014,T); rb('i_bblk',.27*math.cos(a)-.025,.27*math.cos(a)+.025,.27*math.sin(a)-.025,.27*math.sin(a)+.025,0,.055,.024,T)
    tb('i_bmetal',[(0,0,.08),(0,0,.42)],.022,T); rb('i_green',-.24,.24,-.23,.24,.42,.51,.045,T,.012,sub=5)
    shell('i_green',lambda s_,t_:(.24*math.sin((s_-.5)*2.0)*1.05,-.21-.05*math.cos((s_-.5)*2.4)-.06*t_,.58+.42*t_-.03*(2*s_-1)**4),16,8,.035,T); tb('i_bmetal',[(0,-.05,.43),(0,-.27,.45),(0,-.29,.7)],.012,T)
def bedset(T,w,l,name,two=True,throw='i_terra',head='i_taupe',hh=1.05):
    # head at +x end, length along x [0,l], width along y
    FU(name); rb(head,0.02,l,-w/2-.03,w/2+.03,.1,.32,.03,T,sub=2)
    for x in(.15,l-.15):
        for y in(-w/2+.12,w/2-.12): tb('i_bmetal',[(x,y,0),(x,y,.12)],.02,T)
    rb('i_linen',.04,l-.05,-w/2,w/2,.3,.53,.05,T,.01,sub=6)
    nseg=max(4,round(w/.17))
    for i in range(nseg): a=-w/2-.05+(w+.1)*i/nseg; rb(head,l-.02,l+.075,a+.002,a+(w+.1)/nseg-.002,.1,hh,.035,T,n=3)
    top=.56; L2=l*.70; hang=.24; sd=random.random()*30
    def f(s_,t_):
        a=(2*s_-1)*(w/2+hang); b=-hang+(L2+hang)*t_; hx=max(0,-b); hy=max(0,abs(a)-w/2); sg=1 if a>0 else -1
        y=sg*min(abs(a),w/2+.02); x=max(b,-.015); z=top-hx-hy
        if hx>0 and hy>0: z=top-max(hx,hy)-.02
        k=noise.noise((x*2.3+sd,y*2.3,0)); k2=noise.noise((x*6+sd,y*5,3))
        z+=(.028*k+.012*k2) if hx+hy==0 else 0
        if hy>0: y+=sg*(.022*math.sin(b*17+sd)*min(1,hy*6))
        if hx>0: x-=.022+.022*math.sin(a*15+sd)*min(1,hx*6)
        r=.05
        if hx+hy==0:
            ed=min(w/2-abs(a),b)
            if ed<r: z-=r-math.sqrt(max(0,r*r-(r-ed)**2))
        elif hx+hy<.05: z-=.03
        return (x,y,z)
    shell('i_linen',f,46,46,.022,T)
    rb('i_linen',L2-.34,L2+.02,-w/2-.03,w/2+.03,top+.004,top+.052,.024,T,.0,sub=14,nz=.012,nf=4)
    def g(s_,t_):
        p=f(s_*.94+.03,.12+t_*.30); return (p[0],p[1]*1.012+(0),p[2]+.024+.006*noise.noise((p[0]*9,p[1]*9,7)))
    shell(throw,g,40,14,.012,T)
    ys=(-w/4,w/4) if two else (0,)
    for y in ys:
        def P(dx,z,tilt,ww,hh_,th,m,y=y): 
            mm=Matrix.Rotation(math.radians(-tilt),4,'Y'); cushion(m,hh_,ww,th,lambda p:T(mm@Vector(p)+Vector((dx,y,z))))
        P(l-.16,.78,62,min(.68,w/len(ys)-.06),.46,.17,'i_linen'); P(l-.33,.74,55,min(.62,w/len(ys)-.1),.42,.16,head if two else 'i_linen')
    if two: mm=Matrix.Rotation(math.radians(-50),4,'Y'); cushion(throw,.34,.5,.13,lambda p:T(mm@Vector(p)+Vector((l-.5,0,.72))))
def night(name,u,v,rot=0,lamp=True,w=.45):
    FU(name); T=PL(u,v,0,rot); rb('i_walnut_y',-w/2,w/2,-.2,.2,.16,.5,.012,T,n=2); B_('i_bblk',-w/2+.01,w/2-.01,.198,.2015,.325,.33,0,T); legs('i_bmetal',[(-w/2+.05,-.15),(w/2-.05,-.15),(-w/2+.05,.15),(w/2-.05,.15)],.17,.01,T)
    if lamp:
        disc('i_travs',.065,.5,.53,T); tb('i_gold',[(0,0,.52),(0,0,.66)],.008,T); lathe('i_bulb',[(.0001,.655)]+[(.075*math.sin(a),.73-.075*math.cos(a)) for a in(math.pi*i/14 for i in range(1,14))]+[(.0001,.805)],T,28)
        rb('i_paper',-.19,-.07,-.05,.11,.5,.522,.003,T,n=1); rb('i_terra',-.18,-.075,-.04,.1,.522,.54,.003,T,n=1)
def vase(name,u,v,z,h,r,mat,stems=0):
    T=PL(u,v,z); lathe(mat,[(.0001,0),(r*.6,0),(r*.95,h*.25),(r,h*.45),(r*.7,h*.75),(r*.38,h*.9),(r*.45,h),(r*.36,h),(r*.3,h*.88),(.0001,h*.86)],T,32)
    for i in range(stems):
        a=random.uniform(0,6.3); l_=random.uniform(.3,.55); p=[(0,0,h*.85)]+[(math.cos(a)*l_*.35*q*q,math.sin(a)*l_*.35*q*q,h*.9+l_*q) for q in(.4,.7,1)]; tb('i_oak_z',p,.0022,T,5); lathe('i_paper',[(.0001,-.07),(.014,-.03),(.018,.02),(.0001,.08)],lambda q,p=p:T(Vector(q)+Vector(p[-1])),8)
def picture(name,u,v,z,w,h,rot,mat):
    FU(name); T=PL(u,v,z,rot); 
    for a in((-w/2-.012,-w/2+.012,-h/2,h/2),(w/2-.012,w/2+.012,-h/2,h/2),(-w/2-.012,w/2+.012,-h/2-.012,-h/2+.012),(-w/2-.012,w/2+.012,h/2-.012,h/2+.012)): B_('i_walnut_z',a[0],a[1],0,.03,a[2],a[3],.002,T)
    B_('i_paper',-w/2,w/2,.002,.012,-h/2,h/2,0,T); m=.07; B_(mat,-w/2+m,w/2-m,.0125,.0135,-h/2+m,h/2-m,0,T)
def wardrobe(name,u,v,w,rot,mat='i_walnut_z',d=.58,h=2.36,n=None):
    FU(name); T=PL(u,v,0,rot); B_('i_bblk',-w/2,w/2,-d/2,d/2-.022,0,h,0,T); n=n or round(w/.5); s_=w/n
    for i in range(n): a=-w/2+i*s_; B_(mat,a+.002,a+s_-.002,d/2-.02,d/2,.06,h,.0015,T); q=a+(s_-.035 if i%2==0 else .035); tb('i_bmetal',[(q,d/2,.95),(q,d/2+.025,.95),(q,d/2+.025,1.35),(q,d/2,1.35)],.006,T)
    B_(mat,-w/2-.012,-w/2,-d/2,d/2,0,h,.001,T);B_(mat,w/2,w/2+.012,-d/2,d/2,0,h,.001,T);B_(mat,-w/2-.012,w/2+.012,-d/2,d/2,h,h+.014,.001,T)
def plant(name,u,v,h,pot=.2,z=0,n=34,m='leafA',spread=.42):
    FU(name); T=PL(u,v,z); lathe('i_travs',[(.0001,0),(pot*.72,0),(pot*.78,.01),(pot,pot*1.75),(pot*.93,pot*1.75),(pot*.88,pot*1.55),(.0001,pot*1.55)],T,40)
    st=[]
    for k in range(4 if h>1 else 3):
        a=random.uniform(0,6.3); p=[Vector((0,0,pot*1.5))]; d=Vector((math.cos(a)*.25,math.sin(a)*.25,1)).normalized()
        for i in range(7): d=(d+rv()*.16+Vector((0,0,.05))).normalized(); p.append(p[-1]+d*(h-pot*1.5)/7)
        tb('bark',[tuple(q) for q in p],[.014*(1-.1*i)*(h/1.6) for i in range(8)],T,6); st+=p[3:]
    V=[];F_=[]
    for i in range(n*8):
        q=random.choice(st)+rv()*spread*.35; d=(rv()+Vector((0,0,.15))).normalized(); s_=d.cross(rv()).normalized(); up=s_.cross(d); l_=random.uniform(.1,.17)*(1 if h>1 else .7); w_=l_*.36; b=len(V)
        for a_,b_,c_ in((0,0,0),(.25,.8,.03),(.25,-.8,.03),(.6,1,.02),(.6,-1,.02),(1,0,-.12),(.25,0,-.01),(.6,0,-.02)): V.append(T(q+d*l_*a_+s_*w_*.5*b_+up*l_*c_))
        F_+=[(b,b+1,b+6),(b,b+6,b+2),(b+1,b+3,b+7,b+6),(b+6,b+7,b+4,b+2),(b+3,b+5,b+7),(b+7,b+5,b+4)]
    raw(m,V,F_,-1)
def ring(name,u,v,z,R_,hang=True):
    FU(name); T=PL(u,v,z); pts=[(R_*math.cos(a),R_*math.sin(a),0) for a in(2*math.pi*i/64 for i in range(65))]; tb('i_gold',[(x*1.0,y*1.0,.016) for x,y,_ in pts],.014,T,8); tb('i_led',pts,.011,T,8)
    for k in range(3): a=2*math.pi*k/3; tb('i_bmetal',[(R_*math.cos(a),R_*math.sin(a),.02),(0,0,CH-z-.03)],.0016,T,5)
    disc('i_gold',.06,CH-z-.03,CH-z-.002,T,.004,28)
# --- living room
FU('kilim'); rb('i_rug',4.35,7.75,6.0,8.75,0,.022,.01,I,n=2,sub=2)
FU('kauc')
for a in((7.55,8.5,6.3,9.45),(6.1,7.6,8.55,9.45)): rb('i_boucle',a[0],a[1],a[2],a[3],.09,.3,.05,I,sub=3)
for i in range(3): v=6.3+i*.755; rb('i_boucle',7.5,8.26,v+.004,v+.751,.285,.47,.06,I,.022,n=4,sub=7,nz=.004)
for u0,u1 in((6.1,6.98),(6.985,7.86)): rb('i_boucle',u0+.003,u1-.003,8.55-.02,9.2,.285,.47,.06,I,.022,n=4,sub=7,nz=.004)
rb('i_boucle',7.865,8.26,8.57,9.2,.285,.47,.06,I,.02,n=4,sub=6,nz=.004)
rb('i_boucle',8.24,8.52,6.3,9.45,.1,.66,.09,I,n=4,sub=6,nz=.004); rb('i_boucle',6.1,8.4,9.18,9.46,.1,.66,.09,I,n=4,sub=6,nz=.004); rb('i_boucle',5.98,6.2,8.55,9.46,.1,.56,.08,I,n=4,sub=4,nz=.004); rb('i_boucle',7.52,8.5,6.12,6.34,.1,.56,.08,I,n=4,sub=4,nz=.004)
def pil(u,v,z,rot,tilt,w,m):
    mm=Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Rotation(math.radians(tilt),4,'X'); cushion(m,w,w*.8,.16,lambda p:AW(mm@Vector(p)+Vector((u,v,z))))
pil(8.1,6.62,.68,90,72,.54,'i_terra'); pil(8.02,7.05,.66,98,66,.48,'i_taupe'); pil(8.0,8.98,.67,45,68,.54,'i_taupe'); pil(6.42,9.02,.66,-10,-68,.5,'i_terra'); pil(6.8,9.04,.65,6,-66,.44,'i_linen')
FU('masicka_golema'); T=PL(6.1,7.35); disc('i_walnut_y',.5,.3,.335,T,.01); lathe('i_walnut_z',[(.2,.0),(.21,.0),(.17,.15),(.21,.3),(.0001,.3)],T,40)
T2_=PL(6.0,7.3,.335); lathe('i_vase',[(.0001,0),(.05,0),(.13,.045),(.15,.07),(.145,.07),(.12,.05),(.0001,.02)],T2_,32); rb('i_paper',.14,.38,-.02,.15,0,.025,.003,T2_,n=1); rb('i_taupe',.16,.36,0,.14,.025,.045,.003,T2_,n=1)
FU('masicka_mala'); T=PL(6.55,6.62); disc('i_travs',.34,.4,.44,T,.012); lathe('i_travs',[(.13,0),(.13,.4)],T,36); vase('v',6.55,6.62,.44,.24,.07,'i_vase2',7)
FU('fotelja'); T=PL(5.0,8.25,0,-45)   # opens towards tables
rb('i_taupe',-.4,.4,-.4,.4,.2,.44,.08,T,.02,n=4,sub=6,nz=.003)
shell('i_taupe',lambda s_,t_:((.42+.05*t_)*math.cos(math.radians(-10-160*s_)),(.40+.06*t_)*math.sin(math.radians(-10-160*s_))-.02,.18+(.56-.14*abs(2*s_-1)**3)*t_),36,10,.09,T); legs('i_walnut_z',[(-.27,-.27),(.27,-.27),(-.27,.27),(.27,.27)],.22,.016,T,0,.12)
cushion('i_linen',.42,.34,.14,lambda p:T(Matrix.Rotation(math.radians(68),4,'X')@Vector(p)+Vector((0,-.2,.62))))
plant('rastenie_golemo',3.42,9.2,1.95,.21)
ring('luster_dnevna',6.2,7.2,1.95,.55); ring('luster_dnevna2',6.45,7.0,1.72,.32)
FU('podna_lampa'); T=PL(8.28,5.95-.0); T=PL(5.72,8.72-.25) if False else PL(8.32,5.98)
FU('tv_zid')
for i in range(34): a=5.8+i*.056; B_('i_walnut_z',a,a+.036,4.25,4.278,.0,2.5,.002)
B_('i_bblk',5.78,7.72,4.25,4.262,0,2.5,0); rb('i_screen',6.0,7.45,4.285,4.315,1.0,1.82,.006,I,n=2); rb('i_walnut_y',5.8,7.7,4.27,4.66,.28,.58,.008,I,n=2); B_('i_led',5.85,7.65,4.3,4.32,.262,.272,0)
vase('v',7.42,4.47,.58,.3,.09,'i_vase',6); T=PL(6.1,4.47,.58); rb('i_paper',-.12,.12,-.08,.08,0,.03,.003,T,n=1); rb('i_terra',-.11,.1,-.075,.075,.03,.055,.003,T,n=1)
FU('klupa_hodnik'); d_=Vector((3.72-4.65,5.8-4.84)); T=PL(4.2,5.34,0,math.degrees(math.atan2(d_.y,d_.x)))
s_=-1; rb('i_oak_y',-.6,.6,-.44,-.07,.06,.42,.006,T,n=2); rb('i_plum',-.59,.59,-.44,-.08,.42,.49,.03,T,.01,sub=5); B_('i_bblk',-.002,.002,-.4415,-.44,.08,.41,0,T)
for k in range(5): tb('i_bmetal',[(-.45+k*.225,-.052,1.6),(-.45+k*.225,-.1,1.6),(-.45+k*.225,-.11,1.64)],.008,T)
B_('i_oak_y',-.6,.6,-.07,-.052,1.52,1.68,.003,T)
picture('slika_dnevna',8.535,7.75,1.55,1.15,.8,90,'i_art1'); picture('slika_dnevna2',8.535,6.78,1.55,.6,.8,90,'i_art2')
# --- dining
FU('trpezariska_masa'); TU,TV=2.95,7.35; T=PL(TU,TV); disc('i_walnut_y',.68,.715,.75,T,.014,72); lathe('i_walnut_z',[(.3,0),(.31,.02),(.12,.2),(.09,.4),(.13,.6),(.3,.715)],T,48)
vase('v',TU,TV,.75,.22,.1,'i_vase',8); 
for k in range(6): a=math.radians(60*k+30); T_=PL(TU+.47*math.cos(a),TV+.47*math.sin(a),.75); lathe('i_ceram',[(.0001,.004),(.08,.004),(.125,.018),(.127,.02),(.08,.009),(.0001,.009)],T_,32)
def chair(name,u,v,rot):
    FU(name); T=PL(u,v,0,rot); rb('i_boucle',-.22,.22,-.21,.22,.42,.49,.035,T,.012,sub=5)
    shell('i_boucle',lambda s_,t_:(.235*math.sin(math.radians(-105+210*s_)),-.03-.20*math.cos(math.radians(-105+210*s_))-.04*t_,.5+.28*t_*(1-.25*abs(2*s_-1)**2)),26,8,.03,T); legs('i_walnut_z',[(-.17,-.17),(.17,-.17),(-.17,.18),(.17,.18)],.43,.014,T,0,.14)
for k in range(6): a=60*k; chair('stol_%d'%(k+1),TU+.86*math.cos(math.radians(a)),TV+.86*math.sin(math.radians(a)),a+90)
ring('luster_trpezarija',TU,TV,1.72,.48)
# --- kitchen
FU('kujna_dolna'); B_('i_bblk',.33,.9,5.87,9.67,.0,.88,0); B_('i_bblk',.9,2.3,9.1,9.67,0,.88,0)
n=6; w=(9.08-5.87)/n
for i in range(n): B_('i_cash',.9,.92,5.87+i*w+.002,5.87+(i+1)*w-.002,.1,.86,.0015)
for i,(a,b) in enumerate(((.935,1.35),(1.35,1.95),(1.95,2.3))):
    if i==1: B_('i_screen',a+.002,b-.002,9.08,9.1,.28,.86,.002); tb('i_bmetal',[(a+.06,9.05,.76),(b-.06,9.05,.76)],.008); B_('i_cash',a+.002,b-.002,9.08,9.1,.1,.275,.0015)
    else: B_('i_cash',a+.002,b-.002,9.08,9.1,.1,.86,.0015)
FU('kujna_ploca'); SK0,SK1=6.62,7.2
B_('i_black',.317,.94,5.86,SK0,.88,.905,.002); B_('i_black',.317,.94,SK1,9.69,.88,.905,.002); B_('i_black',.317,.42,SK0,SK1,.88,.905,0);B_('i_black',.8,.94,SK0,SK1,.88,.905,.002); B_('i_black',.94,2.3,9.06,9.69,.88,.905,.002); B_('i_black',.33,2.3,9.672,9.684,.905,1.46,0)
for a in((.42,.43,SK0,SK1,.7,.9),(.79,.8,SK0,SK1,.7,.9),(.42,.8,SK0,SK0+.01,.7,.9),(.42,.8,SK1-.01,SK1,.7,.9),(.42,.8,SK0,SK1,.69,.7)): B_('i_alu',*a,0)
tb('i_bmetal',[(.375,6.91,.9),(.375,6.91,1.2)]+[(.375+.11*(1-math.cos(a)),6.91,1.2+.11*math.sin(a)) for a in(math.pi*i/10 for i in range(1,11))]+[(.595,6.91,1.12)],.012); B_('i_screen',1.36,1.94,9.12,9.6,.905,.911,.002)
for x,y,r in((1.5,9.25,.075),(1.8,9.25,.09),(1.5,9.47,.09),(1.8,9.47,.075)): lathe('i_alu',[(r,.9115),(r+.003,.9115)],PL(x,y),40)
FU('kujna_gorna'); 
for a,b in((.33,.99),(.99,1.65),(1.65,2.3)): B_('i_walnut_z',a+.002,b-.002,9.33,9.35,1.46,2.3,.0015)
B_('i_bblk',.33,2.3,9.35,9.67,1.462,2.3,0); B_('i_led',.4,2.25,9.6,9.62,1.45,1.458,0)
FU('frizider'); B_('i_bblk',2.31,2.89,9.1,9.67,0,2.3,0); B_('i_walnut_z',2.312,2.888,9.08,9.1,.08,.9,.0015); B_('i_walnut_z',2.312,2.888,9.08,9.1,.904,2.3,.0015); B_('i_walnut_z',2.3,2.311,9.08,9.67,.0,2.3,0); tb('i_bmetal',[(2.36,9.08,1.0),(2.36,9.05,1.0),(2.36,9.05,1.6),(2.36,9.08,1.6)],.007)
FU('kujna_dekor'); T=PL(.62,9.3,.905); rb('i_bmetal',-.12,.12,-.14,.14,0,.33,.02,T); rb('i_alu',-.07,.07,-.17,-.1,.03,.05,.005,T); T=PL(1.1,9.5,.905); 
for q in range(3): lathe('i_ceram',[(.0001,0),(.045,0),(.05,.09),(.046,.09),(.04,.01),(.0001,.01)],PL(1.02+q*.09,9.52-.02*(q%2),.905),24)
rb('i_oak_z',2.0,2.24,9.6,9.625,.905,1.3,.01); rb('i_walnut_z',2.06,2.27,9.572,9.597,.905,1.2,.01); plant('bilki',.55,8.55,.34,.075,.905,9,'leafB',.25); FU('kujna_dekor'); lathe('i_vase',[(.0001,0),(.06,0),(.15,.06),(.165,.09),(.158,.09),(.13,.055),(.0001,.02)],PL(.62,7.75,.905),32)
for q in range(7): a=q*.9; T=PL(.62+.07*math.cos(a)*(q>0),7.75+.07*math.sin(a)*(q>0),.975+.03*(q==0)); lathe('leafB' if q%3 else 'i_terra',[(.0001,-.035)]+[(.037*math.sin(b),-.037*math.cos(b)) for b in(math.pi*i/10 for i in range(1,10))]+[(.0001,.034)],T,16)
# --- bedroom A (top)
desk('biro_1',1.25,.53,1.4); ochair('stolica_1',1.2,1.12,180)
FU('komoda_1'); rb('i_oak_y',2.05,3.5,.215,.58,.05,.5,.006,I,n=2)
for i in range(3): B_('i_bblk',2.05+i*.483-.001,2.05+i*.483+.002,.58,.5812,.07,.48,0)
vase('v',2.35,.4,.5,.24,.075,'i_vase2',6); T=PL(3.1,.38,.5); rb('i_blue',-.12,.12,-.08,.09,0,.03,.003,T,n=1); rb('i_paper',-.1,.11,-.08,.08,.03,.055,.003,T,n=1)
bedset(PL(3.62,.73),.95,1.93,'krevet_1',False,'i_blue','i_grey',.95); night('nokna_1',5.42,1.5,0)
wardrobe('garderober_1',1.95,2.45,2.1,180); picture('slika_1',2.8,.2,1.5,.9,.62,0,'i_art2')
FU('kilim_1'); rb('i_rug',2.0,4.6,1.25,2.1,0,.018,.008,I,n=2)
# --- bedroom B
desk('biro_2',1.15,3.18,1.4); ochair('stolica_2',1.15,3.8,180)
FU('polica_2'); rb('i_oak_y',1.95,3.35,2.87,3.2,.05,.42,.006,I,n=2); cushion('i_blue',1.3,.34,.1,PL(2.65,3.04,.47)); rb('i_blue',1.95,3.35,2.86,3.1,1.45,1.49,.004,I,n=1)
for k in range(9): B_(['i_terra','i_paper','i_green','i_plum','i_blue','i_paper','i_grey','i_terra','i_paper'][k],2.05+k*.036,2.08+k*.036,2.88,3.05,1.49,1.69+.03*((k*7)%3),.002)
vase('v',2.85,2.98,1.49,.18,.06,'i_vase')
wardrobe('garderober_2',3.99,3.14,1.14,0,n=2); bedset(PL(3.5,5.24,0,180),.92,1.95,'krevet_2',False,'i_green','i_grey',.95)
night('nokna_2',1.28,5.5,180,True,.4); picture('slika_2',2.4,5.75,1.5,.9,.62,180,'i_art1'); FU('kilim_2'); rb('i_rug',1.5,3.9,3.85,4.65,0,.018,.008,I,n=2)
# --- master
FU('panel_spalna')
for i in range(58): a=5.98+i*.056; 
for i in range(56): a=5.95+i*.056; B_('i_walnut_z',11.772,11.8,a,a+.036,0,2.5,.002)
B_('i_bblk',11.788,11.8,5.94,9.1,0,2.5,0)
bedset(PL(9.72,7.55),1.65,1.95,'krevet_glaven',True); night('nokna_3',11.52,6.42,90); night('nokna_4',11.52,8.68,90)
wardrobe('garderober_glaven',8.95,7.5,2.75,-90,n=5); FU('kilim_glaven'); rb('i_rug',9.5,11.3,6.25,8.85,0,.02,.008,I,n=2)
desk('biro_3',11.27,5.24,1.02,0,.55); ochair('stolica_3',11.2,5.78,180)
ring('luster_spalna',10.6,7.55,2.05,.4)
# --- hall
FU('garderober_hodnik'); wardrobe('garderober_hodnik',10.42,4.7,1.16,90,n=2,d=.44)
FU('ogledalo_hodnik'); rb('i_bmetal',9.215,9.25,2.75,3.45,.45,2.05,.01,I,n=2); B_('i_mirror',9.212,9.216,2.77,3.43,.47,2.03,0)
FU('konzola'); rb('i_travs',8.98,9.24,2.7,3.5,.0,.04,.004,I,n=1) if False else None
FU('patika'); rb('i_plum',7.95,8.75,2.45,3.7,0,.012,.005,I,n=1)
# --- bathrooms
def vanity(name,u,v,w):
    FU(name); B_('i_walnut_y',u-w/2,u+w/2,v,v+.46,.42,.8,.003); B_('i_bblk',u-w/2+.002,u+w/2-.002,v+.4585,v+.4605,.6,.606,0); rb('i_marble',u-w/2-.01,u+w/2+.01,v,v+.48,.8,.83,.004,I,n=2)
    T=PL(u,v+.25,.83); lathe('i_ceram',[(.0001,.0),(.13,0),(.175,.04),(.19,.12),(.182,.12),(.165,.045),(.12,.015),(.0001,.012)],lambda p:T((p[0]*1.1,p[1]*.92,p[2])),44); tb('i_bmetal',[(u,v+.01,1.08),(u,v+.17,1.08),(u,v+.18,1.05)],.012); tb('i_bmetal',[(u+.1,v+.01,1.08),(u+.1,v+.05,1.08)],.016)
    FU(name+'_ogledalo'); R_=.36; Z=1.62; TT=lambda p:I((u+p[0],v+.03+p[2],Z+p[1])); lathe('i_mirror',[(.0001,.012),(R_,.012)],TT,64); lathe('i_bmetal',[(R_,.013),(R_+.012,.013),(R_+.012,-.005)],TT,64); lathe('i_led',[(R_-.05,-.012),(R_-.02,-.012)],TT,64)
    FU(name+'_dekor'); lathe('i_vase2',[(.0001,0),(.032,0),(.034,.13),(.012,.15),(.012,.18),(.0001,.18)],PL(u+w/2-.07,v+.12,.83),20)
def shower(name,u0,u1,v0,v1,gl,hu,hv,du,dv):
    FU(name); B_('i_slate',u0,u1,v0,v1,.005,.02,0)
    for q in gl:
        if q[1]-q[0]>q[3]-q[2]: quad('i_glass',(q[0],q[2],.02),(q[1],q[2],.02),(q[1],q[2],2.05),(q[0],q[2],2.05),lambda p:I(tuple(p)))
        else: quad('i_glass',(q[0],q[2],.02),(q[0],q[3],.02),(q[0],q[3],2.05),(q[0],q[2],2.05),lambda p:I(tuple(p)))
    for a,b,c,d in gl: B_('i_bmetal',a-.006,b+.006,c-.006,d+.006,2.05,2.075,.002); B_('i_bmetal',a-.006,b+.006,c-.006,d+.006,.005,.025,.001)
    tb('i_bmetal',[(hu,hv,1.05),(hu,hv,2.12),(hu+du*.08,hv+dv*.08,2.17),(hu+du*.36,hv+dv*.36,2.17),(hu+du*.36,hv+dv*.36,2.13)],.011); disc('i_bmetal',.125,2.11,2.125,PL(hu+du*.36,hv+dv*.36),.004,40); rb('i_bmetal',hu-.13 if dv else hu-.02,hu+.13 if dv else hu+.02,hv-.02 if dv else hv-.13,hv+.02 if dv else hv+.13,1.08,1.13,.01)
    tb('i_bmetal',[(hu+dv*.1,hv+du*.1,1.05)]+[(hu+dv*(.1+.05*math.sin(k)),hv+du*(.1+.05*math.sin(k)),.6+.35*abs(k-1.5)/1.5) for k in(.5,1,1.5,2,2.5)]+[(hu+dv*.12,hv+du*.12,1.6)],.006)
def wc(name,u,v,rot):
    FU(name); T=PL(u,v,0,rot)   # wall at y=0, faces +y
    shp=lambda k,z:(lambda a:(.18*k*math.copysign(abs(math.cos(a))**.8,math.cos(a)),.27+(.27 if math.sin(a)>0 else .25)*k*math.copysign(abs(math.sin(a))**.8,math.sin(a)),z))
    pr=[(.02,.1),(.7,.1),(.9,.2),(1,.36),(1,.4),(1.01,.402),(1.01,.425),(.98,.43),(.02,.432)]; n=40; V=[T(shp(k,z)(2*math.pi*i/n)) for k,z in pr for i in range(n)]; raw('i_ceram',V,[(k*n+i,k*n+(i+1)%n,k*n+n+(i+1)%n,k*n+n+i) for k in range(len(pr)-1) for i in range(n)],-1)
    B_('i_trav',-.3,.3,-.0,.09,0,1.1,.002,T); B_('i_bmetal',-.12,.12,.09,.098,.93,1.08,.002,T)
vanity('lavabo_1',6.22,2.17,.76); shower('tus_1',6.75,7.64,2.17,3.25,[(6.75,6.758,2.17,3.25)],7.2,2.18,0,1); wc('wc_1',7.64,3.68,90)
FU('krpa_1'); tb('i_bmetal',[(6.0,4.12,1.5),(6.6,4.12,1.5)],.008); shell('i_linen',lambda s_,t_:(6.08+.42*s_,4.105-.004*math.sin(s_*20),1.5-.6*t_),20,6,.012)
vanity('lavabo_2',9.85,2.17,.8); wc('wc_2',9.36,3.35,-90)
FU('peralna'); rb('i_wash',10.42,11.02,2.18,2.76,0,.85,.012,I,n=2); TT=lambda p:I((10.72+p[0],2.765+p[2],.46+p[1])); lathe('i_alu',[(.2,0),(.2,.012),(.165,.02),(.16,.01)],TT,48); lathe('i_screen',[(.0001,.02),(.08,.018),(.16,.008)],TT,48); B_('i_screen',10.8,10.98,2.76,2.763,.74,.81,0); B_('i_oak_y',10.4,11.79,2.17,2.78,.86,.89,.002)
FU('orman_kupatilo'); B_('i_bblk',10.42,11.79,2.17,2.48,1.5,2.36,0); 
for i in range(3): a=10.42+i*.457; B_('i_walnut_z',a+.002,a+.455,2.48,2.5,1.5,2.36,.0015)
FU('kosnica'); lathe('i_oak_z',[(.0001,0),(.17,0),(.2,.42),(.185,.42),(.16,.02),(.0001,.02)],PL(11.45,2.5),28); 
shower('tus_2',10.76,11.79,3.75,4.84,[(11.15,11.79,3.75,3.758)],11.28,4.835,0,-1)
FU('krpa_2'); tb('i_bmetal',[(11.77,2.95,1.45),(11.77,3.5,1.45)],.008); shell('i_taupe',lambda s_,t_:(11.765-.004*math.sin(s_*20),3.02+.4*s_,1.45-.6*t_),20,6,.012)
lay('lo'); flush()
# ---------- what is seen from the windows (only for the inside views)
VW=coll('pogled'); random.seed(9)
for i in range(26):
    e=inst(tr[i%3],(random.uniform(-34,40),random.uniform(-33,-17.5),-.1),random.uniform(.8,1.25),random.uniform(0,6)); veg.objects.unlink(e); VW.objects.link(e)
lay('pogled'); NX,NY=90,26; vs=[];fs=[]
for j in range(NY):
    for i in range(NX): x=-1000+2000*i/(NX-1); y=-60-900*j/(NY-1); h=math.hypot(x,y); vs.append((x,y,-.8+max(0,h-90)*.085*(.75+.7*noise.noise((x*.004,y*.004,2)))+(3*noise.noise((x*.03,y*.03,4)) if h>120 else 0)))
for j in range(NY-1):
    for i in range(NX-1): fs.append((j*NX+i,j*NX+NX+i,j*NX+NX+i+1,j*NX+i+1))
raw('hill',vs,fs,-1); flush()
for o in VW.objects: o.visible_shadow=False
# ---------- lights
IL=coll('svetla')
def al(u,v,z,p,size=.5,down=True,col=(1,.88,.75)):
    l=bpy.data.lights.new('s','AREA'); l.energy=p; l.shape='DISK'; l.size=size; l.color=col; o=bpy.data.objects.new('svetlo',l); o.location=AW((u,v,z)); o.visible_camera=False; o.visible_glossy=False; IL.objects.link(o); return o
K_=.62
for u,v,p in((1.6,1.4,26),(4.2,1.4,18),(1.6,4.3,24),(3.4,4.3,16),(5.2,3.9,10),(6.7,5.1,22),(8.4,3.3,14),(1.5,7.4,26),(2.95,7.35,26),(4.6,7.3,22),(6.2,7.2,34),(7.4,8.3,16),(9.9,4.7,7),(10.2,6.3,18),(10.4,8.4,22),(6.5,3.3,16),(9.9,3.1,14),(11.25,3.6,10)): al(u,v,2.44,p*K_)
def apt_cams():
    D={}
    def c(n,p,q,lens,ar=16/9,sh=0,lvl=True):
        cd=bpy.data.cameras.new(n); cd.lens=lens; cd.sensor_width=36; cd.sensor_fit='HORIZONTAL'; cd.clip_start=.03; cd.clip_end=2000; cd.shift_y=sh; o=bpy.data.objects.new(n,cd); a=AW(p);b=AW(q)
        if lvl: b.z=a.z
        o.location=a; o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler(); o['ar']=ar; sc.collection.objects.link(o); D[n]=o
    c('doll',(6.0,11.4,18.4),(6.0,5.05,.3),36,16/10,0,False)
    c('dnevna',(3.95,6.0,1.45),(7.1,8.75,1),19,sh=-.05); c('dnevna2',(8.35,9.2,1.5),(4.6,4.9,1),18,sh=-.05); c('kujna',(5.7,6.55,1.45),(.9,8.0,1),20,sh=-.05); c('soba1',(5.15,1.95,1.5),(1.2,1.05,1),17,sh=-.06); c('soba2',(4.4,3.95,1.45),(.7,4.5,1),17,sh=-.06); c('spalna',(9.42,5.62,1.45),(11.1,8.5,1),17,sh=-.06); c('banja1',(5.86,4.0,1.45),(7.0,2.3,1),15,sh=-.05); c('banja2',(9.5,3.85,1.45),(11.0,2.55,1),15,sh=-.05); c('hodnik',(8.05,6.25,1.5),(8.75,2.6,1),19,sh=-.04)
    return D
def apt_mode(n):
    ins=n not in('hero','match','left','right','front','doll')
    def vis(c,on):
        if c in COL:
            COL[c].hide_render=not on
    vis('hi',n!='doll'); vis('tavan',n!='doll'); vis('cap',n=='doll'); vis('svetla',True); vis('pogled',ins)
    for o in COL['Mebel'].objects:
        if o.name.startswith('Mebel|luster'): o.hide_render=(n=='doll')
    sc.view_settings.exposure=float(A.get('iev',1.0)) if ins else (.8 if n=='doll' else .35)
