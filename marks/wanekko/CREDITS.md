# 輪ねこ（Wanekko）の出どころ

独自の猫の印「輪ねこ（Wanekko）」の sit 案です。右を向いて座る柿色の猫が、生成りの輪の中に居ます（尾は体の前に巻く）。HUMAN の作品です。形・色・名は全て自作で、外から取った素材（絵・SVG・HDRI・字・3D の素材・CC0 の物を含む）は使っていません。字も使っていません。

## license

自作・私的な使い。この repo の CC0 の外です（この repo の [LICENSE](../../LICENSE) の CC0 1.0 Universal は、この folder には当たりません）。

## file

| file | 中身 |
|---|---|
| `out/wanekko-sit.glb` | 輪（Ring）と猫（Cat）の mesh と色だけの材質（絵の file 無し・骨と動き無し） |
| `src/wanekko-sit.blend` | `.glb` の元の Blender の file（Blender 5.3.1・zstd の圧縮）。`src/build_wanekko.py` が、作った人の folder の path を含まない形（file browser の欄を空にし、`relative_remap=True`・`copy=True`）で書いた物 |
| `src/wanekko_shapes.py` | 輪と猫の 2D の形と色（円・楕円・棒・三角の距離の場を滑らかに足し引きした数だけで決めた） |
| `src/build_wanekko.py` | 形を押し出し、角を丸めて `.blend` と `.glb` に書き出す script |
| `src/render_preview.py` | 確かめの写しを Cycles で描く script（床・光・空・カメラは写しだけの物で、`.glb` には入らない） |
| `preview/wanekko-sit-front.png`・`preview/wanekko-sit-oblique.png` | 正面と斜めの確かめの写し |

- 3 つの script は、sit・peek・nap の 3 案を作った時の物をそのまま写してあります（形の定義に 3 案を持ちます）。この folder に置いた作品は sit だけです。
- script は作った時の置き方（`src/` の隣の `out/` と `preview/` に書く）のまま写してあります。作り直す時は、この folder で次を流します。

```sh
Blender --background --factory-startup --python-exit-code 1 --python src/build_wanekko.py -- sit
Blender --background --factory-startup --python-exit-code 1 --python src/render_preview.py -- sit
```

- どちらも `-- sit` を必ず付けます。落とすと 3 案の全てを作り（この folder に入れていない peek・nap の `.blend`・`.glb` と並べた png を書く）、描きは peek・nap の `.blend` が無いので落ちます。

- `preview/` の png は、写しから描きの記録の字（`tEXt` の欄。描いた `.blend` の置き場の path などが入る）を除いてあります（絵は同じ）。`src/render_preview.py` は今も、描く時にこの欄を書きます。作り直した png を置く前に、同じように除いてください。

## 素材の出どころ

| 物 | 出どころ | license |
|---|---|---|
| `src/wanekko_shapes.py`・`src/build_wanekko.py`・`src/render_preview.py` | 自作 | 自作・私的な使い |
| `src/wanekko-sit.blend`・`out/wanekko-sit.glb`・`preview/*.png` | 上の script で作った物 | 自作・私的な使い |
