"""3 つの段を組み、out/suzanne-<段>.glb と src/suzanne-<段>.blend を書く（render はしない）。

流し方:
  roster heavy run -- /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 -t 4 --python src/export_glb.py

書いた src/suzanne-<段>.blend には、流した人の folder の path が入る。commit する前に、段ごとに src/resave.py を通して保存し直す（使い方は src/resave.py の頭）。
"""
import json
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import suzanne  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "out")
os.makedirs(OUT, exist_ok=True)

for stage in ("shape", "material", "animated"):
    began = time.time()
    parts = suzanne.build(stage)
    if stage == "material":
        parts["image"].save(filepath=os.path.join(OUT, "suzanne-basecolor.png"))  # 絵の写し（.glb の中の物と同じ）
        parts["image"].pack()
    glb = os.path.join(OUT, f"suzanne-{stage}.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb,
        export_format="GLB",
        export_apply=True,
        export_yup=True,
        export_materials="EXPORT" if stage != "shape" else "NONE",
        export_animations=(stage == "animated"),
        export_skins=(stage == "animated"),
        export_animation_mode="ACTIVE_ACTIONS",  # 回り（Empty）と頷き（骨）の 2 つの action を 1 つの animation に
        export_nla_strips_merged_animation_name="SuzanneLoop",
        export_frame_range=True,  # frame 1〜97（4 秒の輪の両端）だけ
        export_current_frame=False,
    )
    blend = os.path.join(HERE, f"suzanne-{stage}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    print("EXPORT " + json.dumps({
        "stage": stage, "glb": glb, "bytes": os.path.getsize(glb), "blend": blend,
        "seconds": round(time.time() - began, 2), "blender": bpy.app.version_string,
        "threads": bpy.context.scene.render.threads,
    }, ensure_ascii=False))
