from .demo_scene import DemoScene


class InputScene(DemoScene):
    title = "Input"
    help_lines = (
        "Keyboard.pressed / pressed_once, Mouse position and buttons",
        "Hold WASD / arrows / SPACE, move and click the mouse",
    )

    WATCHED_KEYS = ("w", "a", "s", "d", "up", "down", "left", "right", "space")

    def __init__(self, context):
        super().__init__(context)

        self._once_count = 0

        self._held_label = self.add_label("-", 0.2)
        self._once_label = self.add_label("-", 0.3)
        self._mouse_label = self.add_label("-", 0.45)
        self._button_label = self.add_label("-", 0.55)

    def update(self):
        keyboard = self.engine.keyboard
        mouse = self.engine.mouse

        held = [key for key in self.WATCHED_KEYS if keyboard.pressed(key)]
        self.set_label(self._held_label, "pressed: " + (" ".join(held) or "-"))

        if keyboard.pressed_once("space"):
            self._once_count += 1
        self.set_label(
            self._once_label, f"pressed_once(space): {self._once_count}"
        )

        position = mouse.cursor_position
        self.set_label(
            self._mouse_label, f"mouse: ({position.x:.0f}, {position.y:.0f})"
        )

        buttons = [
            name
            for name, pressed in (
                ("LEFT", mouse.left_pressed()),
                ("MIDDLE", mouse.middle_pressed()),
                ("RIGHT", mouse.right_pressed()),
            )
            if pressed
        ]
        self.set_label(
            self._button_label, "buttons: " + (" ".join(buttons) or "-")
        )

        return super().update()
