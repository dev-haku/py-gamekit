from .demo_scene import DemoScene


class TitleScene(DemoScene):
    """テストシーンの一覧。数字キーで各シーンへ移る。"""

    title = "PyGamekit Test Game"
    has_back = False

    def __init__(self, context):
        super().__init__(context)

        self.add_label(self.title, 0.1, size=40, color=(255, 220, 0))

        scenes = self.engine.scenes
        count = len(scenes) - 1
        for index in range(1, len(scenes)):
            self.add_label(
                f"{index}: {scenes[index].title}",
                0.25 + 0.55 * (index - 1) / max(1, count - 1),
                size=26,
            )

        self.add_label("Press a number key", 0.92, size=20, color=(170, 170, 170))

    def update(self):
        for index in range(1, len(self.engine.scenes)):
            if self.engine.keyboard.pressed_once(str(index)):
                self.engine.change_scene(index)
        return super().update()
