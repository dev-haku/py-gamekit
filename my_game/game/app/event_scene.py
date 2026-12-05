from ..package import Gameobject
from .demo_scene import DemoScene


def count_up_global(engine, key: str) -> None:
    """kwargs の受け渡しと、シーンをまたぐ寿命の確認に使う。"""
    engine.global_values[key] = engine.global_values.get(key, 0) + 1


class Ticker(Gameobject):
    """繰り返しイベントを持ち、3 秒後に自分を destroy する。

    destroy 後に tick が止まれば、持ち主の destroy でイベントが
    キャンセルされている。
    """

    def __init__(self, context):
        super().__init__(context)

        self.engine.event_scheduler.add(0.5, True, self.tick)
        self.engine.event_scheduler.add(3, False, self.destroy)

    def tick(self) -> None:
        self.scene.ticker_ticks += 1


class EventScene(DemoScene):
    title = "EventScheduler"
    help_lines = (
        "1: one-shot 2s   2: repeat 1s   3: Ticker (destroyed after 3s)",
        "4: global repeat 1s (kwargs) - leave and come back: keeps counting?",
    )

    LEAK_KEY = "event_scene_global_count"

    def __init__(self, context):
        super().__init__(context)

        self.one_shot_fired = 0
        self.repeat_fired = 0
        self.ticker_ticks = 0

        self._one_shot_label = self.add_label("-", 0.2)
        self._repeat_label = self.add_label("-", 0.3)
        self._ticker_label = self.add_label("-", 0.4)
        self._global_label = self.add_label("-", 0.5)

    def _on_one_shot(self) -> None:
        self.one_shot_fired += 1

    def _on_repeat(self) -> None:
        self.repeat_fired += 1

    def update(self):
        keyboard = self.engine.keyboard
        scheduler = self.engine.event_scheduler

        if keyboard.pressed_once("1"):
            scheduler.add(2, False, self._on_one_shot)

        if keyboard.pressed_once("2"):
            scheduler.add(1, True, self._on_repeat)

        if keyboard.pressed_once("3"):
            self.add_gameobject(Ticker)

        if keyboard.pressed_once("4"):
            scheduler.add(
                1, True, count_up_global,
                engine=self.engine, key=self.LEAK_KEY,
            )

        tickers = sum(1 for go in self._gameobjects if isinstance(go, Ticker))

        self.set_label(
            self._one_shot_label, f"one-shot fired: {self.one_shot_fired}"
        )
        self.set_label(
            self._repeat_label, f"repeat fired: {self.repeat_fired}"
        )
        self.set_label(
            self._ticker_label,
            f"Ticker alive: {tickers}   ticks: {self.ticker_ticks}",
        )
        self.set_label(
            self._global_label,
            f"global count: {self.engine.global_values.get(self.LEAK_KEY, 0)}",
        )

        return super().update()
