import pygame

from ..package import Collider, Component, Gameobject, Sprite, Transform
from .game_objects import Wall


class Player(Gameobject):
    """WASD / 矢印で動く。壁には入れず、敵に当たるとしばらく無敵になる。"""

    INVINCIBLE_SECONDS = 1.5
    BLINK_TICKS = 5

    def __init__(
        self,
        context,
        position: tuple[float, float],
        scale: tuple[float, float],
        layer: int,
        move_speed: float,
    ) -> None:
        super().__init__(context)

        self.transform: Transform = self.add_component(Transform)
        self.transform.position = position
        self.transform.scale = scale
        self.transform.layer = layer

        surface = pygame.Surface((8, 8))
        surface.fill((70, 160, 255))
        pygame.draw.rect(surface, (255, 255, 255), (0, 0, 8, 8), 1)
        self.sprite: Sprite = self.add_component(Sprite, surface=surface)

        self.collider: Collider = self.add_component(Collider)
        self.collider.add_hitbox((0, 0), (8, 8), (0, 255, 0, 255))

        self.move_speed = move_speed  # px/秒
        self.invincible = False
        self._blink_counter = 0

        self.add_component(Controller)

    def hit(self) -> bool:
        """敵に当たった。無敵中は何もしない。ダメージを受けたら True。"""
        if self.invincible:
            return False

        self.invincible = True
        # このメソッドは Player のものなので、Player を destroy するとイベントも止まる
        self.engine.event_scheduler.add(
            self.INVINCIBLE_SECONDS, False, self.end_invincible
        )
        return True

    def end_invincible(self) -> None:
        self.invincible = False

    def update(self):
        if self.invincible:
            self._blink_counter += 1
            self.sprite.active = (self._blink_counter // self.BLINK_TICKS) % 2 == 0
        else:
            self._blink_counter = 0
            self.sprite.active = True

        return super().update()


class Controller(Component):
    """入力による移動と、壁との衝突処理。"""

    KEYS = {
        "w": (0, -1), "up": (0, -1),
        "s": (0, 1), "down": (0, 1),
        "a": (-1, 0), "left": (-1, 0),
        "d": (1, 0), "right": (1, 0),
    }

    def __init__(self, context):
        super().__init__(context)

        self._transform: Transform = self.parent.get_component("Transform")
        self._collider: Collider = self.parent.get_component("Collider")
        self._last_safe_position = tuple(self._transform.position)

    def update(self) -> None:
        if not self.scene.is_playing:
            return super().update()

        # 衝突の結果は tick の最初の位置で計算されている。
        # 壁に入っていたら、最後に壁に触れていなかった位置へ戻す。
        touching = self._collider.get_colliding_gameobjects()
        if any(isinstance(go, Wall) for go in touching):
            self._transform.position = self._last_safe_position
        else:
            self._last_safe_position = tuple(self._transform.position)

        keyboard = self.engine.keyboard
        step = self.parent.move_speed * self.engine.delta_time
        position = self._transform.position

        for key, (dx, dy) in self.KEYS.items():
            if keyboard.pressed(key):
                position.x += dx * step
                position.y += dy * step

        return super().update()
