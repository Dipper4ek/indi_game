import pygame
import random
from settings import *


class Particle(pygame.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        self.size = random.randint(4, 8)
        self.image = pygame.Surface((self.size, self.size))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)

        angle = random.uniform(0, 360)
        speed = random.uniform(2, 6)
        self.dir = pygame.math.Vector2(1, 0).rotate(angle) * speed
        self.lifetime = random.randint(15, 30)

    def update(self):
        self.pos += self.dir
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()