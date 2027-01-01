# lightboard のスキンの見本

lightboard の図の見た目をまとめて替える「スキン」の見本です。lightboard の設定 `LIGHTBOARD_SKINS_DIR` に、この folder（`lightboard/skins`）の path を書くと、設定の画面の「見た目」の「スキン」に並びます。書き方は lightboard の説明書の「動かす」の「スキン」（<https://uraitakahito.github.io/lightboard/run.html>）。

| folder | 中身 |
|---|---|
| `stuck/` | 図の割り当てだけ（高さ = 止まっている時間・色 = model）。止まっているメンバーが浮いて見える |
| `calm/` | 役割の色だけ（彩りを抑えた 10 色。どれも図の地に対して見分けの比 4.5:1 を満たす） |

- どちらも字だけの file（`skin.json`）で、モデルは持ちません。
- folder の名がスキンの名になります（英小文字・数字・`-` で 32 字まで）。この README のような folder でない物は、lightboard は読みません。
