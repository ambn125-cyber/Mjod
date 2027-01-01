# blender -b -P brush.py -- SHOT out_dir start end  (env PCT, SPP)
import bpy, sys, math, os, random
from mathutils import Vector, Euler
a=sys.argv[sys.argv.index("--")+1:]; SHOT,OUT=a[0],a[1]; F0,F1=int(a[2]),int(a[3]); STEP=int(a[4]) if len(a)>4 else 1
HERE=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine="CYCLES"; sc.cycles.device="CPU"; sc.cycles.samples=int(os.environ.get("SPP","40")); sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=0.05
sc.cycles.use_denoising=True; sc.cycles.denoising_prefilter="FAST"; sc.cycles.denoising_quality="BALANCED"; sc.cycles.denoiser="OPENIMAGEDENOISE"; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=4; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False
sc.render.use_persistent_data=True; sc.render.threads_mode="FIXED"; sc.render.threads=int(os.environ.get("TH","4"))
sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.resolution_percentage=int(os.environ.get("PCT","67"))
sc.render.fps=30; sc.render.image_settings.file_format="PNG"; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"
sc.view_settings.exposure=.5; sc.render.film_transparent=True; sc.render.image_settings.color_mode="RGBA"; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=0.45
L=lambda c:tuple((x/255)**2.2 for x in c)
def mat(n,rgb,rough=.3,metal=0,emit=None,es=0,coat=0,sss=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*L(rgb),1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.06
    if sss: b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=(.5,.45,.4)
    if emit: b.inputs["Emission Color"].default_value=(*L(emit),1); b.inputs["Emission Strength"].default_value=es
    return m
BODY=mat("body",(40,41,49),.36,.5); ROSE=mat("rose",(150,118,120),.3,.95); GLOSS=mat("gloss",(12,12,16),.12,0,coat=.6); STEEL=mat("steel",(205,205,210),.2,1)
WHITE=mat("bw",(238,244,250),.45); CYAN=mat("bc",(40,168,236),.45); BLUE=mat("bb",(28,88,214),.45)
CHROME=mat("chrome",(225,225,232),.16,1); LED=mat("led",(74,20,24),.25,0,(255,0,4),0); PWR=mat("pwr",(225,225,232),.16,1,(235,244,255),0)
TOOTH=mat("tooth",(250,251,254),.16,0,(225,236,255),.16,coat=.9); PASTE=mat("paste",(120,232,222),.18,0,coat=.7); PASTEW=mat("pastew",(250,252,255),.18,0,coat=.7)
def link(o,m,par=None):
    o.data.materials.append(m)
    if par: o.parent=par
    return o
def smooth(o,lv=0):
    for p in o.data.polygons: p.use_smooth=True
    if lv: s=o.modifiers.new("s","SUBSURF"); s.levels=s.render_levels=lv
def lathe(name,prof,m,par,n=72,xs=1,ys=1):
    v=[];f=[]
    for r,z in prof:
        for i in range(n): t=2*math.pi*i/n; v.append((r*math.cos(t)*xs,r*math.sin(t)*ys,z))
    for k in range(len(prof)-1):
        for i in range(n): j=(i+1)%n; f.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    f.append(tuple(range(n-1,-1,-1))); q=(len(prof)-1)*n; f.append(tuple(range(q,q+n)))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); link(o,m,par); smooth(o)
    return o
def empty(n,par=None):
    o=bpy.data.objects.new(n,None); sc.collection.objects.link(o); o.parent=par; return o
def text(body,size,loc,par,rgb=(190,192,200),font="Tajawal-Bold.ttf",es=.0):
    c=bpy.data.curves.new("t","FONT"); c.body=body; c.size=size; c.align_x="CENTER"; c.align_y="CENTER"; c.font=bpy.data.fonts.load(FONT,check_existing=True)
    o=bpy.data.objects.new("t",c); sc.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=loc; o.parent=par; c.materials.append(mat("tx",rgb,.5)); 
    return o
FONT=os.environ.get("LATF","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
def rc(r,z0,z1,b=.07,k=5):  # rounded cylinder profile
    p=[(r-b+b*math.sin(t),z0+b-b*math.cos(t)) for t in [i*math.pi/2/k for i in range(k+1)]]
    return p+[(r-b+b*math.cos(t),z1-b+b*math.sin(t)) for t in [i*math.pi/2/k for i in range(k+1)]]
def wrap(o,r):   # bend flat thing on the front (-Y) of the cylinder
    me=o.data if o.type=="MESH" else None
    if me is None:
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); M=o.matrix_local.copy(); mt=o.data.materials[0]; p=o.parent
        bpy.data.objects.remove(o); o=bpy.data.objects.new("tx",me); sc.collection.objects.link(o); me.transform(M); o.parent=p
        if not me.materials: me.materials.append(mt)
    for v in me.vertices:
        x=v.co.x; d=-v.co.y-r; t=x/r; v.co.x=(r+d)*math.sin(t); v.co.y=-(r+d)*math.cos(t)
    return o
def handle(par):
    R=1.0
    lathe("body",rc(R,0,11.3,.09),BODY,par,96); lathe("led",[(R*.985,11.28),(R*.992,11.30),(R*.992,11.46),(R*.985,11.48)],LED,par,96)
    lathe("collar",rc(R*1.0,11.46,13.1,.1),ROSE,par,96); lathe("shaft",rc(.17,13,14.6,.04),STEEL,par,24)
    # power ring
    bpy.ops.mesh.primitive_torus_add(major_radius=.42,minor_radius=.035,major_segments=72,minor_segments=10,rotation=(math.pi/2,0,0),location=(0,-1.0,10.1)); o=bpy.context.object
    bpy.ops.object.transform_apply(rotation=True,location=True); link(o,PWR,par); smooth(o); wrap(o,1.0)
    for i,t in enumerate(["White","Clean","Sensitive","Polish","Massage","Charge"]):
        z=7.6-i*.82; wrap(text(t,.27,(0,-1.004,z),par,(150,152,160)),1.0)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.035,location=(0,-.99,z+.36)); d=bpy.context.object; link(d,mat("dot",(40,40,44),.4),par)
    w=text("Fairywill",.46,(0,-1.004,1.35),par,(236,238,244)); 
    c=w.data; c.font=bpy.data.fonts.load(os.environ.get("LOGF",FONT),check_existing=True); wrap(w,1.0)
def head(par,bend=True):
    """neck + plate + bristles, z=0 at the bottom of the neck, bristles to -Y"""
    lathe("neck",[(.60,0),(.66,.05),(.66,.16),(.60,.24),(.50,1.0),(.40,2.0),(.32,3.1),(.285,4.2),(.29,4.7),(.33,5.0),(.30,5.25),(.1,5.4)],GLOSS,par,48)
    me=lathe("plate",[(0.02,-.17),(.86,-.17),(.98,-.1),(1,0),(.98,.1),(.86,.17),(0.02,.17)],GLOSS,par,64)
    for v in me.data.vertices:
        x,y,z=v.co; v.co=(x*.60,z-.02,y*1.42+5.95)
    random.seed(4); V=[];F=[];MI=[];base=[]
    rows=[(-1.12,2,0),(-.84,3,0),(-.5,4,1),(-.17,4,2),(.17,4,2),(.5,4,1),(.84,3,0),(1.12,2,0)]
    for zc,n,mi in rows:
        for k in range(n):
            xc=(k-(n-1)/2)*.265; ln=1.12 if mi==0 else 1.0
            mm=mi if not(mi==1 and k in(1,2)) else 0
            for h in range(44):
                r=.112*math.sqrt(random.random()); t=random.random()*6.283; x=xc+r*math.cos(t); z=5.95+zc+r*1.15*math.sin(t); rr=.017; l=ln*random.uniform(.985,1.01)
                i0=len(V)
                for s in range(5):
                    f=s/4
                    for q in range(4): u=q*math.pi/2; V.append((x+rr*math.cos(u),-.1-l*f,z+rr*math.sin(u))); base.append((f,x,z-5.95))
                for s in range(4):
                    for q in range(4): j=(q+1)%4; F.append((i0+s*4+q,i0+s*4+j,i0+s*4+4+j,i0+s*4+4+q)); MI.append(mm)
                F.append(tuple(i0+16+q for q in range(4))); MI.append(mm)
    me=bpy.data.meshes.new("br"); me.from_pydata(V,[],F); o=bpy.data.objects.new("br",me); sc.collection.objects.link(o); o.parent=par
    for m in (WHITE,CYAN,BLUE): me.materials.append(m)
    for p,m in zip(me.polygons,MI): p.material_index=m
    o.shape_key_add(name="b"); k=o.shape_key_add(name="press")
    for i,(f,x,z) in enumerate(base):
        c=V[i]; s=1 if z>=0 else -1; am=(.28+.35*abs(z)/1.2)
        k.data[i].co=(c[0]+x*.9*f*f, c[1]+.42*f*f, c[2]+s*am*f*f)
    return o,k
def tooth(par):
    obs=[]
    def sph(loc,sca,n=2.0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32); o=bpy.context.object
        for v in o.data.vertices:
            x,y,z=v.co; d=(abs(x)**n+abs(y)**n+abs(z)**n)**(1/n) or 1; v.co=(x/d*sca[0]+loc[0],y/d*sca[1]+loc[1],z/d*sca[2]+loc[2])
        obs.append(o)
    sph((0,0,1.2),(2.35,1.85,1.85),3.0)
    for x in(-1.15,1.15):
        for y in(-.8,.8): sph((x,y,2.55),(1.0,.85,.85))
    for x in(-1,1):
        for i in range(26):
            t=i/25; r=1.16*(1-t)**.62*.9+.3; sph((x*(1.12+.32*math.sin(t*2.6)),0,.2-t*3.2),(r,r*1.02,r*.95))
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object
    m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=.06; s=o.modifiers.new("sm","SMOOTH"); s.factor=.6; s.iterations=40
    bpy.ops.object.modifier_apply(modifier="r"); bpy.ops.object.modifier_apply(modifier="sm"); smooth(o); link(o,TOOTH,par); return o
def key(o,path,f,val,ip="BEZIER",idx=-1):
    setattr(o,path,val) if not path.startswith("[") else None
    o.keyframe_insert(path,frame=f,index=idx)
    for fc in o.animation_data.action.fcurves:
        if fc.data_path==path:
            for kp in fc.keyframe_points:
                if abs(kp.co.x-f)<.01: kp.interpolation=ip
def emi(m,f,v):
    s=m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; s.default_value=v; s.keyframe_insert("default_value",frame=f)
# ---- stage
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes["Background"]
# camera sees a radial blue gradient, lights see soft blue
lp=nt.nodes.new("ShaderNodeLightPath"); mx=nt.nodes.new("ShaderNodeMixShader"); bg2=nt.nodes.new("ShaderNodeBackground"); tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); gr=nt.nodes.new("ShaderNodeTexGradient"); rp=nt.nodes.new("ShaderNodeValToRGB")
mp.inputs["Location"].default_value=(-.5,-.55,0); mp2=nt.nodes.new("ShaderNodeVectorMath"); mp2.operation="MULTIPLY"; mp2.inputs[1].default_value=(1.5,1.5,0)
gr.gradient_type="SPHERICAL"; rp.color_ramp.elements[0].color=(*L((10,34,120)),1); rp.color_ramp.elements[1].color=(*L((92,158,255)),1); rp.color_ramp.elements[0].position=.02; rp.color_ramp.elements[1].position=.95
e=rp.color_ramp.elements.new(.45); e.color=(*L((38,92,232)),1)
k=nt.links.new; k(tc.outputs["Window"],mp.inputs["Vector"]); k(mp.outputs[0],mp2.inputs[0]); k(mp2.outputs[0],gr.inputs[0]); k(gr.outputs["Fac"],rp.inputs[0])
redmix=nt.nodes.new("ShaderNodeMixRGB"); redmix.inputs[0].default_value=0; rr=nt.nodes.new("ShaderNodeValToRGB"); rr.color_ramp.elements[0].color=(*L((70,6,30)),1); rr.color_ramp.elements[1].color=(*L((255,70,80)),1)
k(gr.outputs["Fac"],rr.inputs[0]); k(rp.outputs[0],redmix.inputs[1]); k(rr.outputs[0],redmix.inputs[2]); k(redmix.outputs[0],bg2.inputs[0])
bg.inputs[0].default_value=(*L((120,160,255)),1); bg.inputs[1].default_value=.35
k(lp.outputs["Is Camera Ray"],mx.inputs[0]); k(bg.outputs[0],mx.inputs[1]); k(bg2.outputs[0],mx.inputs[2]); k(mx.outputs[0],nt.nodes["World Output"].inputs[0])
def red(f,v): s=redmix.inputs[0]; s.default_value=v; s.keyframe_insert("default_value",frame=f)
def area(loc,tgt,size,en,col=(1,1,1),sy=None):
    d=bpy.data.lights.new("a","AREA"); d.energy=en; d.size=size; d.color=col
    if sy: d.shape="RECTANGLE"; d.size_y=sy
    o=bpy.data.objects.new("a",d); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); o.visible_camera=False; return o
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=70; cam.data.sensor_fit="VERTICAL"; cam.data.sensor_height=36
def look(f,loc,tgt,ip="BEZIER",roll=0):
    q=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); q.rotate_axis("Z",math.radians(roll))
    key(cam,"location",f,Vector(loc),ip); key(cam,"rotation_euler",f,q,ip)
def rig(c,s=1):
    x,y,z=c
    area((x-9*s,y-4*s,z+2*s),c,2.2*s,900*s*s,(1,1,1),16*s); area((x+9*s,y-1*s,z+1*s),c,1.6*s,1100*s*s,(.75,.88,1),16*s)
    area((x+1*s,y-13*s,z+9*s),c,7*s,800*s*s); area((x,y+8*s,z+9*s),c,6*s,900*s*s,(.6,.8,1))
P=empty("P"); H=empty("H",P); 
exec(open(os.path.join(HERE,"shots.py")).read())
sc.frame_start,sc.frame_end,sc.frame_step=F0,F1,STEP; sc.render.filepath=OUT+"/"; os.makedirs(OUT,exist_ok=True)
sc.render.use_overwrite=False; bpy.ops.render.render(animation=True)
