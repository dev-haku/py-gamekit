import pygame

from ..package import Animator, Gameobject, Sprite, Transform
from .demo_scene import DemoScene


class SpriteRenderer(Sprite):
    """Animator が "SpriteRenderer" という名前で Sprite を探すため、その別名。

    Animator は get_component("SpriteRenderer") を呼ぶが、framework の
    コンポーネントは Sprite という名前になっている。framework を直すまでの
    間、Animator を動かして確認できるようにする app 側の回避策。
    framework 側が直ったら、この別名は消して Sprite を使う。
    """


def _make_frames(colors) -> list[pygame.Surface]:
    frames = []
    for color in colors:
        surface = pygame.Surface((8, 8))
        surface.fill(color)
        pygame.draw.rect(surface, (255, 255, 255), (0, 0, 8, 8), 1)
        frames.append(surface)
    return frames


class Walker(Gameobject):

    def __init__(self, context):
        super().__init__(context)

        transform: Transform = self.add_component(Transform)
        transform.position = (288, 200)
        transform.scale = (8, 8)
        transform.layer = 1

        frames = _make_frames([(255, 0, 0), (255, 160, 0), (255, 255, 0), (0, 200, 0)])
        self.add_component(SpriteRenderer, surface=frames[0])

        self.animator: Animator = self.add_component(Animator)
        self.animator.add_animation("loop", frames, fps=4, is_loop=True)
        self.animator.add_animation("fast", frames, fps=12, is_loop=True)
        self.animator.add_animation("once", frames, fps=4, is_loop=False)
        self.animator.change_animation("loop", autoplay=True)


class AnimationScene(DemoScene):
    title = "Animator"
    help_lines = (
        "1: loop 4fps  2: loop 12fps  3: play once   SPACE: play/stop",
        "(uses a SpriteRenderer alias, see animation_scene.py)",
    )

    def __init__(self, context):
        super().__init__(context)

        self._walker: Walker = self.add_gameobject(Walker)
        self._status_label = self.add_label("-", 0.2, size=20)

    def update(self):
        keyboard = self.engine.keyboard
        animator = self._walker.animator
        player = animator.animation_player

        for key, name in (("1", "loop"), ("2", "fast"), ("3", "once")):
            if keyboard.pressed_once(key):
                animator.change_animation(name, autoplay=True, force_restart=True)

        if keyboard.pressed_once("space"):
            player.stop() if player.is_playing else player.play()

        self.set_label(
            self._status_label,
            f"animation={player.animation_data.name}  "
            f"frame={player.frame_index}  playing={player.is_playing}",
        )

        return super().update()
