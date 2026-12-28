# blender -b -P price3d.py -- out_dir logo.png "9.99" [frames]
import bpy, sys, math
a = sys.argv[sys.argv.index("--")+1:]
OUT, LOGO, TXT = a[0], a[1], a[2]; NF = int(a[3]) if len(a) > 3 else 90
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
ENG = __import__("os").environ.get("ENG", "CYCLES"); sc.render.engine = ENG
if ENG == "CYCLES": sc.cycles.device = "CPU"; sc.cycles.samples = 12; sc.cycles.use_denoising = True
else: sc.eevee.taa_render_samples = 32
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 60
sc.render.fps = 30; sc.frame_start, sc.frame_end = 1, NF
sc.render.image_settings.file_format = "PNG"; sc.render.filepath = OUT + "/f_"
sc.view_settings.view_transform = "Standard"
def mat(name, rgb, rough=0.25, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m
def lin(c): return tuple(((x/255)**2.2) for x in c)
# world: deep red
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (*lin((120,10,18)), 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
# back wall with radial glow feel
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 6, 0), rotation=(math.pi/2, 0, 0))
bpy.context.object.data.materials.append(mat("wall", lin((140,16,26)), rough=0.8))
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -2.6))
bpy.context.object.data.materials.append(mat("floor", lin((110,12,20)), rough=0.35))
# price text
bpy.ops.object.text_add(location=(0, 0, -2.6)); t = bpy.context.object
t.data.body = TXT; t.data.align_x = "CENTER"; t.data.align_y = "BOTTOM"
t.data.extrude = 0.28; t.data.bevel_depth = 0.06; t.data.bevel_resolution = 4; t.data.size = 2.5
t.rotation_euler = (math.pi/2, 0, 0)
t.data.materials.append(mat("gold", lin((255,200,40)), rough=0.18, metal=0.55))
# logo card
img = bpy.data.images.load(LOGO); asp = img.size[1] / img.size[0]
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.3, 2.3), rotation=(math.pi/2, 0, 0)); L = bpy.context.object
L.scale = (3.2, 3.2*asp, 1)
lm = bpy.data.materials.new("logo"); lm.use_nodes = True; nt = lm.node_tree; b = nt.nodes["Principled BSDF"]
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img
nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
b.inputs["Roughness"].default_value = 0.4; L.data.materials.append(lm)
bpy.ops.object.modifier_add(type="SOLIDIFY"); L.modifiers[0].thickness = 0.08
# lights
bpy.ops.object.light_add(type="AREA", location=(0, -6, 7)); k = bpy.context.object; k.data.energy = 1600; k.data.size = 5; k.rotation_euler = (math.radians(45), 0, 0)
bpy.ops.object.light_add(type="AREA", location=(-6, -3, 1)); r = bpy.context.object; r.data.energy = 900; r.data.color = (1, .85, .6); r.rotation_euler = (0, math.radians(-70), 0)
bpy.ops.object.light_add(type="AREA", location=(6, 2, 3)); r = bpy.context.object; r.data.energy = 1200; r.data.color = (1, .4, .3); r.rotation_euler = (0, math.radians(70), 0)
# camera
bpy.ops.object.camera_add(location=(0, -17, 0.4), rotation=(math.radians(90), 0, 0)); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 50
# animation
def key(o, f, **kw):
    for k, v in kw.items(): setattr(o, k, v); o.keyframe_insert(k, frame=f)
key(t, 1, location=(0, 0, 9)); key(t, 1, rotation_euler=(math.pi/2, 0, math.radians(-35)))
key(t, 16, location=(0, 0, -2.6)); key(t, 21, location=(0, 0, -1.9)); key(t, 26, location=(0, 0, -2.6))
key(t, 30, rotation_euler=(math.pi/2, 0, 0)); key(t, NF, rotation_euler=(math.pi/2, 0, math.radians(8)))
key(L, 1, scale=(0.01, 0.01, 1)); key(L, 22, scale=(0.01, 0.01, 1)); key(L, 32, scale=(3.6, 3.6*asp, 1)); key(L, 38, scale=(3.2, 3.2*asp, 1))
key(L, 22, rotation_euler=(math.pi/2, 0, math.radians(180))); key(L, 36, rotation_euler=(math.pi/2, 0, 0)); key(L, NF, rotation_euler=(math.pi/2, 0, math.radians(-6)))
key(cam, 1, location=(0, -17, 0.4)); key(cam, NF, location=(0, -14.8, 0.7))
for o in (t, L, cam):
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.easing = "AUTO"
# bounce feel for the drop: make first segment ease-in
for fc in t.animation_data.action.fcurves:
    if fc.data_path == "location":
        fc.keyframe_points[0].interpolation = "QUAD"; fc.keyframe_points[0].easing = "EASE_IN"
import os
if os.environ.get("TRANSP"):
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("Plane") and o is not L:
            if abs(o.location.z + 2.6) < 0.01: o.is_shadow_catcher = True
            else: o.hide_render = True
if os.environ.get("NOLOGO"): L.hide_render = True
bpy.ops.render.render(animation=True)
