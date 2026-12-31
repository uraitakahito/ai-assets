"""local-41: lightboard の見本の Suzanne（Blender の基の形）を組む。

段（stage）:
  shape    形だけ。Subdivision（2 段）を当てて平滑に。材質は無し。
  material shape に PBR の材質（基の色の絵 1 枚・粗さ・金属の照り）を付ける。絵は script で描く自作の 1024×1024。
  animated material に動きを付ける。armature（骨 2 本: neck・head）で head が頷く skin の動きと、
           親の Empty（SuzanneTurntable）の node が Z の周りに 1 回りする動きの刻みを、4 秒（96 frame・24 fps）の輪にする。
           （armature の object に回りを打つと、exporter 5.3.43 は armature の node の回りを書き出さなかったので、親を分けた。
           書き出しは export_animation_mode="ACTIVE_ACTIONS" で、2 つの action を 1 つの glTF の animation（SuzanneLoop）にまとめる。）

軸と単位は Blender の既定のまま（単位 m・前は −Y・上は +Z）。.glb の書き出しは glTF の決まり（+Y が上）に
exporter の既定（export_yup=True）で直す。
"""
import math

import bpy
import numpy as np

FPS = 24
LOOP_FRAMES = 96  # 4 秒
TEX_SIZE = 1024


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = 1 + LOOP_FRAMES
    return scene


def build_shape():
    bpy.ops.mesh.primitive_monkey_add(size=1.0, calc_uvs=True, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = "Suzanne"
    obj.data.name = "Suzanne"
    mod = obj.modifiers.new("Subdivision", "SUBSURF")
    mod.levels = 2
    mod.render_levels = 2
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_smooth()
    return obj


def make_texture():
    """自作の基の色の絵: 暖かい橙と砂の色の 8×8 の市松に、青緑の細い格子と縦の濃淡。UV の向きが分かるように左下に印。"""
    n = TEX_SIZE
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n  # y=0 が下（Blender の画素の並び）
    cell = ((np.floor(x * 8) + np.floor(y * 8)) % 2).astype(np.float32)
    a = np.array([0.90, 0.45, 0.16], np.float32)  # 橙
    b = np.array([0.95, 0.82, 0.58], np.float32)  # 砂
    rgb = a[None, None, :] * cell[..., None] + b[None, None, :] * (1 - cell[..., None])
    shade = 0.75 + 0.25 * y  # 下ほど少し暗い
    rgb *= shade[..., None]
    line = (np.minimum(np.abs((x * 8) - np.round(x * 8)), np.abs((y * 8) - np.round(y * 8))) < 0.03)
    rgb[line] = np.array([0.10, 0.55, 0.60], np.float32)
    mark = (x < 0.125) & (y < 0.125)  # 左下の 1 マスは青緑で塗る（UV の原点の印）
    rgb[mark] = np.array([0.10, 0.55, 0.60], np.float32)
    rgba = np.concatenate([rgb, np.ones((n, n, 1), np.float32)], axis=2)
    img = bpy.data.images.new("SuzanneBaseColor", width=n, height=n, alpha=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba.ravel())
    img.file_format = "PNG"
    img.pack()
    return img


def build_material(obj):
    img = make_texture()
    mat = bpy.data.materials.new("SuzanneMetal")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.location = (-400, 200)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.6
    bsdf.inputs["Roughness"].default_value = 0.35
    obj.data.materials.append(mat)
    return mat, img


def smoothstep(e0, e1, v):
    t = min(max((v - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def build_rig(obj):
    """骨 2 本（neck・head）と重み。head の重みは顎から上へ滑らかに増える。"""
    zs = [v.co.z for v in obj.data.vertices]
    zmin, zmax = min(zs), max(zs)
    h = zmax - zmin
    pivot = (0.0, 0.15, zmin + 0.25 * h)  # 頷きの軸は顎の少し上・後ろ

    arm_data = bpy.data.armatures.new("SuzanneRig")
    arm = bpy.data.objects.new("SuzanneRig", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    neck = arm_data.edit_bones.new("neck")
    neck.head = (0.0, 0.15, zmin - 0.15 * h)
    neck.tail = pivot
    head = arm_data.edit_bones.new("head")
    head.head = pivot
    head.tail = (0.0, 0.15, zmax)
    head.parent = neck
    head.use_connect = True
    bpy.ops.object.mode_set(mode="OBJECT")

    obj.parent = arm
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    g_neck = obj.vertex_groups.new(name="neck")
    g_head = obj.vertex_groups.new(name="head")
    lo, hi = zmin + 0.10 * h, zmin + 0.40 * h
    for v in obj.data.vertices:
        w = smoothstep(lo, hi, v.co.z)
        g_head.add([v.index], w, "REPLACE")
        g_neck.add([v.index], 1.0 - w, "REPLACE")
    return arm


def animate(arm):
    """4 秒の輪: 親の Empty が Z の周りに 1 回り、head の骨が 2 度頷く。毎 frame に鍵を打つ。"""
    turn = bpy.data.objects.new("SuzanneTurntable", None)
    bpy.context.scene.collection.objects.link(turn)
    arm.parent = turn
    turn.rotation_mode = "XYZ"
    pb = arm.pose.bones["head"]
    pb.rotation_mode = "XYZ"
    for i in range(LOOP_FRAMES + 1):
        f = 1 + i
        t = i / LOOP_FRAMES
        turn.rotation_euler = (0.0, 0.0, 2 * math.pi * t)
        turn.keyframe_insert("rotation_euler", frame=f)
        pb.rotation_euler = (math.radians(18) * math.sin(2 * math.pi * 2 * t), 0.0, 0.0)
        pb.keyframe_insert("rotation_euler", frame=f)
    turn.animation_data.action.name = "SuzanneTurn"
    arm.animation_data.action.name = "SuzanneNod"
    return turn


def build(stage):
    scene = reset()
    obj = build_shape()
    parts = {"scene": scene, "mesh": obj}
    if stage in ("material", "animated"):
        parts["material"], parts["image"] = build_material(obj)
    if stage == "animated":
        arm = build_rig(obj)
        parts["turntable"] = animate(arm)
        parts["armature"] = arm
        scene.frame_set(1)
    return parts
