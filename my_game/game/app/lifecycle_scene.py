import random

from ..package import Gameobject, Square
from .demo_scene import DemoScene


class Family(Gameobject):
    """親子関係の確認用。親を destroy すると子も消える。"""

    def __init__(self, context, position):
        super().__init__(context)

        for offset in (-40, 40):
            self.add_child(
                Square,
                position=(position[0] + offset, position[1]),
                scale=(3, 3),
                layer=1,
                color=(255, 160, 0),
                hitbox_color=(255, 255, 255, 255),
            )


class LifecycleScene(DemoScene):
    title = "Lifecycle"
    help_lines = (
        "A: add Square   D: destroy oldest   T: toggle active of newest",
        "F: add Family (parent + 2 children)   X: destroy oldest Family",
    )

    def __init__(self, context):
        super().__init__(context)

        self._squares: list[Square] = []
        self._families: list[Family] = []

        self._count_label = self.add_label("-", 0.15, size=20)

    @staticmethod
    def _random_position() -> tuple[int, int]:
        return random.randint(60, 560), random.randint(120, 330)

    def update(self):
        keyboard = self.engine.keyboard

        if keyboard.pressed_once("a"):
            self._squares.append(
                self.add_gameobject(
                    Square,
                    position=self._random_position(),
                    scale=(3, 3),
                    layer=1,
                    color=(80, 200, 120),
                    hitbox_color=(255, 255, 255, 255),
                )
            )

        if keyboard.pressed_once("d") and self._squares:
            self._squares.pop(0).destroy()

        if keyboard.pressed_once("t") and self._squares:
            newest = self._squares[-1]
            newest.active = not newest.active

        if keyboard.pressed_once("f"):
            self._families.append(
                self.add_gameobject(Family, position=self._random_position())
            )

        if keyboard.pressed_once("x") and self._families:
            self._families.pop(0).destroy()

        squares = sum(1 for go in self._gameobjects if isinstance(go, Square))
        self.set_label(
            self._count_label,
            f"gameobjects: {len(self._gameobjects)}  squares: {squares}  "
            f"families: {len(self._families)}",
        )

        return super().update()
