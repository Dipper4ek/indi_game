import pygame
import math
from settings import *


class Door(pygame.sprite.Sprite):
    def __init__(self, x, y, target_room, target_pos, label="ДВЕРІ"):
        super().__init__()
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill(PURPLE)
        pygame.draw.rect(self.image, YELLOW, self.image.get_rect(), 3)

        # Гарантуємо правильну позицію rect
        self.rect = self.image.get_rect(topleft=(x, y))
        self.target_room = target_room
        self.target_pos = target_pos
        self.label = label

        font = pygame.font.SysFont("Arial", 10, bold=True)
        text_surf = font.render(label, True, WHITE)
        text_rect = text_surf.get_rect(center=(TILE_SIZE // 2, TILE_SIZE // 2))
        self.image.blit(text_surf, text_rect)


class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((12, 12), pygame.SRCALPHA)
        pygame.draw.circle(self.image, GOLD, (6, 6), 6)
        pygame.draw.circle(self.image, YELLOW, (6, 6), 4)
        self.rect = self.image.get_rect(center=(x, y))
        self.anim_timer = 0

    def update(self):
        self.anim_timer += 0.1
        offset_y = math.sin(self.anim_timer) * 0.5
        self.rect.y += int(offset_y)


class Furniture(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, color, label):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill(color)
        pygame.draw.rect(self.image, WHITE, self.image.get_rect(), 2)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.label = label

        font = pygame.font.SysFont("Arial", 11, bold=True)
        text_surf = font.render(label, True, WHITE)
        text_rect = text_surf.get_rect(center=(width // 2, height // 2))
        self.image.blit(text_surf, text_rect)