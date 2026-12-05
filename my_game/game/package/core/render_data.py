import pygame



class RenderData:
    def __init__(self):
        self._active = False
        self._transform_type = None
        self.surface: pygame.Surface | None = None
        self.position: pygame.Vector2 = pygame.Vector2()
        self.layer: int = 0

    def set_active(self, transform_type):
        self._active = True
        self._transform_type = transform_type