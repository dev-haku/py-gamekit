import pygame

from .. import paths
from ..package import Image, Text
from .demo_scene import DemoScene


class UIScene(DemoScene):
    title = "UI"
    help_lines = (
        "RectTransform: position is a 0..1 ratio of the screen",
        "C: Text.set_color   T: Text.set_text",
        "Image   I: set_image(file) / back   V: active   [ ]: scale",
    )

    IMAGE_MIN_SCALE = 1
    IMAGE_MAX_SCALE = 8

    COLORS = ((255, 255, 255), (255, 80, 80), (80, 255, 80), (80, 160, 255))

    def __init__(self, context):
        super().__init__(context)

        # 画面の四隅と中央に Text を置いて、RectTransform の比率配置を確認する
        for text, position in (
            ("TOP LEFT", (0.15, 0.15)),
            ("TOP RIGHT", (0.85, 0.15)),
            ("BOTTOM LEFT", (0.15, 0.8)),
            ("BOTTOM RIGHT", (0.85, 0.8)),
        ):
            self.add_gameobject(
                Text,
                position=position,
                scale=(1, 1),
                layer=1,
                text=text,
                size=22,
                color=(200, 200, 200),
                init_active=True,
            )

        self._big_text: Text = self.add_gameobject(
            Text,
            position=(0.5, 0.4),
            scale=(1, 1),
            layer=1,
            text="Change me",
            size=48,
            color=self.COLORS[0],
            init_active=True,
        )
        self._color_index = 0
        self._text_count = 0

        # init_active=False の Text は表示されない
        self.add_gameobject(
            Text,
            position=(0.5, 0.55),
            scale=(1, 1),
            layer=1,
            text="HIDDEN (must not be visible)",
            size=22,
            color=(255, 0, 255),
            init_active=False,
        )

        self._image_label = self.add_label("Image: ...", 0.62, size=20)
        self._image_status_label = self.add_label("-", 0.81, size=20)

        self._image: Image | None = None
        self._image_original_surface: pygame.Surface | None = None
        self._image_scale = 4
        self._image_from_file = False
        self._add_image()

    def _add_image(self) -> None:
        surface = pygame.Surface((8, 8))
        surface.fill((255, 160, 0))

        try:
            self._image = self.add_gameobject(
                Image,
                position=(0.5, 0.72),
                scale=(self._image_scale, self._image_scale),
                layer=1,
                surface=surface,
            )
        except Exception as error:
            # framework 側の不具合でも、シーンは落とさず結果を表示する
            self.set_label(
                self._image_label,
                f"Image: FAILED {type(error).__name__}: {error}"[:70],
            )
        else:
            self._image_original_surface = surface
            self.set_label(self._image_label, "Image: OK (orange square below)")

    def _update_image(self) -> None:
        if self._image is None:
            return

        keyboard = self.engine.keyboard

        if keyboard.pressed_once("i"):
            if self._image_from_file:
                self._image.sprite.surface = self._image_original_surface
            else:
                self._image.set_image(paths.CB_IMAGE)
            self._image_from_file = not self._image_from_file

        if keyboard.pressed_once("v"):
            self._image.sprite.active = not self._image.sprite.active

        scale_changed = False
        if keyboard.pressed_once("]"):
            self._image_scale = min(self.IMAGE_MAX_SCALE, self._image_scale + 1)
            scale_changed = True
        if keyboard.pressed_once("["):
            self._image_scale = max(self.IMAGE_MIN_SCALE, self._image_scale - 1)
            scale_changed = True
        if scale_changed:
            self._image.get_component("RectTransform").scale = (
                self._image_scale,
                self._image_scale,
            )

        self.set_label(
            self._image_status_label,
            f"image: visible={self._image.sprite.active}  "
            f"scale={self._image_scale}  "
            f"source={'file' if self._image_from_file else 'surface'}",
        )

    def update(self):
        keyboard = self.engine.keyboard

        if keyboard.pressed_once("c"):
            self._color_index = (self._color_index + 1) % len(self.COLORS)
            self._big_text.set_color(self.COLORS[self._color_index])

        if keyboard.pressed_once("t"):
            self._text_count += 1
            self._big_text.set_text(f"Changed {self._text_count} times")

        self._update_image()

        return super().update()
