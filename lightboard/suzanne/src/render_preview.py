"""3 つの段を組み、写し preview/suzanne-<段>-front.png・-oblique.png を Cycles で描く（CPU の割り当ての内だけ。名に render を入れてある）。

上限: 1280×720（1920×1080 の内）・Cycles の samples 64・denoise・-t 4・GPU（Metal）。
床・光・空・カメラは写しだけの物で、.glb には入らない（.glb は export_glb.py が別に書く）。
animated は frame 13（0.5 秒: 45° 回り・頷きの下の極み）と frame 37（1.5 秒: 135° 回り・頷きの上の極み）で描く。
流し方:
  roster heavy run -- /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 -t 4 --python src/render_preview.py -- --cycles-device METAL
"""
import json
import math
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import suzanne  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "preview")
os.makedirs(OUT, exist_ok=True)

VIEWS = {
    "front": (0.0, -4.4, 0.15),
    "oblique": (2.9, -3.3, 1.5),
}
FRAMES = {"animated": {"front": 13, "oblique": 37}}


def stage_set(scene):
    zs = [v.co.z for v in bpy.data.objects["Suzanne"].data.vertices]
    zmin = min(zs)
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, zmin - 0.35))
    floor = bpy.context.active_object
    fm = bpy.data.materials.new("Floor")
    fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.78, 0.80, 0.84, 1)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    floor.data.materials.append(fm)

    target = bpy.data.objects.new("Target", None)
    scene.collection.objects.link(target)
    target.location = (0, 0, 0)

    # 光: 主の面光・返しの面光・弱い太陽。空は上が明るく下が暗い色の傾き（自作の node）。
    for name, loc, energy, size in (("Key", (-2.5, -3.0, 3.0), 600, 2.0), ("Rim", (3.0, 2.5, 2.5), 300, 1.5)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = loc
        c = lo.constraints.new("TRACK_TO")
        c.target = target
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy = 1.5
    so = bpy.data.objects.new("Sun", sd)
    scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(40), 0, math.radians(30))

    world = bpy.data.worlds.new("Sky")
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value = -0.3
    mr.inputs["From Max"].default_value = 0.8
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    mix.inputs["A"].default_value = (0.20, 0.22, 0.26, 1)
    mix.inputs["B"].default_value = (0.75, 0.85, 1.00, 1)
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.8
    scene.world = world

    cd = bpy.data.cameras.new("Camera")
    cd.lens = 50
    cam = bpy.data.objects.new("Camera", cd)
    scene.collection.objects.link(cam)
    c = cam.constraints.new("TRACK_TO")
    c.target = target
    scene.camera = cam
    return cam


def render_settings(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    return [d.name for d in prefs.devices if d.use]


for stage in ("shape", "material", "animated"):
    parts = suzanne.build(stage)
    scene = parts["scene"]
    cam = stage_set(scene)
    devices = render_settings(scene)
    for view, loc in VIEWS.items():
        frame = FRAMES.get(stage, {}).get(view, 1)
        scene.frame_set(frame)
        cam.location = loc
        path = os.path.join(OUT, f"suzanne-{stage}-{view}.png")
        scene.render.filepath = path
        began = time.time()
        bpy.ops.render.render(write_still=True)
        print("RENDER " + json.dumps({
            "file": path, "bytes": os.path.getsize(path), "frame": frame,
            "seconds": round(time.time() - began, 1), "samples": scene.cycles.samples,
            "size": [scene.render.resolution_x, scene.render.resolution_y],
            "threads": scene.render.threads, "devices": devices,
        }, ensure_ascii=False))
