from ..package import Square


class Wall(Square):
    """プレイヤーを通さない壁。"""

    COLOR = (110, 110, 135)

    def __init__(self, context, position, scale):
        super().__init__(
            context,
            position=position,
            scale=scale,
            layer=1,
            color=self.COLOR,
            hitbox_color=(255, 255, 255, 255),
        )


class Coin(Square):
    """触れると取れるコイン。"""

    def __init__(self, context, position):
        super().__init__(
            context,
            position=position,
            scale=(2, 2),
            layer=2,
            color=(255, 215, 0),
            hitbox_color=(255, 255, 0, 255),
        )


class Hazard(Square):
    """決まった道を往復する敵。触れるとライフが減る。"""

    def __init__(self, context, position, axis, low, high, speed):
        super().__init__(
            context,
            position=position,
            scale=(3, 3),
            layer=3,
            color=(235, 60, 60),
            hitbox_color=(255, 0, 0, 255),
        )
        self._axis = axis        # "x" か "y"
        self._low = low
        self._high = high
        self._speed = speed      # px/秒
        self._direction = 1
        self._transform = self.get_component("Transform")

    def update(self):
        if self.scene.is_playing:
            position = self._transform.position
            value = getattr(position, self._axis) + self._direction * self._speed * self.engine.delta_time

            if value >= self._high:
                value, self._direction = self._high, -1
            elif value <= self._low:
                value, self._direction = self._low, 1

            setattr(position, self._axis, value)

        return super().update()
