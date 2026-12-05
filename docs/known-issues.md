# 課題メモ(コードレビューで挙がったもの)

行番号は 2026-12-06 時点のもの。コードが動くと、ずれる。

## 経緯(Timer から EventScheduler へ)

- Component の `Timer` と、エンジン直下の `Scheduler` は機能が重複していた。
- 現在は `Timer`(components/timer.py)を削除し、`Scheduler` を [`EventScheduler`](../my_game/game/package/core/engine/event_scheduler.py#L19)(`engine.event_scheduler`)に改名して、これ 1 つに統一している。
- 使い方: [`engine.event_scheduler.add(duration_sec, is_repeating, callback_method, **kwargs)`](../my_game/game/package/core/engine/event_scheduler.py#L24)(呼び出し例は [player.py:40-41](../my_game/game/app/player.py#L40-L41))。
- 旧 `Timer.add_timer(callback, duration)` と、旧 `Engine.scheduler.schedule_event(...)` は互換の別名がなく、なくなっている。バージョンは 0.0.0 なので破壊的変更として扱ってよいが、承認は取っておく。

## 要判断(設計・破壊的変更)

### EventScheduler の API

- [`add`](../my_game/game/package/core/engine/event_scheduler.py#L24) が `None` を返すので、呼び出し側から個別にキャンセルできない(`ScheduledEvent.cancel()` はあるが、ハンドルが手に入らない)。`ScheduledEvent` を返す案がある。
- 引数順が `add(duration_sec, is_repeating, callback_method)` で `is_repeating` が必須。`add(duration_sec, callback_method, is_repeating=False)` にすると `add(5, self.destroy)` と書ける(引数順の変更は破壊的)。
- [`**kwargs: dict[str, Any]`](../my_game/game/package/core/engine/event_scheduler.py#L29) の型注釈が誤り。`**kwargs: Any` が正しい(各値の型を表す)。
- Engine が [`event_scheduler._events`](../my_game/game/package/core/engine/engine.py#L295)(private)に直接触れている。`EventScheduler` に `cancel_events_of(owner)` のようなメソッドを足す案がある(API が増えるので要判断)。

### destroy したオブジェクトのイベントの扱い

- [`_flush_destroy_gameobjects`](../my_game/game/package/core/engine/engine.py#L287) が、destroy する Gameobject と持ち主が一致するイベントをすべてキャンセルする([`_cancel_scheduled_events_of`](../my_game/game/package/core/engine/engine.py#L294))。以前は同じ持ち主のイベントが複数あると 1 つしかキャンセルされなかったが、修正済み。
- 残る穴:
  - コールバックが **Component のメソッド**の場合、`__self__` は Component なので Gameobject と一致せず、キャンセルされない。[`Component.parent`](../my_game/game/package/core/component.py#L31) を辿る処理が要る。
  - **ラムダや通常の関数**は `__self__` を持たないので、対象外(仕様として許容するなら、文書に書く)。
  - キャンセルされるのは destroy の**フラッシュ時**(tick の最後)。同じ tick の中で、destroy 済みの持ち主のメソッドが先に呼ばれうる([`Gameobject.is_destroy`](../my_game/game/package/core/gameobject.py#L33) を発火直前に見る案もある)。

### シーン切り替え時のイベント

- `EventScheduler` はエンジン全体で 1 つ。[`change_scene`](../my_game/game/package/core/engine/engine.py#L70) は destroy 待ちリストだけ消し、イベントは消さない。
- 旧シーンの Gameobject(destroy されていないもの)のメソッドが、シーン切り替え後も呼ばれ続ける可能性がある。
- 対応案: `change_scene` でイベントを全消去する、または持ち主が旧シーンのものだけ消す。

### CollisionSystem の位置づけ

- Component ではなく [`scene.collision_system`](../my_game/game/package/core/scene.py#L23)(Scene の属性)になり、[`Scene._tick`](../my_game/game/package/core/scene.py#L97) の先頭で [`_update()`](../my_game/game/package/core/collision_system.py#L18) される。
- `scene.get_component("CollisionSystem")` は None を返す。
- CLAUDE.md の「コアアーキテクチャの変更は先に相談する」に当たるので、方針の確認と、新しい使い方の文書化が必要。
- 判定が tick 先頭なので、tick 内の移動は次の tick で反映される。実害は小さい。

## 軽微

### Component の入れ子に対する描画フィルタ

- [engine.py:215](../my_game/game/package/core/engine/engine.py#L215) で `active` を見るのは最上位のコンポーネントだけ。子コンポーネント(`Component._components`)には適用されず、親の `active` も伝わらない。

### `Mouse.cursor_position` の型

- 内部表現が Vector2 になった([input.py:43](../my_game/game/package/core/engine/input.py#L43)、[input.py:65](../my_game/game/package/core/engine/input.py#L65))。`pos == (x, y)` のような tuple 前提の比較は挙動が変わる。公開の挙動への影響は小さい。
- 65 行目の `=pygame.Vector2` は、`=` の後ろにスペースがない。

### app 側の整理

- [`Player`](../my_game/game/app/player.py) に実験用コードが残っている: 常時回転 [`rotation_angle += 1`](../my_game/game/app/player.py#L56)、点滅イベント([L40](../my_game/game/app/player.py#L40))、`_sprite` から [`sprite`](../my_game/game/app/player.py#L31) への改名。
- 回転量が FPS 依存で、角度に上限もない。
- TitleScene([title_scene.py:14](../my_game/game/app/title_scene.py#L14))の文言が、GameScene([game_scene.py:45](../my_game/game/app/game_scene.py#L45))と同じ "Hello World" のプレースホルダのまま。

## 対応済み(レビュー後に修正を確認)

- [`Engine.change_scene`](../my_game/game/package/core/engine/engine.py#L70): `_pending_destroy_gameobjects.clear()`(L77)を新シーン生成の前に移した。
- [`Keyboard.pressed_once`](../my_game/game/package/core/engine/input.py#L11): `_just_pressed` 方式に変更。取りこぼしと、KEYUP を逃した後の無効化は解消。
- [`RenderData`](../my_game/game/package/core/render_data.py): 画像の読み込みを import 時から `set_active` 内に移した。
- `ValueError` のメッセージを「0より大きい」に修正した([event_scheduler.py:32](../my_game/game/package/core/engine/event_scheduler.py#L32))。
- 繰り返しイベントが 1 tick に 1 回しか発火しなかった問題を、`while` ループで追いつく形([event_scheduler.py:44](../my_game/game/package/core/engine/event_scheduler.py#L44))に修正した。duration が dt より極端に短いと、1 tick で多数回呼ばれる点には注意。
- title_scene.py の未使用 import(`Square`, `Player`)と、engine.py の `CollisionSystem` の TYPE_CHECKING import を削除した。
- Timer と Scheduler の機能重複を、`EventScheduler` に統一して解消した。

## 確認済みの誤検知(対応不要)

- 「`Player` の `timer.add` の引数順が誤り」: 現在のコードは正しい順序になっている。
- 「`Mouse.cursor_position` が tuple に `.copy()` を呼ぶ」: すでに `pygame.Vector2(event.pos)` を代入しており、問題なし。
