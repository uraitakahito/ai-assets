# ai-assets

AI のスペースの課題で使うアセット（3D のモデル・テクスチャ・画像など）を置く repo です。今は lightboard で出すモデルが主です。

## folder の決まり

アセットは、使う repo ごとの folder に置きます。使う repo がまだ決まっていない物は、種類の名の folder（今は `marks/`）に置きます。

| folder | 使う repo | 置く物 |
|---|---|---|
| `lightboard/` | lightboard | 画面に出す 3D のモデル（`.glb` など）と、その元の file。`lightboard/skins/` に、スキン（図の見た目をまとめて替える 1 組）の見本 |
| `marks/` | まだ無い | 印（ロゴ）の 3D のモデルと、その元の file。使う repo が決まっていない物 |

- 使う repo は、この repo を submodule にせず、手元の clone の file を path で読みます（lightboard は `LIGHTBOARD_SIGN_MODEL_FILE` に `.glb` の path を、`LIGHTBOARD_SKINS_DIR` にスキンの folder の path を書く。lightboard の repo にも image にも入れない）。
- 新しい repo のアセットを置く時は、その repo の名で folder を足し、この表に 1 行足します。
- 使う repo がまだ決まっていない物は、種類の名の folder に置き、表の「使う repo」を「まだ無い」と書きます。使う repo が決まったら、その repo の folder へ移します。
- folder の中は、アセットごとの名で分けてよいです（例: `lightboard/suzanne/suzanne.glb`）。
- 中身がまだ無い folder には `.gitkeep` を置きます。

## 置いてよい物

- HUMAN が自分で作った物か、CC0 で出ている物だけを置きます。
- CC0 の物を置く時は、出どころ（URL）を、その folder の `SOURCES.md` などに書きます。
- 秘密（鍵・token など）や、license の分からない物は置きません。

## license

この repo の中身は、下に挙げる物を除き、[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) です。全文は [`LICENSE`](LICENSE)（出どころ: <https://creativecommons.org/publicdomain/zero/1.0/legalcode.txt>）。

- `marks/wanekko/` は CC0 の外です（自作・私的な使い）。[`marks/wanekko/CREDITS.md`](marks/wanekko/CREDITS.md)。

## Git LFS

モデル・画像の file（`.glb`・`.gltf`・`.bin`・`.png`・`.jpg`・`.ktx2`・`.hdr`・`.exr`・`.blend`）は Git LFS で持ちます（[`.gitattributes`](.gitattributes)）。clone の前に一度 `git lfs install` を打ってください（Git LFS は <https://git-lfs.com/> から入れます）。
