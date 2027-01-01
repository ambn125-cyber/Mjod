import bmesh
D=math.radians
def R(x=0,y=0,z=0): return Euler((D(x),D(y),D(z)))
GUM=mat("gum",(226,112,124),.24,0,(235,110,120),.06,coat=.7); EN=mat("enamel",(248,246,240),.17,0,(235,238,250),.10,coat=.9)
WAT=mat("water",(176,222,255),.04,0,(120,190,255),.35,coat=1); WAT.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=.72
TUBE=mat("tube",(132,104,190),.12,0,(110,80,190),.12,coat=1); TUBE.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=.72
TIP=mat("tip",(244,244,248),.3,0,coat=.4); NAVY=mat("navy",(44,46,120),.3,0,coat=.5)
arch=lambda x:.045*x*x
H_=[(0,2.6,4.3),(1,2.15,3.9),(2,2.35,4.2),(3,2.1,3.7),(4,2.2,3.5)]
TE=[]; x=0
for i,w,h in H_:
    c=x+w/2; TE+= [(c,w,h),(-c,w,h)]; x+=w*.985
GX=[0]; x=0
for i,w,h in H_[:-1]: x+=w*.985; GX+=[x,-x]
def crown(c,w,h):
    V=[];F=[];n=40;m=26; yaw=math.atan(2*.045*c)
    for k in range(m):
        v=k/(m-1); z=-h+(h+1.0)*v
        e=min(1,v/.16); rnd=math.sqrt(max(0,1-(1-e)**2)); hw=w/2*(1-.30*max(0,v-.25)**1.25)*(.70+.30*rnd) if e<1 else w/2*(1-.30*max(0,v-.25)**1.25)
        d=(.38+.50*math.sin(math.pi*v**.85))*(.35+.65*rnd); oy=-.34*math.sin(math.pi*min(1,v*1.05))+.25*(1-v)**2
        for q in range(n):
            t=2*math.pi*q/n; a,b=math.cos(t),math.sin(t); p=2.7; r=(abs(a)**p+abs(b)**p)**(-1/p); X,Y=a*r*hw,b*r*d+oy
            V.append((c+X*math.cos(yaw)-Y*math.sin(yaw),arch(c)+X*math.sin(yaw)+Y*math.cos(yaw),z+(.10*math.cos(a*3.1) if k==0 else 0)))
    for k in range(m-1):
        for q in range(n): j=(q+1)%n; F.append((k*n+q,k*n+j,(k+1)*n+j,(k+1)*n+q))
    F.append(tuple(range(n-1,-1,-1)))
    me=bpy.data.meshes.new("cr"); me.from_pydata(V,[],F); o=bpy.data.objects.new("cr",me); sc.collection.objects.link(o); link(o,EN); smooth(o,1); return o
for c,w,h in TE: crown(c,w,h)
def blobs(pts,m,vox,it=12):
    bm=bmesh.new()
    for (x,y,z),s in pts:
        b=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
        for v in b["verts"]: v.co=Vector((x+v.co.x*s[0],y+v.co.y*s[1],z+v.co.z*s[2]))
    me=bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("b",me); sc.collection.objects.link(o)
    a=o.modifiers.new("r","REMESH"); a.mode="VOXEL"; a.voxel_size=vox; a.use_smooth_shade=True; b=o.modifiers.new("s","SMOOTH"); b.factor=.6; b.iterations=it; link(o,m); return o
gs=sorted(GX)
V=[];F=[];NX=380;NZ=34
for i in range(NX):
    X=-11.5+23*i/(NX-1); lo=max([g for g in gs if g<=X] or [-12.2]); hi=min([g for g in gs if g>X] or [12.2]); u=(X-lo)/(hi-lo); sn=math.sin(math.pi*u); zg=-1.55+1.75*sn**.62
    for j in range(NZ):
        v=j/(NZ-1)
        if v<.3: t=v/.3*math.pi/2; z=zg+.5*(1-math.cos(t)); y=.45-1.5*math.sin(t)
        else: t=(v-.3)/.7; z=zg+.5+(9.5-zg)*t; y=-1.05-.10*math.sin(min(1,t*5)*math.pi)+1.6*t*t
        y-=.22*(sn**.8-.5)*max(0,1-abs(v-.42)*2.6); V.append((X,arch(X)+y,z))
for i in range(NX-1):
    for j in range(NZ-1): F.append((i*NZ+j,(i+1)*NZ+j,(i+1)*NZ+j+1,i*NZ+j+1))
me=bpy.data.meshes.new("gum"); me.from_pydata(V,[],F); o=bpy.data.objects.new("gum",me); sc.collection.objects.link(o); link(o,GUM); smooth(o); q=o.modifiers.new("s","SMOOTH"); q.factor=.5; q.iterations=10
# ---- food left in the gaps
random.seed(11)
def food(kind,g,z,s=1,rot=0):
    e=empty("fd"); e.location=(g,arch(g)-.62,z); e.rotation_euler=R(0,rot,0)
    if kind=="noodle":
        m=mat("noodle",(238,150,46),.28,0,(240,140,40),.1,coat=.7)
        for pp in ([(-.55,-.1,1.0),(-.15,-.42,.75),(.2,-.1,.25),(-.05,.05,-.25),(-.3,-.35,-.8),(.15,-.5,-1.35),(.55,-.35,-1.2)],[(.6,-.2,.7),(.25,-.35,.45),(.0,.0,0),(.2,-.1,-.5)]):
            cu=bpy.data.curves.new("nd","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.15*s; cu.bevel_resolution=6; cu.use_fill_caps=True; sp=cu.splines.new("NURBS"); sp.points.add(len(pp)-1)
            for p,q in zip(sp.points,pp): p.co=(q[0]*s,q[1]*s,q[2]*s,1)
            sp.use_endpoint_u=True; sp.order_u=4; sp.resolution_u=12; o=bpy.data.objects.new("nd",cu); sc.collection.objects.link(o); cu.materials.append(m); o.parent=e
    elif kind=="leaf":
        m=mat("leaf",(58,140,48),.35,0,(40,120,30),.1,coat=.3); V=[];F=[];N=13;M=9
        for i in range(N):
            for j in range(M):
                u=i/(N-1)*2-1; v=j/(M-1)*2-1; w=(1-abs(u)**2.2)*(.62+.16*math.sin(u*13)); V.append((u*.95*s,-.16*math.cos(u*3+v*2)-.10*abs(v),v*w*.75*s+.16*math.sin(u*2.4)))
        for i in range(N-1):
            for j in range(M-1): F.append((i*M+j,i*M+j+1,(i+1)*M+j+1,(i+1)*M+j))
        me=bpy.data.meshes.new("l"); me.from_pydata(V,[],F); o=bpy.data.objects.new("l",me); sc.collection.objects.link(o); link(o,m,e); smooth(o,1); q=o.modifiers.new("t","SOLIDIFY"); q.thickness=.07
    else:
        col={"meat":(140,74,40),"sauce":(226,92,26),"rice":(246,226,176)}[kind]; m=mat(kind,col,.32,0,col,.08,coat=.6)
        P_=[((random.uniform(-.28,.28)*s,random.uniform(-.14,.14)*s,random.uniform(-.42,.42)*s),tuple(random.uniform(.2,.4)*s for _ in range(3))) for _ in range(9)]
        o=blobs(P_,m,.045,2); o.parent=e
        t=bpy.data.textures.new("n","CLOUDS"); t.noise_scale=.13; d=o.modifiers.new("d","DISPLACE"); d.texture=t; d.strength=.2
    return e
FD=[food("noodle",GX[0],-2.1,1.0,0),food("leaf",GX[2],-2.15,.95,62),food("meat",GX[1],-2.1,.9,-10),food("rice",GX[4],-2.0,.8),food("leaf",GX[3],-2.0,.75,118)]
def lights(c):
    x,y,z=c
    area((x-8,y-9,z+3),c,3,900,(1,1,1),12); area((x+9,y-7,z-1),c,2.4,850,(.78,.88,1),12); area((x,y-12,z-8),c,6,420); area((x,y+5,z-7),(x,y,z-2),5,500,(.6,.8,1))
lights((0,0,-1.6))
def rel(f,loc,d): pass
if SHOT=="teeth":
    look(1,(1.5,-33,-4.2),(0,0,-1.9)); look(12,(1.1,-27,-3.8),(0,0,-1.9)); look(42,(-.6,-17.5,-3.3),(-.1,0,-1.85))
if SHOT=="pass":
    B=empty("B"); head(B); B.scale=(1.45,1.45,1.45); ZB=-2.3-5.95*1.45
    look(1,(0,-30,-3.6),(0,0,-2.3)); look(32,(0,-28,-3.6),(0,0,-2.3)); look(58,(-.5,-13.5,-3.0),(-.1,0,-1.85))
    for f,x in((1,-9.5),(16,3.6),(27,-3.6),(39,13.5)): key(B,"location",f,Vector((x,arch(x)-2.28 if abs(x)<9 else -1.2,ZB)))
    for f in range(1,41): key(B,"rotation_euler",f,R(0,3.2*math.sin(f*2.1),180+(8 if f<16 else -8 if f<27 else 8)),"LINEAR")
if SHOT=="jet":
    look(1,(2.6,-36,-6.4),(.4,0,-3.1)); look(22,(2.0,-29,-5.4),(.3,0,-3.0)); look(33,(1.0,-28.5,-5.2),(-.2,0,-2.95)); look(42,(1.9,-28.5,-5.1),(1.7,0,-3.0)); look(51,(1.6,-28.5,-4.9),(1.5,0,-2.9)); look(66,(0,-26,-3.6),(0,0,-2.5))
    N=empty("N"); pa=[(7.4,-6.4,-20),(6.6,-6.2,-14),(6.1,-6.0,-10.6),(5.6,-5.6,-8.9),(4.2,-4.9,-7.7),(3.3,-4.1,-6.6)]
    cu=bpy.data.curves.new("n","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.42; cu.bevel_resolution=8; cu.use_fill_caps=True; sp=cu.splines.new("NURBS"); sp.points.add(len(pa)-1)
    for p,q in zip(sp.points,pa): p.co=(*q,1)
    sp.use_endpoint_u=True; sp.order_u=4; sp.resolution_u=14; o=bpy.data.objects.new("n",cu); sc.collection.objects.link(o); cu.materials.append(TUBE); o.parent=N
    cu2=cu.copy(); cu2.bevel_depth=.2; cu2.materials.clear(); cu2.materials.append(mat("inner",(190,215,255),.1,0,(150,190,255),.3)); o=bpy.data.objects.new("n2",cu2); sc.collection.objects.link(o); o.parent=N
    a,b=Vector(pa[-1]),Vector((0,-.55,-2.05)); dr=(b-a).normalized()
    tp=lathe("tip",[(.02,-.5),(.5,-.5),(.52,-.1),(.46,.5),(.34,.9),(.30,1.0),(.12,1.02)],TIP,N,40); tp.rotation_mode="QUATERNION"; tp.rotation_quaternion=dr.to_track_quat("Z","Y"); tp.location=a
    a2=a+dr*1.0; L_=(b-a2).length
    J=empty("J",N); J.location=a2; J.rotation_mode="QUATERNION"; J.rotation_quaternion=dr.to_track_quat("Z","Y")
    jet=lathe("jet",[(.13+.015*math.sin(k*1.7),L_*1.04*k/24) for k in range(25)],WAT,J,20)
    tx=bpy.data.textures.new("jn","CLOUDS"); tx.noise_scale=.35; dm=jet.modifiers.new("d","DISPLACE"); dm.texture=tx; dm.strength=.16; dm.texture_coords="OBJECT"; te=empty("te"); dm.texture_coords_object=te
    for f in range(1,70): key(te,"location",f,Vector((0,0,-f*.9)),"LINEAR")
    HIT=[(0,10,19),(1,23,31),(2,35,43)]; ORD=[FD[0],FD[1],FD[2]]; gx=[GX[0],GX[2],GX[1]]
    for f,x in((1,9),(7,gx[0]),(21,gx[0]),(25,gx[1]),(33,gx[1]),(38,gx[2]),(50,gx[2]),(60,11)): key(N,"location",f,Vector((x,arch(x) if abs(x)<6 else 1.5,-3 if f==1 else 0)))
    for f,v in((1,.001),(8,.001),(11,1),(49,1),(52,.001)): key(J,"scale",f,Vector((1 if v>.5 else .6,1 if v>.5 else .6,v)),"LINEAR")
    random.seed(5)
    for (k,f0,f1),e in zip(HIT,ORD):   # wobble then fly at the camera
        p=e.location.copy(); r0=e.rotation_euler.copy(); vx=(-.10,-.20,.22)[k]
        for f in range(1,69):
            if f<f0: q=p; r=r0
            elif f<f1: w=(f-f0)/(f1-f0); q=p+Vector((.07*math.sin(f*3.1),-.12*w,.07*math.cos(f*2.7)+.10*w)); r=Euler((r0.x+.18*w*math.sin(f*2.9),r0.y+.25*w*math.sin(f*2.3),r0.z))
            else: u=f-f1; q=p+Vector((vx*u*1.5,-.12-.95*u,.10+.20*u-.022*u*u)); r=Euler((r0.x+u*.33,r0.y+u*.21,r0.z+u*.27))
            key(e,"location",f,q,"LINEAR"); key(e,"rotation_euler",f,r,"LINEAR")
    for e in FD[3:]:
        for f in(1,24,25): key(e,"scale",f,Vector((1,1,1)) if f<25 else Vector((0,0,0)),"CONSTANT")
    me=bpy.data.meshes.new("dr"); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bm.to_mesh(me); bm.free(); me.materials.append(WAT)
    for p in me.polygons: p.use_smooth=True
    def nx(f):
        pts=[(7,0),(21,0),(25,1),(33,1),(38,2),(70,2)]
        for (a_,i),(b_,j) in zip(pts,pts[1:]):
            if a_<=f<=b_: u=(f-a_)/(b_-a_); return gx[i]*(1-u)+gx[j]*u
        return gx[0]
    for i in range(300):
        f0=random.uniform(10.5,50); x=nx(f0); an=random.uniform(0,2*math.pi); s=random.uniform(.10,.42); v=Vector((math.cos(an)*s,-random.uniform(.12,.5),math.sin(an)*s*.9+.05)); rd=random.choice([.05,.07,.09,.12,.17]); lf=random.randint(9,17)
        o=bpy.data.objects.new("d",me); sc.collection.objects.link(o); st=int(f0)
        o.scale=(0,0,0); key(o,"scale",max(0,st-1),Vector((0,0,0)),"CONSTANT")
        for u in range(0,lf,2): 
            q=Vector((x,arch(x)-.75,-2.05))+v*u+Vector((0,0,-.013*u*u)); key(o,"location",st+u,q,"LINEAR"); g=rd*(1-.5*u/lf); key(o,"scale",st+u,Vector((g,g*1.0,g*1.25)),"LINEAR")
        key(o,"scale",st+lf,Vector((0,0,0)),"CONSTANT")
