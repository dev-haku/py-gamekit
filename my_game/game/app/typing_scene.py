import random
import string

from ..package import Text
from .demo_scene import DemoScene


class FallingWord:
    """落ちてくる 1 つの単語。入力済みの部分(緑)と残り(白)を別の Text で出す。"""

    TYPED_COLOR = (80, 255, 120)
    REST_COLOR = (255, 255, 255)
    TARGET_COLOR = (255, 230, 0)

    def __init__(self, scene: "TypingScene", word: str, center_x: float, y: float):
        self.word = word
        self.progress = 0
        self.center_x = center_x
        self.y = y

        self._scene = scene
        self._rest: Text = scene.add_label(word, 0.5, size=36, color=self.REST_COLOR)
        self._typed: Text = scene.add_label(
            word[:1], 0.5, size=36, color=self.TYPED_COLOR
        )
        self._typed.active = False
        self.layout()

    @property
    def next_char(self) -> str:
        return self.word[self.progress]

    @property
    def is_complete(self) -> bool:
        return self.progress >= len(self.word)

    def advance(self) -> None:
        self.progress += 1
        if not self.is_complete:
            self._typed.set_text(self.word[: self.progress])
            self._typed.active = True
            self._rest.set_text(self.word[self.progress :])

    def set_target(self, is_target: bool) -> None:
        self._rest.set_color(
            self.TARGET_COLOR if is_target else self.REST_COLOR
        )

    def fall(self, distance: float) -> None:
        self.y += distance
        self.layout()

    def layout(self) -> None:
        # 緑と白の 2 つの Text を、1 つの単語に見えるよう左右に並べる
        font = self._rest.font
        total_width = font.size(self.word)[0]
        typed_width = font.size(self.word[: self.progress])[0] if self.progress else 0
        rest_width = font.size(self.word[self.progress :])[0]

        left = self.center_x - total_width / 2
        self._place(self._typed, left + typed_width / 2)
        self._place(self._rest, left + typed_width + rest_width / 2)

    def _place(self, text: Text, center_x: float) -> None:
        screen_w, screen_h = self._scene.engine.screen.get_size()
        text.get_component("RectTransform").position = (
            center_x / screen_w,
            self.y / screen_h,
        )

    def destroy(self) -> None:
        self._typed.destroy()
        self._rest.destroy()


class TypingScene(DemoScene):
    title = "Typing"
    help_lines = (
        "Type the falling words (a-z). The first letter picks a word.",
        "SPACE: start / restart   Miss a word 3 times = game over",
    )

    WORDS = (
        "cat", "dog", "sun", "moon", "star", "code", "game", "pixel", "color",
        "layer", "frame", "score", "level", "input", "event", "scene", "timer",
        "sprite", "camera", "engine", "window", "python", "pygame", "keyboard",
    )

    START_LIVES = 3
    DEAD_LINE_Y = 410
    SPAWN_Y = 75

    def __init__(self, context):
        super().__init__(context)

        self._state = "ready"
        self._words: list[FallingWord] = []
        self._target: FallingWord | None = None

        self._reset_stats()

        self._hud_label = self.add_label("-", 0.1, size=22)
        self._message_label = self.add_label(" ", 0.45, size=32, color=(255, 220, 0))
        self._sub_message_label = self.add_label(" ", 0.55, size=22, color=(200, 200, 200))
        self.add_label("- " * 32, self.DEAD_LINE_Y / 480, size=20, color=(255, 70, 70))

    def _reset_stats(self) -> None:
        self._score = 0
        self._combo = 0
        self._best_combo = 0
        self._lives = self.START_LIVES
        self._correct = 0
        self._misses = 0
        self._spawn_timer = 0.0
        self._words_cleared = 0

    @property
    def _accuracy(self) -> int:
        total = self._correct + self._misses
        return round(100 * self._correct / total) if total else 100

    # --- 状態 ---------------------------------------------------------

    def _start(self) -> None:
        for word in self._words:
            word.destroy()
        self._words.clear()
        self._target = None
        self._reset_stats()
        self._state = "playing"
        self._spawn_word()

    def _game_over(self) -> None:
        self._state = "over"
        self._target = None
        for word in self._words:
            word.destroy()
        self._words.clear()

    # --- 単語 ---------------------------------------------------------

    def _spawn_word(self) -> None:
        in_use = {word.word for word in self._words}
        candidates = [w for w in self.WORDS if w not in in_use]
        self._words.append(
            FallingWord(
                self,
                random.choice(candidates),
                random.randint(130, 510),
                self.SPAWN_Y,
            )
        )

    def _remove_word(self, word: FallingWord) -> None:
        if word is self._target:
            self._target = None
        self._words.remove(word)
        word.destroy()

    @property
    def _fall_speed(self) -> float:
        return 32 + 3 * self._words_cleared  # px/秒。単語を消すほど速くなる

    @property
    def _spawn_interval(self) -> float:
        return max(0.9, 2.4 - 0.08 * self._words_cleared)

    # --- 入力 ---------------------------------------------------------

    def _handle_char(self, char: str) -> None:
        if self._target is None:
            # 先頭の文字が合う単語のうち、一番下のものを狙う
            candidates = [w for w in self._words if w.next_char == char]
            if not candidates:
                self._miss()
                return
            self._target = max(candidates, key=lambda w: w.y)
            self._target.set_target(True)

        if self._target.next_char != char:
            self._miss()
            return

        self._correct += 1
        self._target.advance()

        if self._target.is_complete:
            self._score += len(self._target.word) * (1 + self._combo // 5)
            self._combo += 1
            self._best_combo = max(self._best_combo, self._combo)
            self._words_cleared += 1
            self._remove_word(self._target)

    def _miss(self) -> None:
        self._misses += 1
        self._combo = 0

    def _read_typed_chars(self) -> None:
        keyboard = self.engine.keyboard
        for char in string.ascii_lowercase:
            if keyboard.pressed_once(char):
                self._handle_char(char)

    # --- 毎 tick ------------------------------------------------------

    def _update_playing(self) -> None:
        dt = self.engine.delta_time

        self._read_typed_chars()

        for word in self._words.copy():
            word.fall(self._fall_speed * dt)
            if word.y >= self.DEAD_LINE_Y:
                self._remove_word(word)
                self._lives -= 1
                self._combo = 0
                if self._lives <= 0:
                    self._game_over()
                    return

        self._spawn_timer += dt
        if self._spawn_timer >= self._spawn_interval:
            self._spawn_timer = 0.0
            self._spawn_word()

    def _update_messages(self) -> None:
        self.set_label(
            self._hud_label,
            f"SCORE {self._score}   COMBO {self._combo}   "
            f"LIVES {self._lives}   ACCURACY {self._accuracy}%",
        )

        if self._state == "ready":
            self.set_label(self._message_label, "TYPING GAME")
            self.set_label(self._sub_message_label, "Press SPACE to start")
        elif self._state == "over":
            self.set_label(self._message_label, "GAME OVER")
            self.set_label(
                self._sub_message_label,
                f"score {self._score}   best combo {self._best_combo}   "
                f"SPACE: restart",
            )
        else:
            self.set_label(self._message_label, " ")
            self.set_label(self._sub_message_label, " ")

    def update(self):
        if self._state == "playing":
            self._update_playing()
        elif self.engine.keyboard.pressed_once("space"):
            self._start()

        self._update_messages()
        return super().update()
