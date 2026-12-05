import pygame

from ..package import Gameobject, Sprite, Square, Transform
from .demo_scene import DemoScene


class Spinner(Gameobject):
    """Transform + Sprite だけの Gameobject。回転・scale・active の確認用。"""

    SPIN_DEG_PER_SEC = 90

    def __init__(self, context, position, scale, layer):
        super().__init__(context)

        self.transform: Transform = self.add_component(Transform)
        self.transform.position = position
        self.transform.scale = scale
        self.transform.layer = layer

        surface = pygame.Surface((8, 8))
        surface.fill((255, 255, 0))
        pygame.draw.rect(surface, (255, 0, 0), (0, 0, 4, 4))
        self.sprite: Sprite = self.add_component(Sprite, surface=surface)

        self.rotating = True

    def update(self):
        if self.rotating:
            self.sprite.rotation_angle = (
                self.sprite.rotation_angle
                + self.SPIN_DEG_PER_SEC * self.engine.delta_time
            ) % 360
        return super().update()


class RenderScene(DemoScene):
    title = "Render"
    help_lines = (
        "R: spin on/off   V: Sprite.active   UP/DOWN: scale",
        "Squares overlap: layer 2 (green) > 1 (red) > 0 (blue)",
    )

    def __init__(self, context):
        super().__init__(context)

        # 同じ場所に重ねて、layer の描画順を確認する
        for position, layer, color in (
            ((100, 150), 1, (255, 0, 0)),
            ((120, 170), 2, (0, 255, 0)),
            ((80, 130), 0, (0, 0, 255)),
        ):
            self.add_gameobject(
                Square,
                position=position,
                scale=(8, 8),
                layer=layer,
                color=color,
                hitbox_color=(255, 255, 255, 255),
            )

        self._spinner: Spinner = self.add_gameobject(
            Spinner, position=(380, 180), scale=(6, 6), layer=3
        )
        self._scale = 6

        self._status_label = self.add_label("-", 0.75)

    def update(self):
        keyboard = self.engine.keyboard

        if keyboard.pressed_once("r"):
            self._spinner.rotating = not self._spinner.rotating

        if keyboard.pressed_once("v"):
            self._spinner.sprite.active = not self._spinner.sprite.active

        if keyboard.pressed_once("up"):
            self._scale = min(12, self._scale + 1)
            self._spinner.transform.scale = (self._scale, self._scale)

        if keyboard.pressed_once("down"):
            self._scale = max(1, self._scale - 1)
            self._spinner.transform.scale = (self._scale, self._scale)

        self.set_label(
            self._status_label,
            f"spin={self._spinner.rotating}  "
            f"angle={self._spinner.sprite.rotation_angle:.0f}  "
            f"scale={self._scale}  "
            f"visible={self._spinner.sprite.active}",
        )

        return super().update()
