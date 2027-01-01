handle(P); H.location=(0,0,13.1); br,kp=head(H); D=math.radians
def kv(f,v,ip="BEZIER"):
    kp.value=v; kp.keyframe_insert("value",frame=f)
def R(x=0,y=0,z=0): return Euler((D(x),D(y),D(z)))
if SHOT in("press1","press2"):
    T=empty("T"); tt=tooth(T); tt.location=(-2.35,0,0); BX=-1.0   # origin of T = its right face
    rig((-1,0,16),1.1); area((-3,-14,20),(-3,0,18),6,900)
    P.rotation_euler=R(0,0,-62)
if SHOT=="press1":
    look(1,(2.5,-43,17.2),(-.9,0,15.9)); look(44,(1.0,-39,17.0),(-.9,0,15.9))
    key(T,"location",1,Vector((BX,0,17.6))); key(T,"location",15,Vector((BX,0,17.6))); key(T,"location",20,Vector((BX-.45,0,17.6))); key(T,"location",26,Vector((BX-.28,0,17.6))); key(T,"location",44,Vector((BX-.3,0,17.6)))
    key(T,"scale",1,Vector((1,1,1))); key(T,"scale",15,Vector((1,1,1))); key(T,"scale",20,Vector((.88,1.05,1.07))); key(T,"scale",26,Vector((.94,1.02,1.03))); key(T,"scale",44,Vector((.93,1.02,1.03)))
    key(T,"rotation_euler",1,R(0,0,20)); key(T,"rotation_euler",15,R(0,0,12)); key(T,"rotation_euler",20,R(0,-5,12)); key(T,"rotation_euler",44,R(0,-3,8))
    for f,x in((1,11),(10,.62),(14,.5),(20,-.35),(26,-.2),(44,-.22)): key(P,"location",f,Vector((x,0,0)))
    for f,v in((1,0),(13,0),(20,1),(26,.88),(44,.9)): kv(f,v)
    for f,v in((1,0),(19,0),(21,3.2),(28,1.6),(31,3.2),(38,1.6),(41,3.2),(44,3)): emi(LED,f,v*.5)
if SHOT=="press2":
    look(1,(1.5,-22,20),(-.4,0,18.6)); look(26,(1.2,-19.5,19.6),(-.3,0,18.5)); look(39,(1.6,-18.2,13.6),(-1.35,0,12.7)); look(66,(.2,-17.0,13.4),(-1.3,0,12.7))
    for f,x in((1,.5),(8,.42),(24,-.38),(30,-.3),(66,-.3)): key(P,"location",f,Vector((x,0,0)))
    for f,v in((1,0),(7,.05),(24,1),(66,.95)): kv(f,v)
    for f,x,s in((1,0,1),(8,0,1),(24,-.45,.89),(66,-.4,.91)):
        key(T,"location",f,Vector((BX+x,0,17.6))); key(T,"scale",f,Vector((s,1+(1-s)*.4,1+(1-s)*.5)))
    key(T,"rotation_euler",1,R(0,0,14))
    for f,v in((1,0),(24,0),(26,3.3),(33,1.7),(37,3.3),(44,1.7),(48,3.3),(55,1.7),(59,3.3),(66,1.7)): emi(LED,f,v*.5)
if SHOT=="vs":
    Q=empty("Q"); pb=mat("pb",(240,243,248),.25,0,coat=.5); 
    me=lathe("ph",[(.02,0),(.5,.02),(.72,.3),(.78,2),(.62,5),(.78,7.5),(.7,9.5),(.42,11.5),(.34,13.5),(.3,15),(.05,15.2)],pb,Q,48)
    for v in me.data.vertices: v.co.y=v.co.y*.55+.25*math.sin(v.co.z*.35)
    for z,n in[(15.0+i*.42,3) for i in range(6)]:
        for k in range(n):
            bpy.ops.mesh.primitive_cylinder_add(radius=.13,depth=1.0,location=((k-1)*.29,-.62,z),rotation=(math.pi/2,0,0),vertices=16); link(bpy.context.object,WHITE,Q)
    pl=lathe("pp",[(.02,-.16),(.9,-.16),(1,0),(.9,.16),(.02,.16)],pb,Q,48)
    for v in pl.data.vertices: x,y,z=v.co; v.co=(x*.56,z+.02,y*1.45+16.05)
    rig((0,0,10),1.3); look(1,(0,-58,11.5),(0,0,12.6)); look(41,(0,-49,11.5),(0,0,12.6))
    key(Q,"location",1,Vector((0,0,0))); key(Q,"location",15,Vector((0,0,0)),"LINEAR"); key(Q,"location",27,Vector((-17,2,5)))
    key(Q,"rotation_euler",1,R(0,-3,-25)); key(Q,"rotation_euler",15,R(0,3,10),"LINEAR"); key(Q,"rotation_euler",27,R(40,-150,60))
    key(P,"location",1,Vector((34,0,20))); key(P,"location",7,Vector((34,0,20)),"LINEAR"); key(P,"location",16,Vector((-.9,0,-.4))); key(P,"location",21,Vector((.25,0,.1))); key(P,"location",27,Vector((0,0,0))); key(P,"location",41,Vector((0,0,.15)))
    key(P,"rotation_euler",1,R(0,70,-200)); key(P,"rotation_euler",7,R(0,70,-200),"LINEAR"); key(P,"rotation_euler",16,R(0,-9,-30)); key(P,"rotation_euler",21,R(0,5,-18)); key(P,"rotation_euler",41,R(0,2,12))
if SHOT=="snap":
    rig((0,0,14),1.1); look(1,(4,-37,16),(0,0,14.6)); look(30,(1,-32,15),(0,0,14.3)); P.rotation_euler=R(0,0,-25)
    for f,z in((1,26),(4,21),(13,13.3),(16,13.0),(19,13.16),(22,13.1),(30,13.1)): key(H,"location",f,Vector((0,0,z)),"LINEAR" if f<13 else "BEZIER")
    for f,r in((1,-400),(14,-14),(17,6),(21,0)): key(H,"rotation_euler",f,R(0,0,r))
    for f,z in((1,0),(15,0),(17,-.45),(21,.12),(26,0)): key(P,"location",f,Vector((0,0,z)))
if SHOT=="paste":
    rig((0,0,19),1.0); P.rotation_euler=R(-34,8,-24); bpy.context.view_layer.update(); c=P.matrix_world@Vector((0,-.9,19.0))
    look(1,c+Vector((3.5,-13.5,5.2)),c+Vector((0,0,.55))); look(26,c+Vector((1.2,-11.8,3.2)),c+Vector((0,0,.55)))
    for s in range(4):
        cu=bpy.data.curves.new("p","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.15; cu.bevel_resolution=6; cu.use_fill_caps=True
        sp=cu.splines.new("POLY"); N=90; sp.points.add(N-1)
        for i in range(N):
            t=i/(N-1); z=4.95+t*2.15; x=.20*math.sin(t*math.pi*5); y=-1.33-.05*math.sin(t*9); th=t*15+s*math.pi/2; r=.135*min(1,(1-t)*7+.05)
            up=.42*max(0,(t-.93)/.07)
            sp.points[i].co=(x+r*math.cos(th),y+r*math.sin(th)-up,z,1); sp.points[i].radius=max(.08,min(1,(1-t)*9+.12))
        o=bpy.data.objects.new("p",cu); sc.collection.objects.link(o); o.parent=H; cu.materials.append(PASTE if s%2 else PASTEW)
        for f,v in((1,0.0),(2,.0),(19,1)): cu.bevel_factor_end=v; cu.keyframe_insert("bevel_factor_end",frame=f)
if SHOT=="swap":
    rig((0,0,16),1.3); look(1,(0,-44,15.5),(0,0,16.4)); look(56,(0,-40,15.5),(0,0,16.4)); P.rotation_euler=R(0,0,-14)
    HS=[H]
    for i in range(3):
        h=empty("h%d"%i,P); HS.append(h)
        for c in list(H.children):
            d=c.copy(); d.parent=h; sc.collection.objects.link(d)
    SL=[Vector((-3.5,1,13.6)),Vector((-2.9,2.5,18.0)),Vector((2.7,2.5,19.2)),Vector((3.5,1,13.0))]
    ON=Vector((0,0,13.1)); pos=[None,SL[1],SL[2],SL[3]]; free=SL[0]
    for i,h in enumerate(HS):
        p=ON if i==0 else pos[i]; key(h,"location",1,p); key(h,"rotation_euler",1,R(0,0 if i==0 else(-16 if p.x<0 else 16),0))
    cur=0
    for n,f in((1,6),(3,22),(2,38)):
        o,h=HS[cur],HS[n]; here=pos[n]
        key(o,"location",f,ON); key(o,"rotation_euler",f,R()); key(o,"location",f+4,ON+Vector((0,0,3.6))); key(o,"location",f+11,free); key(o,"rotation_euler",f+11,R(0,-16 if free.x<0 else 16,360))
        key(h,"location",f,here); key(h,"rotation_euler",f,R(0,-16 if here.x<0 else 16,0)); key(h,"location",f+7,ON+Vector((0,-1.5,2.8))); key(h,"location",f+11,ON+Vector((0,0,-.05))); key(h,"location",f+13,ON); key(h,"rotation_euler",f+10,R(0,0,360))
        pos[cur]=free; free=here; cur=n
    for f in(16,32,48): key(P,"location",f,Vector((0,0,0))); key(P,"location",f+2,Vector((0,0,-.35))); key(P,"location",f+6,Vector((0,0,0)))
if SHOT=="hero":
    rig((0,0,10),1.35); look(1,(0,-78,12),(0,0,12.5)); look(20,(0,-66,12),(0,0,12.6)); look(140,(0,-61,12),(0,0,12.5))
    for f,r in((1,-330),(18,-38),(140,16)): key(P,"rotation_euler",f,R(0,9,r))
    for f,z in((1,-26),(14,.7),(20,-.15),(27,0),(140,.25)): key(P,"location",f,Vector((-1.6,0,z)))
    emi(PWR,1,0); emi(PWR,20,0); emi(PWR,24,2.2)
