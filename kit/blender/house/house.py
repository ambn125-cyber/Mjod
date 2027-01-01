# blender -b -P house.py -- kitchen|flat outdir f0 f1   (env PCT, SPP, TH)  : toy kitchen that gets clean item by item / apartment that grows room by room
import bpy,sys,os,math,random
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; WHAT,OUT,F0,F1=a[0],a[1],int(a[2]),int(a[3]); FR=[int(x) for x in a[4].split(',')] if len(a)>4 else None
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine="CYCLES"; sc.cycles.device="CPU"; sc.cycles.samples=int(os.environ.get("SPP","6")); sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.06
sc.cycles.use_denoising=True; sc.cycles.denoiser="OPENIMAGEDENOISE"; sc.cycles.denoising_prefilter="FAST"; sc.cycles.max_bounces=3; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False
sc.render.use_persistent_data=True; sc.render.threads_mode="FIXED"; sc.render.threads=int(os.environ.get("TH","1")); sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.resolution_percentage=int(os.environ.get("PCT","60"))
sc.render.fps=30; sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_mode="RGBA"; sc.render.film_transparent=True; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.45
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.82,.9,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.62
def sun(rot,e,ang,col=(1,.95,.86)):
    l=bpy.data.lights.new("s","SUN"); l.energy=e; l.angle=ang; l.color=col; o=bpy.data.objects.new("s",l); o.rotation_euler=rot; sc.collection.objects.link(o)
srgb=lambda c:tuple(((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)+(1,)
f=lambda s:1+s*30
def key(o,path,s,v,idx=-1,ip='BEZIER'):
    if idx>=0: getattr(o,path)[idx]=v
    else: setattr(o,path,v)
    o.keyframe_insert(path,index=idx,frame=f(s))
def fcs(ad):
    act=ad.action
    try: return list(act.fcurves)
    except AttributeError: return [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
M={}
def mat(name,col,rough=.45,metal=0,wipe=None,emit=0):
    """wipe=(t0,t1,x0,x1): dirty until a front travels from world x0 to x1"""
    if name in M: return M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N["Principled BSDF"]; b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal; b.inputs["Base Color"].default_value=srgb(col)
    if emit: b.inputs["Emission Color"].default_value=srgb(col); b.inputs["Emission Strength"].default_value=emit
    if wipe:
        t0,t1,x0,x1=wipe; g=N.new("ShaderNodeNewGeometry"); s=N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"],s.inputs[0])
        v=N.new("ShaderNodeValue"); n=N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=3.2; n.inputs["Detail"].default_value=5; L.new(g.outputs["Position"],n.inputs["Vector"])
        v.outputs[0].default_value=x0; v.outputs[0].keyframe_insert("default_value",frame=f(t0)); v.outputs[0].default_value=x1; v.outputs[0].keyframe_insert("default_value",frame=f(t1))
        sg=1 if x1>x0 else -1
        sub=N.new("ShaderNodeMath"); sub.operation="SUBTRACT"; L.new(s.outputs[0],sub.inputs[0]); L.new(v.outputs[0],sub.inputs[1])
        mr=N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=-.07*sg; mr.inputs["From Max"].default_value=.07*sg; L.new(sub.outputs[0],mr.inputs["Value"])   # 1 = still dirty
        st=N.new("ShaderNodeMapRange"); st.inputs["From Min"].default_value=.42; st.inputs["From Max"].default_value=.66; st.inputs["To Min"].default_value=.42; L.new(n.outputs["Fac"],st.inputs["Value"])
        mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; L.new(mr.outputs[0],mu.inputs[0]); L.new(st.outputs[0],mu.inputs[1])
        mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs["A"].default_value if False else None
        ca=[i for i in mx.inputs if i.type=="RGBA"]; ca[0].default_value=srgb(col); ca[1].default_value=srgb(tuple(int(c*.34+d*.28) for c,d in zip(col,(120,84,40)))); L.new(mu.outputs[0],mx.inputs[0]); L.new([o for o in mx.outputs if o.type=="RGBA"][0],b.inputs["Base Color"])
        rr=N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value=rough; rr.inputs["To Max"].default_value=.9; L.new(mr.outputs[0],rr.inputs["Value"]); L.new(rr.outputs[0],b.inputs["Roughness"])
    M[name]=m; return m
def box(c,s,m,bev=.02,par=None,seg=3):
    me=bpy.data.meshes.new("b"); x,y,z=[v/2 for v in s]; V=[(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    me.from_pydata(V,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o=bpy.data.objects.new("b",me); o.location=c; sc.collection.objects.link(o); me.materials.append(m)
    if bev: d=o.modifiers.new("b","BEVEL"); d.width=min(bev,min(s)*.45); d.segments=seg; [setattr(p,'use_smooth',True) for p in me.polygons]; o.modifiers.new("n","WEIGHTED_NORMAL")
    if par: o.parent=par
    return o
def cyl(c,r,h,m,rot=(0,0,0),par=None,r2=None,seg=40):
    bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r if r2 is None else r2,depth=h,location=c,rotation=rot); o=bpy.context.object; o.data.materials.append(m); [setattr(p,'use_smooth',len(p.vertices)==4) for p in o.data.polygons]
    if par: o.parent=par
    return o
def empty(c,par=None): o=bpy.data.objects.new("e",None); o.location=c; sc.collection.objects.link(o); o.parent=par; return o
NAVY,GOLD,WHITE,BLUE=(18,52,128),(247,190,30),(246,248,252),(60,150,235)
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.sensor_fit="VERTICAL"; cam.data.sensor_height=36; tgt=empty((0,0,0)); tr=cam.constraints.new("TRACK_TO"); tr.target=tgt; tr.track_axis="TRACK_NEGATIVE_Z"; tr.up_axis="UP_Y"
def bounce(o,t,s=1.07):
    for dt,v in((-.05,1),(.1,s),(.24,.985),(.36,1)): o.scale=(v,)*3; o.keyframe_insert("scale",frame=f(t+dt))
if WHAT=="kitchen":
    sun((math.radians(48),0,math.radians(-32)),3.0,.25); cam.data.lens=60
    Tw,Tf,Tc,To,Tn,Th,Tg,Tr=3.0,3.5,4.12,4.55,5.55,6.18,6.72,7.22
    wall=mat("wall",(232,240,248),.5,wipe=(Tw-.05,Tw+.62,2.4,-2.4)); tile=mat("tile",(250,252,255),.22,wipe=(Tw,Tw+.66,2.4,-2.4)); grout=mat("grout",(176,196,216),.8,wipe=(Tw,Tw+.66,2.4,-2.4))
    fl=[mat("fl0",(240,244,250),.16,wipe=(Tf,Tf+.62,2.5,-2.5)),mat("fl1",(128,178,228),.16,wipe=(Tf,Tf+.62,2.5,-2.5))]
    cab=mat("cab",(34,84,176),.3,wipe=(Tc,Tc+.42,2.2,-1.1)); inn=mat("inn",(252,240,214),.5,wipe=(To+.12,To+.5,2.1,.7)); gold=mat("gold",GOLD,.25,.6); top=mat("top",(250,250,252),.12,wipe=(Tc+.05,Tc+.5,2.2,-1.1))
    # room
    box((0,.06,1.42),(4.3,.12,2.84),wall,.01); box((2.15,-1.1,1.42),(.12,2.44,2.84),wall,.01); box((-2.15,-1.1,1.42),(.12,2.44,2.84),wall,.01); box((0,-1.1,-.1),(4.42,2.56,.14),mat("slab",NAVY,.4),.03)
    box((0,-.005,1.27),(4.2,.02,.70),grout,0)
    for i in range(14):
        for j in range(2): box((-1.95+i*.3,-.02,1.1+j*.335),(.285,.02,.32),tile,.008,seg=2)
    for i in range(9):
        for j in range(5): box((-1.88+i*.47,-.2-j*.47,-.012),(.455,.455,.05),fl[(i+j)%2],.01,seg=2)
    # base + upper cabinets
    def door(cx,z,wd,h,y,hinge,op,lower):
        e=empty((cx+hinge*wd/2,y,z)); d=box((-hinge*wd/2,0,0),(wd-.02,.04,h-.02),cab,.014,e); box((-hinge*wd/2,-.024,0),(wd-.13,.012,h-.13),cab,.006,e); cyl((-hinge*(wd-.07),-.05,(.22 if lower else -.22)*h/.7),.012,.13,gold,par=e)
        if op:
            for s,v in((To,0),(To+.3,hinge*1.9),(To+.72,hinge*1.85),(To+1.0,0)): key(e,"rotation_euler",s,v,2)
    def cabin(x0,x1,z0,z1,d,op,lower,shelf=1):
        cx,wd=(x0+x1)/2,x1-x0; h=z1-z0; cz=(z0+z1)/2
        box((cx,-.02,cz),(wd,.03,h),inn,0); [box((x,-d/2,cz),(.03,d,h),cab,.005) for x in(x0+.015,x1-.015)]; [box((cx,-d/2,z),(wd,d,.03),cab,.005) for z in(z0+.015,z1-.015)]
        box((cx,-d/2,cz),(wd-.06,d-.06,.02),inn,.004); n=max(1,round(wd/.5)); q=wd/n
        for i in range(n): door(x0+q*(i+.5),cz,q,h,-d-.02,(1 if i%2 else -1) if n>1 else 1,op,lower)
        if op:
            for i in range(4): cyl((x0+.16+i*(wd-.3)/3,-.18,z0+.03+.075),.055,.13,[gold,mat("mug",(230,60,60),.3),mat("mug2",WHITE,.3)][i%3]); cyl((x0+.2+i*(wd-.36)/3,-.18,cz+.06),.075,.05*(1+i%2),mat("mug2",WHITE,.3))
    cabin(.98,2.06,.1,.86,.58,1,1); cabin(.0,.96,.1,.86,.58,0,1); cabin(1.0,2.06,1.72,2.46,.34,1,0)
    box((1.03,-.3,.9),(2.1,.64,.06),top,.015); box((.0+1.03,-.24,.05),(2.06,.5,.1),mat("kick",(20,30,60),.6),0)
    # sink + tap + window
    sink=mat("sink",(190,200,212),.2,.8,wipe=(Tn-.05,Tn+.3,1,0)); box((.48,-.3,.925),(.52,.36,.02),sink,.008); box((.48,-.3,.93),(.44,.28,.02),mat("sk2",(96,110,126),.25,.7),.006)
    cyl((.48,-.09,1.04),.016,.24,sink); cyl((.48,-.16,1.16),.014,.15,sink,(math.pi/2,0,0))
    W=empty((.48,-.01,1.95)); fr=mat("frame",WHITE,.3,wipe=(Tn,Tn+.35,1.1,-.1)); box((0,0,0),(.94,.08,.94),fr,.02,W)
    sky=mat("glass",(140,206,255),.08,wipe=(Tn,Tn+.38,1.1,-.1),emit=.0); [box((i*.215,-.035,j*.215),(.39,.03,.39),sky,.01,W) for i in(-1,1) for j in(-1,1)]; bounce(W,Tn+.05)
    # stove + hood
    stv=mat("stove",(228,232,238),.25,.35,wipe=(Tg,Tg+.34,.1,-1.1)); blk=mat("blk",(26,30,40),.25,wipe=(Tg,Tg+.34,.1,-1.1)); S=empty((-.5,-.31,.45)); box((0,0,0),(.9,.6,.9),stv,.02,S); box((0,-.305,-.06),(.74,.02,.5),blk,.02,S); box((0,-.34,.235),(.7,.03,.03),gold,.012,S); [cyl((-.3+i*.15,-.31,.36),.032,.04,gold,(math.pi/2,0,0),S) for i in range(5)]; box((0,0,.46),(.86,.56,.03),blk,.01,S)
    fm=mat("flame",(60,150,255),.5,emit=6)
    for i in(-1,1):
        for j in(-1,1): cyl((i*.2,j*.13,.49),.085,.03,mat("burn",(70,76,90),.4,.6),par=S); q=cyl((i*.2,j*.13,.515),.07,.05,fm,par=S,r2=.03); [key(q,"scale",s,v,2) for s,v in((Tg+.2,0.01),(Tg+.36,1.5),(Tg+.5,1))]; [key(q,"scale",s,v,0) or key(q,"scale",s,v,1) for s,v in((Tg+.2,0.01),(Tg+.36,1.1),(Tg+.5,1))]
    bounce(S,Tg+.05,1.05)
    hd=mat("hood",(214,222,232),.18,.75,wipe=(Th,Th+.34,.1,-1.1)); H=empty((-.5,-.02,1.9)); bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=.62,radius2=.2,depth=.34,location=(0,-.27,.02),rotation=(0,0,math.pi/4)); o=bpy.context.object; o.scale=(1,1,1); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True); o.data.materials.append(hd); o.parent=H; o.scale=(1,.62,1); box((0,-.27,-.18),(.9,.56,.07),hd,.015,H); box((0,-.2,.52),(.28,.26,.72),hd,.01,H); box((0,-.555,-.18),(.3,.01,.03),gold,.004,H); bounce(H,Th+.05,1.06)
    # fridge
    fg=mat("fridge",(236,242,250),.16,.15,wipe=(Tr,Tr+.4,-.9,-2.1)); R=empty((-1.5,-.34,.98)); box((0,0,0),(.92,.66,1.94),fg,.05,R); box((0,-.345,.46),(.88,.05,.94),fg,.04,R); box((0,-.345,-.5),(.88,.05,.92),fg,.04,R); [cyl((.34,-.39,z),.016,.42,gold,par=R) for z in(.3,-.28)]; bounce(R,Tr+.05,1.05)
    # camera
    for s,tx,tz,d in((0,0,1.5,16.4),(2.3,.03,1.46,15.0),(3.3,.1,1.42,14.4),(4.2,1.4,1.32,7.2),(5.3,1.32,1.34,7.0),(5.75,.5,1.62,6.3),(6.1,.42,1.65,6.2),(6.42,-.5,1.78,6.1),(6.66,-.5,1.72,6.0),(6.96,-.52,1.02,6.0),(7.15,-.56,1.05,6.1),(7.5,-1.38,1.15,7.0),(8.2,-1.42,1.15,6.8)):
        for i,v in enumerate((tx,-.3,tz)): key(tgt,"location",s,v,i)
        for i,v in enumerate((tx*.55+.9,-d,tz+d*.16)): key(cam,"location",s,v,i)
else:
    sun((math.radians(42),0,math.radians(-38)),3.3,.2); cam.data.lens=55
    wl=mat("w",(244,247,252),.5); wd=mat("wood",(226,186,132),.4); nv=mat("nv",NAVY,.45); gd=mat("gd",GOLD,.4); wh=mat("wh",WHITE,.4); gr=mat("gr",(206,214,226),.5); bl=mat("bl",(96,178,240),.3); cr=mat("cr",(240,226,200),.6); gn=mat("gn",(70,160,90),.7)
    def room(x0,x1,y0,y1,t,fl,fn):
        e=empty(((x0+x1)/2,(y0+y1)/2,0)); W,D=x1-x0,y1-y0; box((0,0,-.06),(W-.03,D-.03,.12),nv,.03,e); box((0,0,.01),(W-.16,D-.16,.04),fl,.01,e); h=.72
        for c,s in(((0,D/2-.05,h/2),(W-.04,.09,h)),((-W/2+.05,0,h/2),(.09,D-.04,h)),((W/2-.05,0,h/2),(.09,D-.04,h)),((-W*.31,-D/2+.05,.16),(W*.36,.09,.32)),((W*.31,-D/2+.05,.16),(W*.36,.09,.32))): box(c,s,wl,.02,e)
        fn(e,W,D)
        for dt,z,sx in((-.34,5,0.001),(-.33,5,.6),(0,0,1.0),(.07,0,1.05),(.16,.12,.99),(.26,0,1)): key(e,"location",t+dt,z,2); e.scale=(sx,)*3; e.keyframe_insert("scale",frame=f(t+dt))
    def bed(col,side=0):
        def g(e,W,D):
            box((0,.12,.16),(1.06,1.36,.2),wd,.03,e); box((0,.12,.32),(1.0,1.3,.18),wh,.07,e); box((0,-.1,.36),(1.04,.9,.17),col,.07,e); [box((i*.25,.6,.45),(.42,.26,.13),wh,.06,e) for i in(-1,1)]; box((0,.82,.42),(1.14,.08,.7),col,.04,e); [box((i*.74,.62,.18),(.26,.28,.32),wd,.03,e) for i in(-1,1)]; [cyl((i*.74,.62,.46),.1,.16,gd,par=e,r2=.06) for i in(-1,1)]
        return g
    def hall(e,W,D):
        box((0,-.1,.04),(2.3,1.2,.03),mat("rug",(214,70,70),.8),.01,e); box((0,-.1,.05),(2.0,.95,.03),cr,.01,e); box((0,.62,.2),(2.7,.5,.3),bl,.07,e); box((0,.82,.42),(2.7,.16,.46),bl,.06,e); [box((i*1.42,.55,.3),(.18,.62,.4),bl,.06,e) for i in(-1,1)]; [box((i*.55,.68,.46),(.34,.14,.3),gd if i else wh,.06,e) for i in(-2,0,2)]; box((0,-.12,.2),(.9,.45,.05),wd,.02,e); [cyl((i*.36,-.12+j*.15,.11),.02,.18,wd,par=e) for i in(-1,1) for j in(-1,1)]; cyl((W/2-.35,-.5,.16),.14,.24,wh,par=e,r2=.17); cyl((W/2-.35,-.5,.5),.26,.5,gn,par=e,r2=.02); box((-W/2+.3,-.2,.3),(.16,1.0,.06),wd,.02,e); box((-W/2+.2,-.2,.58),(.05,.9,.5),mat("tv",(22,26,38),.15),.02,e)
    def kit(e,W,D):
        box((0,D/2-.3,.24),(W-.26,.4,.44),nv,.02,e); box((0,D/2-.3,.48),(W-.24,.44,.05),wh,.01,e); [cyl((-.22+i*.2,D/2-.3,.52),.07,.02,mat("tv",(22,26,38),.15),par=e) for i in(0,1)]; box((W/2-.3,D/2-.32,.6),(.34,.4,1.1),gr,.04,e); box((-W/2+.3,-.2,.24),(.36,.7,.44),gd,.02,e)
    def bath(e,W,D):
        box((-.15,.2,.18),(.56,1.0,.32),wh,.12,e); box((-.15,.2,.33),(.4,.82,.04),bl,.1,e); cyl((.36,-.2,.16),.14,.28,wh,par=e,r2=.17); box((.36,.05,.34),(.32,.14,.36),wh,.04,e)
    room(-2,2,0,1.9,.55,wd,hall); room(-2,-.67,-1.9,0,.75,cr,kit); room(-.67,.67,-1.9,0,.9,bl,bath); room(.67,2,-1.9,0,1.05,bl,bath)
    room(-2,0,1.9,4.0,1.34,wd,bed(nv)); room(0,2,1.9,4.0,1.5,wd,bed(gd))
    R=mat("rd",(222,48,56),.5); T=mat("tl",(40,178,170),.5); room(-2,0,4.0,6.1,4.42,wd,bed(R)); room(0,2,4.0,6.1,5.05,wd,bed(T)); room(-1,1,6.1,8.2,5.78,wd,bed(mat("sk",BLUE,.4)))
    for s,ty,d,az in((0,.9,15.5,.30),(1.6,1.0,14.6,.2),(3.6,1.05,13.6,.06),(4.5,2.1,16.6,-.02),(5.2,2.2,17.2,-.08),(5.9,3.1,20.6,-.14),(6.8,3.15,20.2,-.2)):
        for i,v in enumerate((0,ty,0)): key(tgt,"location",s,v,i)
        for i,v in enumerate((math.sin(az)*d*.62,ty-math.cos(az)*d*.62,d*.78)): key(cam,"location",s,v,i)
os.makedirs(OUT,exist_ok=True)
for i in (FR or range(F0,F1+1)):
    p=f"{OUT}/{i:04d}.png"
    if os.path.exists(p) and not FR: continue
    sc.frame_set(i); sc.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
