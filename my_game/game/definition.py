from .app.animation_scene import AnimationScene
from .app.camera_scene import CameraScene
from .app.event_scene import EventScene
from .app.game_scene import GameScene
from .app.input_scene import InputScene
from .app.lifecycle_scene import LifecycleScene
from .app.render_scene import RenderScene
from .app.title_scene import TitleScene
from .app.typing_scene import TypingScene
from .app.ui_scene import UIScene

scenes = [
    TitleScene,
    GameScene,
    InputScene,
    RenderScene,
    CameraScene,
    UIScene,
    EventScene,
    LifecycleScene,
    AnimationScene,
    TypingScene,
]

initial_scene_index = 0

global_values = {
    "settings" : None
}