"""local-56: local-41 の Suzanne の .blend を、home の path を含まない形で保存し直す。

使い方（Blender の --background で。引数は「元の .blend」「書き出す .blend」）:
  Blender --background --factory-startup --python-exit-code 1 -t 4 --python src/resave.py -- <元> <先>

中身（形・質感・動き）には触らない。する事は次の 3 つだけ:
  1. 外の file への参照（image・library・sound など）を相対 path（//）にする（「外部データ → 相対パスにする」相当）。
  2. file browser の space（FileSelectParams）に残る最後の folder（dir）と file の名を、欄の全てを埋めてから空にする。
     local-41 の .blend の中の home の folder の path は、ここ（title が "Save As Blender File" の FileSelectParams.dir）にあった。
  3. 圧縮（zstd）は元と同じ（compress=True）で、relative_remap=True で書く。
"""
import sys

import bpy


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    src, dst = argv[0], argv[1]

    bpy.ops.wm.open_mainfile(filepath=src, load_ui=True)
    bpy.context.preferences.filepaths.save_version = 0  # 上書きの時に控えの .blend1 を作らない

    # 1. 外の file への参照を相対にする（中に詰めた物は packed_file のまま）
    bpy.ops.file.make_paths_relative()
    for img in bpy.data.images:
        print(f"image {img.name!r} packed={img.packed_file is not None} filepath={img.filepath!r}")

    # 2. file browser の space の最後の folder と file の名を空にする
    cleared = 0
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type != "FILE_BROWSER":
                    continue
                params = space.params
                if params is None:
                    continue
                print(f"file browser: screen={screen.name!r} area={area.type} title={params.title!r}")
                # 空の字を入れるだけでは頭に NUL が 1 字入るだけで、後ろに前の字（home の path）が残る。
                # いったん欄の長さいっぱいの "_" で埋めてから空にし、前の字を消す。
                params.directory = b"_" * 1200
                params.directory = b""
                params.filename = "_" * 250
                params.filename = ""
                cleared += 1
    print(f"file browser の params を空にした数: {cleared}")

    # 3. 保存（元と同じく zstd で圧縮）
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True, relative_remap=True, copy=True)
    print(f"saved {dst}")


main()
