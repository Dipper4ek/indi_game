import pygame
import random
import math
from settings import *


class NPC(pygame.sprite.Sprite):
    def __init__(self, x, y, name, dialog_text, color=CYAN):
        super().__init__()
        self.image = pygame.Surface((28, 28), pygame.SRCALPHA)
        self.color = color
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)
        self.name = name
        self.dialog_text = dialog_text

        # Рух NPC
        self.speed = 1.2
        self.direction = pygame.math.Vector2(0, 0)
        self.move_timer = 0
        self.is_talking = False

        self.draw_sprite()

    def draw_sprite(self):
        self.image.fill((0, 0, 0, 0))
        pygame.draw.circle(self.image, self.color, (14, 14), 12)
        pygame.draw.circle(self.image, WHITE, (14, 14), 12, 2)
        # Очі NPC
        pygame.draw.circle(self.image, WHITE, (10, 10), 3)
        pygame.draw.circle(self.image, WHITE, (18, 10), 3)
        pygame.draw.circle(self.image, BLACK, (10, 10), 1)
        pygame.draw.circle(self.image, BLACK, (18, 10), 1)

    def update(self, walls):
        # Якщо гравець говорить з NPC — він зупиняється
        if self.is_talking:
            return

        now = pygame.time.get_ticks()
        if now - self.move_timer > random.randint(2000, 4000):
            self.move_timer = now
            # Випадковий вибір напрямку руху або зупинки
            angle = random.choice([0, 90, 180, 270, None])
            if angle is not None:
                self.direction = pygame.math.Vector2(1, 0).rotate(angle)
            else:
                self.direction = pygame.math.Vector2(0, 0)

        # Переміщення та колізія зі стінами
        new_pos = self.pos + self.direction * self.speed
        new_rect = self.rect.copy()
        new_rect.center = (round(new_pos.x), round(new_pos.y))

        collide = any(new_rect.colliderect(w.rect) for w in walls)
        if not collide:
            self.pos = new_pos
            self.rect.center = (round(self.pos.x), round(self.pos.y))
        else:
            self.direction *= -1


class FurnitureDecor(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, color, label="", is_solid=True):
        super().__init__()
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.image.fill(color)
        self.is_solid = is_solid

        if is_solid:
            pygame.draw.rect(self.image, BLACK, self.image.get_rect(), 2)

        if label:
            font = pygame.font.SysFont("Arial", 10, bold=True)
            text_surf = font.render(label, True, WHITE)
            text_rect = text_surf.get_rect(center=(width // 2, height // 2))
            self.image.blit(text_surf, text_rect)

        self.rect = self.image.get_rect(topleft=(x, y))