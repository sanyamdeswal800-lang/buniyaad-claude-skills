"""Blender 3D shot renderer for Buniyaad edits (runs INSIDE Blender, headless).
blender -b -P render3d.py -- --kind text --text "Rs 81" --out C:/vedit/3d/rs81 [--frames 60] [--color FFD23C] [--bg none|dark]
kinds: text (extruded word/number flies in + turns), stack (coin stack grows: --count 12),
       bars (3D bar chart: --values 90,81,76 --labels "Bazaar,Bid,Benchmark"), model (--model file.glb/.obj/.fbx, slow turntable)
Output: <out>/####.png (RGBA, 1080x1920) + <out>.mp4 preview on dark bg. Engine: use the PNG folder as an overlay."""
import bpy, sys, math, argparse, os, subprocess

a = argparse.ArgumentParser()
a.add_argument("--kind", default="text"); a.add_argument("--text", default="81")
a.add_argument("--count", type=int, default=12); a.add_argument("--values", default="90,81,76")
a.add_argument("--labels", default=""); a.add_argument("--model", default="")
a.add_argument("--out", required=True); a.add_argument("--frames", type=int, default=60)
a.add_argument("--color", default="FFD23C"); a.add_argument("--bg", default="none")
a.add_argument("--font", default=r"C:\Windows\Fonts\seguibl.ttf"); a.add_argument("--samples", type=int, default=32)
A = a.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = 1080, 1920, 30
sc.frame_start, sc.frame_end = 1, A.frames
sc.render.film_transparent = A.bg == "none"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
try:
    sc.eevee.taa_render_samples = A.samples
except Exception:
    pass
sc.view_settings.view_transform = "AgX" if "AgX" in [v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items] else "Filmic"

world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.022, 0.025, 1); world.node_tree.nodes["Background"].inputs[1].default_value = 0.6


def hexcol(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (1,)


def mat(name, col, metal=0.9, rough=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = col; p.inputs["Metallic"].default_value = metal; p.inputs["Roughness"].default_value = rough
    return m


def key(obj, path, frame, value, idx=None):
    setattr(obj, path, value) if idx is None else getattr(obj, path).__setitem__(idx, value)
    obj.keyframe_insert(path, frame=frame, index=-1 if idx is None else idx)


def light(name, loc, energy, size=4, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA"); d.energy, d.size, d.color = energy, size, col
    o = bpy.data.objects.new(name, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (0, 0, 0); c = o.constraints.new("TRACK_TO"); c.target = target; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"


target = bpy.data.objects.new("T", None); sc.collection.objects.link(target)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; cam.location = (0, -14, 1.2)
tc = cam.constraints.new("TRACK_TO"); tc.target = target; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
light("Key", (-5, -6, 6), 900); light("Rim", (6, 5, 4), 1400, 3, (1, 0.85, 0.6)); light("Fill", (5, -7, -1), 250)
gold = mat("Gold", hexcol(A.color)); F = A.frames

if A.kind == "text":
    bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = A.text
    try:
        t.data.font = bpy.data.fonts.load(A.font)
    except Exception:
        pass
    t.data.align_x, t.data.align_y = "CENTER", "CENTER"; t.data.extrude, t.data.bevel_depth, t.data.size = 0.3, 0.05, 3.8
    t.rotation_euler = (math.radians(90), 0, 0); t.data.materials.append(gold)
    key(t, "location", 1, (0, 6, -1)); key(t, "location", int(F * 0.35), (0, 0, 0))
    key(t, "rotation_euler", 1, math.radians(90 - 50), 0); key(t, "rotation_euler", int(F * 0.35), math.radians(90), 0)
    key(t, "rotation_euler", 1, math.radians(-35), 2); key(t, "rotation_euler", F, math.radians(12), 2)
elif A.kind == "stack":
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.4, depth=0.22); coin = bpy.context.object; coin.data.materials.append(gold)
    bev = coin.modifiers.new("b", "BEVEL"); bev.width, bev.segments = 0.03, 3
    step = max(1, int(F * 0.7 / A.count))
    for i in range(A.count):
        c = coin if i == 0 else coin.copy(); c.data = coin.data
        if i: sc.collection.objects.link(c)
        z = -2.5 + i * 0.24; f0 = 1 + i * step
        key(c, "location", 1, (0.05 * math.sin(i), 0, 9)); key(c, "location", f0, (0.05 * math.sin(i), 0, 9)); key(c, "location", f0 + 6, (0.05 * math.sin(i * 1.7), 0.04 * math.cos(i), z))
        key(c, "rotation_euler", f0, math.radians(30), 0); key(c, "rotation_euler", f0 + 6, 0.0, 0)
    target.location = (0, 0, -1)
elif A.kind == "bars":
    vals = [float(v) for v in A.values.split(",")]; labs = A.labels.split(",") if A.labels else [""] * len(vals)
    cols = [hexcol("8C9199"), hexcol(A.color), hexcol("FF5D58"), hexcol("4FC3F7")]
    n = len(vals); mx = max(vals)
    for i, v in enumerate(vals):
        x = (i - (n - 1) / 2) * 2.4; h = 6 * v / mx
        bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.object; b.data.materials.append(mat("b%d" % i, cols[i % 4], 0.3, 0.35))
        bpy.ops.object.transform_apply(); b.location = (x, 0, -3); b.scale = (1.6, 1.6, 0.01)
        b.data.vertices.foreach_set("co", [c for vtx in b.data.vertices for c in (vtx.co.x, vtx.co.y, vtx.co.z + 0.5)])
        f0 = 1 + i * int(F * 0.15)
        key(b, "scale", f0, 0.01, 2); key(b, "scale", f0 + int(F * 0.3), h, 2)
        for txt, z, sz in ((("%g" % v), -3 + h + 0.6, 0.9), (labs[i] if i < len(labs) else "", -3.9, 0.5)):
            if not txt:
                continue
            bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = txt; t.data.align_x = "CENTER"; t.data.size = sz; t.data.extrude = 0.05
            try:
                t.data.font = bpy.data.fonts.load(A.font)
            except Exception:
                pass
            t.rotation_euler = (math.radians(90), 0, 0); t.location = (x, -0.9, z); t.data.materials.append(mat("w", (0.95, 0.95, 0.95, 1), 0, 0.5))
    target.location = (0, 0, -0.5); cam.location = (1.6, -21, 2.5); cam.keyframe_insert("location", frame=1); cam.location = (-1.6, -20, 1.8); cam.keyframe_insert("location", frame=F)
elif A.kind == "model":
    ext = os.path.splitext(A.model)[1].lower()
    {".glb": lambda: bpy.ops.import_scene.gltf(filepath=A.model), ".gltf": lambda: bpy.ops.import_scene.gltf(filepath=A.model),
     ".obj": lambda: bpy.ops.wm.obj_import(filepath=A.model), ".fbx": lambda: bpy.ops.import_scene.fbx(filepath=A.model),
     ".stl": lambda: bpy.ops.wm.stl_import(filepath=A.model)}[ext]()
    objs = [o for o in sc.objects if o.type == "MESH"]
    root = bpy.data.objects.new("Root", None); sc.collection.objects.link(root)
    import mathutils
    pts = [o.matrix_world @ mathutils.Vector(c) for o in objs for c in o.bound_box]
    lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
    s = 6 / max(hi - lo); ctr = (lo + hi) / 2
    for o in objs:
        if o.parent is None:
            o.parent = root
    root.scale = (s, s, s); root.location = -ctr * s
    key(root, "rotation_euler", 1, math.radians(-25), 2); key(root, "rotation_euler", F, math.radians(25), 2)

for o in sc.objects:  # smooth ease on every key
    if o.animation_data and o.animation_data.action:
        try:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"; kp.easing = "AUTO"
        except Exception:
            pass

os.makedirs(A.out, exist_ok=True)
sc.render.filepath = os.path.join(A.out, "")
bpy.ops.render.render(animation=True)
ff = os.environ.get("FFMPEG", "ffmpeg")
subprocess.run([ff, "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(A.out, "%04d.png"), "-f", "lavfi", "-i", "color=0x141718:s=1080x1920:r=30",
                "-filter_complex", "[1][0]overlay=shortest=1,format=yuv420p", "-c:v", "libx264", "-crf", "18", A.out.rstrip("/\\") + ".mp4"])
print("DONE", A.out)
