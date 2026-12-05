# app/ ガイド(テスト用ゲーム)

`my_game/game/app/` には、PyGamekit の機能を 1 つずつ動かして確かめられる、テスト用のゲームが入っています。

このドキュメントは、その遊び方と、シーンの追加方法をまとめたものです。

## クイックスタート

```bash
python my_game/main.py
```

| 操作 | 内容 |
|---|---|
| タイトルで数字キー | その番号のテストシーンへ移動 |
| どのシーンでも `ESC` | タイトル(メニュー)へ戻る |

> 画面の文字は英数字だけです。pygame の既定フォントが日本語を描けないためです。

## シーン一覧

| キー | シーン | 確認する機能 | ファイル |
|---|---|---|---|
| 1 | Collision Game | 衝突(壁、コイン、敵)、destroy、EventScheduler を使った衝突ゲーム | [game_scene.py](../my_game/game/app/game_scene.py) |
| 2 | Input | キーボード、マウス | [input_scene.py](../my_game/game/app/input_scene.py) |
| 3 | Render | layer、回転、scale、表示の切り替え | [render_scene.py](../my_game/game/app/render_scene.py) |
| 4 | Camera | 移動、zoom、anchor | [camera_scene.py](../my_game/game/app/camera_scene.py) |
| 5 | UI | 比率配置、`Text`、`Image` | [ui_scene.py](../my_game/game/app/ui_scene.py) |
| 6 | EventScheduler | 1 回きり、繰り返し、destroy との連動 | [event_scene.py](../my_game/game/app/event_scene.py) |
| 7 | Lifecycle | 追加、destroy、親子関係 | [lifecycle_scene.py](../my_game/game/app/lifecycle_scene.py) |
| 8 | Animator | アニメーションの切り替えと再生 | [animation_scene.py](../my_game/game/app/animation_scene.py) |
| 9 | Typing | `pressed_once`、Text の更新と移動、destroy を使ったタイピングゲーム | [typing_scene.py](../my_game/game/app/typing_scene.py) |

## 各シーンの遊び方

### 1: Collision Game

壁をよけながらコインを集める、衝突の確認用のゲームです。

| キー | 動作 |
|---|---|
| `W` `A` `S` `D` / 矢印 | プレイヤー(青い四角)を動かす |
| `SPACE` | 開始 / クリアやゲームオーバーの後に再開 |

**ルール**

- **黄色のコイン**に触れると取れて、得点になります。**10 枚**集めるとクリアです(タイムが出ます)。
- **赤い敵**は決まった道を往復しています。触れると LIVES が 1 減り、**約 1.5 秒の無敵**になります(点滅します)。LIVES が 0 でゲームオーバーです。
- **灰色の壁**は通れません。外枠も壁です。

**確認する機能**

| 機能 | 見える場所 |
|---|---|
| `Collider.get_colliding_gameobjects` | コインの取得、敵への接触、壁への接触。画面上部の `touching:` に、今触れているものの種類が出る |
| 壁への衝突の処理 | 壁にめり込んだら、最後に触れていなかった位置へ戻される |
| `Gameobject.destroy` | 取ったコインが消える。再開時にステージ全体が消えて作り直される |
| `EventScheduler` | 被弾後の無敵が、1.5 秒後に解除される(Player のメソッドなので、Player が消えれば止まる) |
| layer | 描画の重なり: 壁 < コイン < 敵 < プレイヤー |

- ヒットボックスを見るには、`my_game/game/config.toml` の `[debug]` で `show_colliders = true` にします。
- 衝突の結果は tick の最初の位置で計算されるため、壁には 1 tick ぶん(2〜3px)だけ食い込んで見えることがあります。

### 2: Input

キーボードとマウスの状態を、文字で表示するだけのシンプルなシーンです。

| 操作 | 画面に出るもの |
|---|---|
| `W` `A` `S` `D` / 矢印 / `SPACE` を押す | `pressed:` に、押している間だけ表示(`Keyboard.pressed`) |
| `SPACE` を押す | `pressed_once(space)` が、**1 回の押下につき 1** 増える |
| マウスを動かす | `mouse:` にカーソル位置(`Mouse.cursor_position`) |
| マウスのボタンを押す | `buttons:` に LEFT / MIDDLE / RIGHT |

`SPACE` を押しっぱなしにしても、`pressed_once` の数は増え続けません。

### 3: Render

| キー | 動作 |
|---|---|
| `R` | 回転の ON / OFF |
| `V` | `Sprite.active` の切り替え(黄色い四角が消える / 出る) |
| `↑` `↓` | scale を 1〜12 で変更 |

- 左の 3 つの四角は同じ場所に重ねてあり、**緑(layer 2)> 赤(layer 1)> 青(layer 0)** の順で手前に描かれれば正常です。

### 4: Camera

| キー | 動作 |
|---|---|
| `W` `A` `S` `D` | カメラを動かす |
| `Q` / `E` | zoom を下げる / 上げる(1〜4) |
| `C` | anchor を左上 `(0,0)` と中央 `(0.5,0.5)` で切り替え |
| `R` | 最初の状態に戻す(位置、zoom、anchor) |

**見方**

- 四角の色が、world の向きを表します: **赤 = 原点(0, 0)**、**緑 = +x(右)**、**青 = +y(下)**、灰色 = そのほか。
- 黄色い **`+`** は、「カメラの position が画面のどこに対応するか」を示します。anchor が左上なら画面の左上、中央なら画面の中央に出ます。
- 上の 2 行に、カメラの位置、zoom、anchor が出ます。

**最初の状態**: カメラの position は `(-320, -240)` で anchor は左上です。このとき world の原点(赤)が画面の中央に見えます。

**確かめること**

- `WASD` で動かすと、赤の四角が逆方向に動く(カメラが右へ動けば、景色は左へ流れる)。
- `E` で zoom を上げると、四角が大きくなり、見える範囲が狭くなる。
- `C` で anchor を中央にすると、`+` が画面の中央へ移り、カメラの position の指す点が、画面の中央になる。

### 5: UI

| キー | 動作 |
|---|---|
| `C` | 中央の `Text` の色を変える(`set_color`) |
| `T` | 中央の `Text` の文字を変える(`set_text`) |
| `I` | `Image` を、画像ファイルに差し替える(`set_image`)。もう一度押すと、最初のオレンジの四角に戻る |
| `V` | `Image` の表示と非表示を切り替え(`Sprite.active`) |
| `[` `]` | `Image` の scale を 1〜8 で変更 |

- 四隅の文字は、`RectTransform` の位置が **画面の 0〜1 の比率**で決まることを示します。
- `init_active=False` の `Text` は表示されません(見えなければ正常)。
- `Image:` の行に `Image` の生成結果が、その下に `visible` / `scale` / `source`(`surface` か `file`)の状態が出ます。
- `I` で差し替える画像は、framework 同梱の `cb.jpg`(8×8 のマゼンタの市松模様)です。
- `[` `]` で見た目の大きさが変わらない場合は、後述の既知の問題(`Sprite` が scale の変更に追従しない)です。表示が変わるのは、`I` で画像を差し替えたときなどです。

### 6: EventScheduler

| キー | 動作 | 期待する結果 |
|---|---|---|
| `1` | 2 秒後に 1 回だけ実行 | `one-shot fired` が 1 増える |
| `2` | 1 秒ごとに繰り返す | `repeat fired` が増え続ける |
| `3` | Ticker を出す(3 秒後に自分を destroy) | `Ticker alive` が 1 → 0 になり、**`ticks` が止まる** |
| `4` | 1 秒ごとのグローバルカウント(kwargs を渡す) | `global count` が増え続ける |

- `3` で `ticks` が止まるのは、destroy した持ち主のイベントがキャンセルされているからです。
- `4` を押してから ESC でメニューに戻り、また入り直すと、カウントが**止まらず続いている**ことが分かります(既知の問題を参照)。

### 7: Lifecycle

| キー | 動作 |
|---|---|
| `A` | Square を追加 |
| `D` | 一番古い Square を destroy |
| `T` | 一番新しい Square の `active` を切り替え |
| `F` | Family(親 1 つと、子の Square 2 つ)を追加 |
| `X` | 一番古い Family を destroy(**子も一緒に消える**) |

上部の `gameobjects` / `squares` / `families` の数が、操作に合わせて増減します。

### 8: Animator

| キー | 動作 |
|---|---|
| `1` | `loop`(4fps、ループ) |
| `2` | `fast`(12fps、ループ) |
| `3` | `once`(4fps、1 回だけ再生) |
| `SPACE` | 再生 / 停止 |

中央の四角が色を変えます。`once` は最後のフレームで止まり、`playing=False` になります。

### 9: Typing

上から落ちてくる英単語を、キーボードで打って消すタイピングゲームです。

| キー | 動作 |
|---|---|
| `SPACE` | ゲーム開始 / ゲームオーバー後に再開 |
| `A`〜`Z` | 単語を打つ |

**遊び方**

- 単語の**最初の 1 文字**を打つと、その単語を狙います(複数ある場合は、一番下のもの)。狙った単語の残りは**黄色**、打ち終えた文字は**緑**になります。
- 打ち終えると単語が消えて、得点が入ります(文字数 × コンボ倍率)。
- 間違えた文字を打つと、コンボが 0 に戻ります。正確さ(ACCURACY)は、正しいキーの割合です。
- 単語が下の赤い線に着くと LIFE が 1 減り、**3 回でゲームオーバー**です。
- 単語を消すほど、落ちる速さと出る頻度が上がります。

**確認する機能**

- `Keyboard.pressed_once`: 26 文字ぶんを毎 tick 調べ、押した瞬間だけ処理します。
- `Text`: `set_text` / `set_color` による更新と、`RectTransform` の位置の毎 tick 更新。
- `Gameobject.destroy`: 打ち終えた単語、画面から落ちた単語、ゲームオーバー時の片付け。

## ファイル構成

```text
app/
├── demo_scene.py        全テストシーンの共通基底(DemoScene)
├── title_scene.py       メニュー
├── game_scene.py        1: Collision Game
├── game_objects.py      Wall / Coin / Hazard(GameScene 用)
├── player.py            Player と Controller(GameScene 用)
├── input_scene.py       2
├── render_scene.py      3
├── camera_scene.py      4
├── ui_scene.py          5
├── event_scene.py       6
├── lifecycle_scene.py   7
├── animation_scene.py   8
└── typing_scene.py      9
```

シーンの登録は `my_game/game/definition.py` にあります(app/ の外)。リストの**並び順がそのままシーン番号**で、`change_scene(番号)` に使われます。

## 共通基底 DemoScene

[demo_scene.py](../my_game/game/app/demo_scene.py) が、全シーンに共通する部分を引き受けます。

| 項目 | 内容 |
|---|---|
| `title` | メニューと画面上部に出る名前 |
| `help_lines` | 画面下に出る操作説明(1 行ずつの文字列のタプル) |
| `has_back` | `False` にすると ESC で戻らない(メニュー用) |
| `add_label(text, y, x=0.5, size=24, color=...)` | 画面に文字を出す。位置は 0〜1 の比率で、**文字の中心**が基準 |
| `set_label(label, text)` | 文字が変わったときだけ書き換える |
| `update()` | ESC でメニューへ戻る処理。**サブクラスは最後に `super().update()` を呼ぶこと** |

- カメラは `anchor=(0,0)`・`zoom=1` にそろえてあります。このため、**world 座標が画面座標と一致**します(Camera シーンは自分で変更します)。
- `Text` の文字を空にすると `"None"` と表示されます。初期値は `"-"` などにしてください。
- ラベルを毎フレーム `set_text` すると、画像を作り直して重くなります。値が変わったときだけ書き換えるには、`set_label` を使います。

## 新しいテストシーンを追加する

1. `app/` に、`DemoScene` を継承したファイルを作ります。

   ```python
   from .demo_scene import DemoScene


   class MyScene(DemoScene):
       title = "My Test"
       help_lines = ("SPACE: do something",)

       def __init__(self, context):
           super().__init__(context)
           self._label = self.add_label("-", 0.3)

       def update(self):
           if self.engine.keyboard.pressed_once("space"):
               self.set_label(self._label, "pressed!")
           return super().update()
   ```

2. `my_game/game/definition.py` で import し、`scenes` リストの末尾に足します。

   ```python
   from .app.my_scene import MyScene

   scenes = [
       ...,
       MyScene,
   ]
   ```

3. メニューには**自動で**載ります。キーは数字なので、`scenes` の添字が **9 以下**に収まる範囲で使えます(0 はメニュー自身)。

## 既知の問題(framework 側で未修正)

テストシーンから分かった、framework 側の問題です。app/ では直していません。

| 問題 | 見え方 |
|---|---|
| `Sprite` が `Transform.scale` の変更に追従しない | UI シーンで `[` `]` を押すと、`scale=` の表示は変わるが、画像の大きさが変わらない。Render シーンでも、回転を止めた状態で `↑` `↓` を押すと同じ。`Sprite` は、サーフェスか回転角が変わったときしか描画を作り直さない |
| `Animator` が `"SpriteRenderer"` を探す | 実際のコンポーネント名は `Sprite`。animation_scene.py の `SpriteRenderer`(`Sprite` の別名)で回避している。framework が直ったら、この別名を消して `Sprite` に戻す |
| シーンを切り替えても、EventScheduler のイベントが残る | EventScheduler シーンで `4` を押し、メニューに戻っても `global count` が増え続ける |

そのほかの課題は [known-issues.md](./known-issues.md) にあります。
