"""local-65: 輪ねこ（Wanekko）の印を、案ごとに Blender の場面にして .blend と .glb に書き出す（自作）。

形は src/wanekko_shapes.py の距離の場の 0 の線（輪郭）。輪郭を曲線（poly）にして面を張り、
押し出し（厚み）と角の丸め（bevel）を付け、mesh にして保存する。
  - 2D の x → 世界の X、2D の y → 世界の Z（立てて置く）。厚みは Y の向き（正面は -Y）。
  - 輪（Ring）は厚み 0.10、猫（Cat）は厚み 0.14 で、輪より前へ 0.04 出す。
  - 材質は Principled BSDF の色だけ（絵の file を使わない）。
保存は local-56 の resave の形（file browser の欄を空にし、relative_remap=True・copy=True）。

流し方（render の旗の無い書き出し。CPU の割り当ての内で流す）:
  roster heavy run -- /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 -t 4 --python src/build_wanekko.py -- [案…]
案を書かなければ sit・peek・nap の全て。出す物: src/wanekko-<案>.blend・out/wanekko-<案>.glb
"""
import json
import math
import os
import sys
import time

import bpy
import bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import wanekko_shapes as S  # noqa: E402

GRID = 320
PARTS = {
    # 名: (距離の関数を返す物, 厚み, 前へ出す量, bevel の深さ)
    "Ring": (lambda name: S.ring, 0.10, 0.00, 0.018),
    "Cat": (lambda name: S.CATS[name], 0.14, 0.04, 0.022),
}


def srgb_to_linear(c):
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def make_material(name, rgb, roughness):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*srgb_to_linear(rgb), 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return m


def make_part(variant, part, mat):
    fn, depth, front, bevel = PARTS[part]
    loops = S.contours(fn(variant), n=GRID)
    cu = bpy.data.curves.new(f"{part}-{variant}", "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = depth / 2 - bevel
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    for loop in loops:
        sp = cu.splines.new("POLY")
        sp.points.add(len(loop) - 1)
        for pt, (x, y) in zip(sp.points, loop):
            pt.co = (x, y, 0.0, 1.0)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new(part, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, 0)   # 2D の y を上（Z）へ
    ob.location = (0, -front, 0)
    cu.materials.append(mat)
    # mesh にする（.glb に確かに入るように）。修飾子は無いので、曲線の評価をそのまま取る。
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    me.name = f"{part}-{variant}"
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = False
    mo = bpy.data.objects.new(part, me)
    bpy.context.scene.collection.objects.link(mo)
    mo.matrix_world = ob.matrix_world.copy()
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    mo.name = part
    return mo, len(loops)


def clear_file_browser():
    n = 0
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params is not None:
                    space.params.directory = b"_" * 1200
                    space.params.directory = b""
                    space.params.filename = "_" * 250
                    space.params.filename = ""
                    n += 1
    return n


def build(variant):
    began = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    pal = S.PALETTES[variant]
    root = bpy.data.objects.new(f"Wanekko-{variant}", None)
    bpy.context.scene.collection.objects.link(root)
    info = {"variant": variant, "parts": {}}
    for part, rgb, rough in (("Ring", pal["ring"], 0.45), ("Cat", pal["cat"], 0.35)):
        mat = make_material(f"{part}-{variant}", rgb, rough)
        ob, nloops = make_part(variant, part, mat)
        ob.parent = root
        me = ob.data
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        info["parts"][part] = {
            "loops": nloops, "verts": len(me.vertices), "tris": tris,
            "dimensions": [round(v, 4) for v in ob.dimensions],
        }
    info["cleared_file_browser"] = clear_file_browser()
    blend = os.path.join(HERE, f"wanekko-{variant}.blend")
    glb = os.path.join(ROOT, "out", f"wanekko-{variant}.glb")
    os.makedirs(os.path.dirname(glb), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True, relative_remap=True, copy=True)
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_apply=True, export_yup=True)
    info["blend"] = os.path.basename(blend)
    info["glb"] = os.path.basename(glb)
    info["seconds"] = round(time.time() - began, 2)
    print("BUILD " + json.dumps(info, ensure_ascii=False))


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in (argv or list(S.CATS)):
    build(v)
