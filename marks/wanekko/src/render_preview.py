"""local-65: 輪ねこの案ごとの .blend を開き、正面と斜めの写しを Cycles で描く。最後に 3 案を並べた 1 枚も描く（自作）。
CPU の割り当ての内だけで流す（名に render を入れてある）。大きさ: 1 案は 1280×720・並べた物は 1280×512・samples 64・denoise・-t 4・GPU（Metal）。

流し方:
  roster heavy run -- /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 -t 4 --python src/render_preview.py -- [案…]
出す物: preview/wanekko-<案>-front.png・preview/wanekko-<案>-oblique.png・preview/wanekko-lineup.png
床・光・空の組み方は local-63 の render_mcp_preview.py（自作）に倣って書き直した。
"""
import json
import math
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "preview")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import wanekko_shapes as S  # noqa: E402

VIEWS = {"front": (0.0, -6.2, 0.0), "oblique": (3.6, -4.8, 1.9)}


def stage(scene, floor_z=-1.02, lineup=False):
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, floor_z))
    floor = bpy.context.active_object
    fm = bpy.data.materials.new("Floor")
    fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.43, 0.46, 1)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    floor.data.materials.append(fm)
    target = bpy.data.objects.new("Target", None)
    scene.collection.objects.link(target)
    for name, loc, energy, size in (("Key", (-3.0, -4.0, 3.5), 320, 3.0), ("Fill", (3.5, -3.0, 1.0), 110, 3.0),
                                    ("Rim", (2.0, 3.0, 3.0), 200, 2.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy * (2.2 if lineup else 1.0)
        ld.size = size * (2.0 if lineup else 1.0)
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = tuple(v * (1.8 if lineup else 1.0) for v in loc)
        lo.constraints.new("TRACK_TO").target = target
    world = bpy.data.worlds.new("Sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.93, 0.93, 0.95, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    scene.world = world
    cd = bpy.data.cameras.new("Camera")
    cd.lens = 50
    cam = bpy.data.objects.new("Camera", cd)
    scene.collection.objects.link(cam)
    cam.constraints.new("TRACK_TO").target = target
    scene.camera = cam
    return cam


def settings(scene, w, h):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Standard"   # 色を案の色のまま見せる
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    return [d.name for d in prefs.devices if d.use]


def shot(scene, path):
    scene.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("RENDER " + json.dumps({"file": os.path.relpath(path, ROOT), "bytes": os.path.getsize(path),
                                  "seconds": round(time.time() - t, 2)}))


def one(variant):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, f"wanekko-{variant}.blend"))
    scene = bpy.context.scene
    cam = stage(scene)
    devices = settings(scene, 1280, 720)
    print("DEVICES " + json.dumps(devices))
    for view, loc in VIEWS.items():
        cam.location = loc
        shot(scene, os.path.join(OUT, f"wanekko-{variant}-{view}.png"))


def lineup(variants):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for i, v in enumerate(variants):
        path = os.path.join(HERE, f"wanekko-{v}.blend")
        with bpy.data.libraries.load(path) as (src, dst):
            dst.objects = list(src.objects)
        for ob in dst.objects:
            scene.collection.objects.link(ob)
            if ob.parent is None:
                ob.location.x = (i - (len(variants) - 1) / 2) * 2.4
    cam = stage(scene, lineup=True)
    settings(scene, 1280, 512)
    cam.location = (0.0, -11.5, 0.6)
    shot(scene, os.path.join(OUT, "wanekko-lineup.png"))


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
chosen = argv or list(S.CATS)
for v in chosen:
    one(v)
if len(chosen) > 1:
    lineup(chosen)
