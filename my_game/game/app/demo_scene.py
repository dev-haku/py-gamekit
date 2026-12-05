from ..package import Scene, Text


class DemoScene(Scene):
    """全テストシーンの共通基底。ESC でメニュー(scene 0)へ戻る。

    画面上の文字は pygame の既定フォントで描くため、英数字のみ。
    カメラは anchor=(0,0)・zoom=1 にそろえるので、world 座標 = 画面座標になる。
    """

    title: str = "Demo"
    help_lines: tuple[str, ...] = ()
    has_back: bool = True

    def __init__(self, context):
        super().__init__(context)

        camera = self.get_gameobject("Camera")
        camera.anchor = (0, 0)
        camera.zoom = 1

        if self.has_back:
            self.add_label(
                f"{self.title}   (ESC: menu)", 0.04, color=(255, 220, 0)
            )

        last = len(self.help_lines) - 1
        for i, line in enumerate(self.help_lines):
            self.add_label(
                line, 0.96 - 0.05 * (last - i), size=20, color=(170, 170, 170)
            )

    def add_label(
        self,
        text: str,
        y: float,
        x: float = 0.5,
        size: int = 24,
        color: tuple[int, int, int] = (255, 255, 255),
    ) -> Text:
        return self.add_gameobject(
            Text,
            position=(x, y),
            scale=(1, 1),
            layer=100,
            text=text,
            size=size,
            color=color,
            init_active=True,
        )

    @staticmethod
    def set_label(label: Text, text: str) -> None:
        # set_text は毎回サーフェスを作り直すので、変わったときだけ呼ぶ
        if label.text != text:
            label.set_text(text)

    def update(self):
        if self.has_back and self.engine.keyboard.pressed_once("escape"):
            self.engine.change_scene(0)
        return super().update()
