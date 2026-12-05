from ..package import Square, Text
from .demo_scene import DemoScene


class CameraScene(DemoScene):
    title = "Camera"
    help_lines = (
        "WASD: move camera   Q/E: zoom out/in   R: reset",
        "C: anchor  top-left (0,0) / center (0.5,0.5)",
        "Yellow +  = screen point where the camera position is shown",
    )

    MOVE_SPEED = 150
    MIN_ZOOM = 1
    MAX_ZOOM = 4

    # anchor が (0,0) のとき、camera の position は画面左上に対応する。
    # world の原点が画面の中央に見えるよう、最初は左上に半画面ぶんずらしておく。
    START_POSITION = (-320, -240)

    ORIGIN_COLOR = (255, 60, 60)
    X_AXIS_COLOR = (60, 220, 80)
    Y_AXIS_COLOR = (80, 140, 255)
    OTHER_COLOR = (90, 90, 110)

    def __init__(self, context):
        super().__init__(context)

        # 原点を赤、+x 方向(右)を緑、+y 方向(下)を青にして、向きが分かるようにする
        for grid_x in range(-4, 5):
            for grid_y in range(-3, 4):
                if grid_x == 0 and grid_y == 0:
                    color = self.ORIGIN_COLOR
                elif grid_y == 0 and grid_x > 0:
                    color = self.X_AXIS_COLOR
                elif grid_x == 0 and grid_y > 0:
                    color = self.Y_AXIS_COLOR
                else:
                    color = self.OTHER_COLOR

                self.add_gameobject(
                    Square,
                    position=(grid_x * 120, grid_y * 120),
                    scale=(4, 4),
                    layer=0,
                    color=color,
                    hitbox_color=(0, 255, 0, 255),
                )

        self._camera = self.get_gameobject("Camera")
        self._camera_transform = self._camera.get_component("Transform")

        # camera の position が画面のどこに対応するか(anchor の位置)を示す印
        self._marker: Text = self.add_gameobject(
            Text,
            position=(0.02, 0.04),
            scale=(1, 1),
            layer=101,
            text="+",
            size=40,
            color=(255, 230, 0),
            init_active=True,
        )

        self._position_label = self.add_label("-", 0.1, size=20)
        self._view_label = self.add_label("-", 0.15, size=20)

        self._reset()

    def _reset(self) -> None:
        self._camera_transform.position = self.START_POSITION
        self._zoom = 1
        self._camera.zoom = 1
        self._set_anchor(centered=False)

    def _set_anchor(self, centered: bool) -> None:
        self._anchor_centered = centered
        self._camera.anchor = (0.5, 0.5) if centered else (0, 0)
        self._marker.get_component("RectTransform").position = (
            (0.5, 0.5) if centered else (0.02, 0.04)
        )

    def update(self):
        keyboard = self.engine.keyboard
        step = self.MOVE_SPEED * self.engine.delta_time

        if keyboard.pressed("w"):
            self._camera_transform.position.y -= step
        if keyboard.pressed("s"):
            self._camera_transform.position.y += step
        if keyboard.pressed("a"):
            self._camera_transform.position.x -= step
        if keyboard.pressed("d"):
            self._camera_transform.position.x += step

        if keyboard.pressed_once("e"):
            self._zoom = min(self.MAX_ZOOM, self._zoom + 1)
            self._camera.zoom = self._zoom
        if keyboard.pressed_once("q"):
            self._zoom = max(self.MIN_ZOOM, self._zoom - 1)
            self._camera.zoom = self._zoom

        if keyboard.pressed_once("c"):
            self._set_anchor(centered=not self._anchor_centered)

        if keyboard.pressed_once("r"):
            self._reset()

        position = self._camera_transform.position
        self.set_label(
            self._position_label,
            f"camera position: ({position.x:.0f}, {position.y:.0f})",
        )
        self.set_label(
            self._view_label,
            f"zoom: {self._zoom}x   anchor: "
            f"{'center (0.5, 0.5)' if self._anchor_centered else 'top-left (0, 0)'}",
        )

        return super().update()
