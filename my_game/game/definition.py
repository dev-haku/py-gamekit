from .app.game_scene import GameScene
from .app.title_scene import TitleScene

scenes = [
    TitleScene,
    GameScene,
]

initial_scene_index = 0

global_values = {
    "settings" : None
}