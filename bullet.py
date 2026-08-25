import pygame
import random
import math
from settings import *

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, target_pos, damage=25, spread=0):
        super().__init__()
        self.size = 10
        self.damage = damage
        self.image = pygame.Surface((self.size + 4, self.size + 4), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (255, 255, 150, 120), (self.size//2 + 2, self.size//2 + 2), self.size//2 + 2)
        pygame.draw.circle(self.image, YELLOW, (self.size//2 + 2, self.size//2 + 2), self.size//3)

        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)
        self.speed = 11

        direction = pygame.math.Vector2(target_pos[0] - x, target_pos[1] - y)
        if direction.length() > 0:
            direction = direction.normalize()
        else:
            direction = pygame.math.Vector2(1, 0)

        # Додаємо випадковий розкид кута (spread)
        if spread > 0:
            angle = random.uniform(-spread, spread)
            direction = direction.rotate(angle)

        self.direction = direction

    def update(self, walls_group):
        self.pos += self.direction * self.speed
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        for wall in walls_group:
            if self.rect.colliderect(wall.rect):
                self.kill()

        if self.rect.right < 0 or self.rect.left > WIDTH or self.rect.bottom < 0 or self.rect.top > HEIGHT:
            self.kill()