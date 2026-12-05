import random

from .demo_scene import DemoScene
from .game_objects import Coin, Hazard, Wall
from .player import Player


class GameScene(DemoScene):
    title = "Collision Game"
    help_lines = (
        "WASD / arrows: move   Collect 10 coins (yellow), avoid red!",
        "SPACE: start / restart   Walls (gray) block you",
    )

    GOAL = 10
    START_LIVES = 3
    COINS_ON_FIELD = 3

    PLAYER_START = (300, 320)
    PLAYER_SPEED = 150

    # 内側の壁(位置, scale)。scale 1 = 8px
    WALLS = (
        ((0, 96), (80, 1)),     # 外枠 上
        ((0, 416), (80, 1)),    # 外枠 下
        ((0, 96), (1, 41)),     # 外枠 左
        ((632, 96), (1, 41)),   # 外枠 右
        ((160, 220), (28, 2)),  # 横の壁
        ((440, 140), (2, 20)),  # 縦の壁
    )

    # 敵(位置, 動く軸, 最小, 最大, 速さ)
    HAZARDS = (
        ((200, 380), "x", 8, 608, 110),
        ((100, 110), "y", 104, 392, 90),
    )

    COIN_SPOTS = (
        (60, 130), (580, 130), (300, 150), (540, 340), (240, 300),
        (60, 380), (350, 300), (520, 200), (480, 350),
    )

    def __init__(self, context):
        super().__init__(context)

        self._state = "ready"
        self._level_objects: list = []
        self._coins: list[Coin] = []
        self._player: Player | None = None
        self._score = 0
        self._lives = self.START_LIVES
        self._time = 0.0

        self._hud_label = self.add_label("-", 0.1, size=22)
        self._touch_label = self.add_label("-", 0.15, size=20, color=(180, 220, 255))
        self._message_label = self.add_label(" ", 0.3, size=36, color=(255, 220, 0))
        self._sub_message_label = self.add_label(" ", 0.38, size=22, color=(220, 220, 220))

    @property
    def is_playing(self) -> bool:
        return self._state == "playing"

    # --- ゲームの開始と終了 --------------------------------------------

    def _start(self) -> None:
        self._clear_level()
        self._score = 0
        self._lives = self.START_LIVES
        self._time = 0.0

        for position, scale in self.WALLS:
            self._level_objects.append(
                self.add_gameobject(Wall, position=position, scale=scale)
            )

        for position, axis, low, high, speed in self.HAZARDS:
            self._level_objects.append(
                self.add_gameobject(
                    Hazard, position=position, axis=axis,
                    low=low, high=high, speed=speed,
                )
            )

        self._player = self.add_gameobject(
            Player, position=self.PLAYER_START, scale=(3, 3),
            layer=4, move_speed=self.PLAYER_SPEED,
        )
        self._level_objects.append(self._player)

        for _ in range(self.COINS_ON_FIELD):
            self._spawn_coin()

        self._state = "playing"

    def _clear_level(self) -> None:
        for go in self._level_objects + self._coins:
            go.destroy()
        self._level_objects.clear()
        self._coins.clear()
        self._player = None

    def _finish(self, state: str) -> None:
        self._state = state

    # --- コイン -------------------------------------------------------

    def _spawn_coin(self) -> None:
        player = self._player.transform.position
        used = {tuple(c.get_component("Transform").position) for c in self._coins}
        spots = [
            spot for spot in self.COIN_SPOTS
            if spot not in used
            and abs(spot[0] - player.x) + abs(spot[1] - player.y) > 100
        ]
        coin = self.add_gameobject(Coin, position=random.choice(spots))
        self._coins.append(coin)

    def _collect(self, coin: Coin) -> None:
        self._coins.remove(coin)
        coin.destroy()
        self._score += 1

        if self._score >= self.GOAL:
            self._finish("clear")
        else:
            self._spawn_coin()

    # --- 毎 tick ------------------------------------------------------

    def _update_playing(self) -> None:
        self._time += self.engine.delta_time

        touching = self._player.collider.get_colliding_gameobjects()

        for go in touching:
            if isinstance(go, Coin) and not go.is_destroy:
                self._collect(go)

        if any(isinstance(go, Hazard) for go in touching):
            if self._player.hit():
                self._lives -= 1
                if self._lives <= 0:
                    self._finish("over")

    def _update_labels(self) -> None:
        self.set_label(
            self._hud_label,
            f"COINS {self._score}/{self.GOAL}   LIVES {self._lives}   "
            f"TIME {self._time:.1f}s",
        )

        if self._player is not None and self.is_playing:
            names = sorted({type(go).__name__ for go in self._player.collider.get_colliding_gameobjects()})
            self.set_label(self._touch_label, "touching: " + (", ".join(names) or "-"))
        else:
            self.set_label(self._touch_label, "touching: -")

        messages = {
            "ready": ("COLLISION GAME", "Press SPACE to start"),
            "clear": ("CLEAR!", f"{self._time:.1f}s   SPACE: play again"),
            "over": ("GAME OVER", f"{self._score} coins   SPACE: try again"),
            "playing": (" ", " "),
        }
        message, sub_message = messages[self._state]
        self.set_label(self._message_label, message)
        self.set_label(self._sub_message_label, sub_message)

    def update(self):
        if self.is_playing:
            self._update_playing()
        elif self.engine.keyboard.pressed_once("space"):
            self._start()

        self._update_labels()
        return super().update()
