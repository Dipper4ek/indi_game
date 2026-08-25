import pygame
from settings import *


class Wall(pygame.sprite.Sprite):
    def __init__(self, x, y, color=DARK_GRAY):
        super().__init__()
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill(color)

        # Обводка для кращого вигляду стін
        pygame.draw.rect(self.image, BLACK, self.image.get_rect(), 2)

        self.rect = self.image.get_rect(topleft=(x, y))