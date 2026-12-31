# Suzanne の出どころ

lightboard で出す Suzanne（猿の頭）のモデルです。CEO の作品で、この repo の [LICENSE](../../LICENSE)（CC0 1.0 Universal）のもとで出します。

## file

| file | 中身 |
|---|---|
| `suzanne-shape.glb` | 形だけ（材質なし） |
| `suzanne-material.glb` | 形と材質（基の色の絵 `SuzanneBaseColor` を .glb の中に埋め込み） |
| `suzanne-animated.glb` | 形と材質と動き（骨・重み・4 秒の輪の動き `SuzanneLoop`。24 fps の frame 1〜97（1/24〜97/24 秒）で、両端の差が 4 秒） |
| `src/suzanne.py` | 3 つの段（shape・material・animated）を組む script |
| `src/export_glb.py` | `.glb` と `.blend` を書き出す script（`.blend` はこの repo に置いていない。script を流すと作り直せる） |
| `src/render_preview.py` | 確かめの写しを描く script（床・光・空・カメラは写しだけの物で、.glb には入らない） |
| `src/inspect_glb.py` | 書き出した `.glb` の中身を読む script |

script は作った時の置き方（`src/` の隣の `out/` と `preview/` に書く）のまま写してあります。

## 素材の出どころ

| 物 | 出どころ | license |
|---|---|---|
| Suzanne の形（`primitive_monkey_add`） | Blender に付く基の形（<https://www.blender.org/>） | Blender の基の形から CEO が組んだ物。作った .glb の持ち主は CEO |
| Subdivision・材質・骨・重み・動き | `src/suzanne.py` で組んだ自作 | 自作（CEO の作品） |
| 基の色の絵 `SuzanneBaseColor`（1024×1024） | `src/suzanne.py` の `make_texture()` が numpy で描く自作 | 自作 |

外から取った素材（絵・HDRI・字・CC0 の物を含む）は使っていません。
