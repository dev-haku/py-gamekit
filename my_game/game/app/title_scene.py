from ..package import Scene, Square, Text
from .player import Player


class TitleScene(Scene):

    def __init__(self, context):
        super().__init__(context)

        self.add_gameobject(
            Text,
            position= (0.5,0.5),
            scale= (1,1),
            layer= 0,
            text= "Hello World",
            size= 100,
            color= (255,255,255),
            init_active= True
        )

    def update(self):
        if self.engine.keyboard.pressed_once("space"):
            self.engine.change_scene(1)
        return super().update()
