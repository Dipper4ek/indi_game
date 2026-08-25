import pygame
import math
from settings import *
import random

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type="red"):
        super().__init__()
        self.enemy_type = enemy_type

        if enemy_type == "orange":
            self.base_w, self.base_h = 22, 22
            self.color = ORANGE
            self.speed = 3.5
            self.max_hp = 50
            self.damage = 1
        elif enemy_type == "blue":
            self.base_w, self.base_h = 40, 40
            self.color = BLUE
            self.speed = 1.2
            self.max_hp = 300
            self.damage = 3
        else:
            self.base_w, self.base_h = 28, 28
            self.color = RED
            self.speed = 2.0
            self.max_hp = 100
            self.damage = 2

        self.hp = self.max_hp
        self.image = pygame.Surface((self.base_w + 10, self.base_h + 10), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))

        self.pos = pygame.math.Vector2(x, y)
        self.knockback_velocity = pygame.math.Vector2(0, 0)

        # Анімаційні параметри
        self.anim_timer = random.uniform(0, 100)
        self.hit_flash_timer = 0

    def animate(self):
        self.anim_timer += 0.2

        # Ефект пульсації (стиснення/розтягнення)
        pulse = math.sin(self.anim_timer) * 0.1
        current_w = int(self.base_w * (1.0 + pulse))
        current_h = int(self.base_h * (1.0 - pulse))

        self.image = pygame.Surface((self.base_w + 12, self.base_h + 12), pygame.SRCALPHA)
        draw_color = WHITE if self.hit_flash_timer > 0 else self.color

        enemy_rect = pygame.Rect((self.base_w + 12 - current_w) // 2, (self.base_h + 12 - current_h) // 2, current_w,
                                 current_h)
        pygame.draw.rect(self.image, draw_color, enemy_rect, border_radius=4)

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= 1

    def draw_hp_bar(self, surface):
        bar_width = self.base_w
        bar_height = 5
        bg_rect = pygame.Rect(self.rect.left + (self.rect.width - bar_width) // 2, self.rect.top - 8, bar_width,
                              bar_height)

        fill_width = max(0, int(bar_width * (self.hp / self.max_hp)))
        fill_rect = pygame.Rect(bg_rect.left, bg_rect.top, fill_width, bar_height)

        pygame.draw.rect(surface, DARK_GRAY, bg_rect)
        color = GREEN if (self.hp / self.max_hp) > 0.4 else RED
        pygame.draw.rect(surface, color, fill_rect)

    def apply_knockback(self, from_pos, force=12):
        from_x = from_pos[0] if isinstance(from_pos, (tuple, list)) else from_pos.x
        from_y = from_pos[1] if isinstance(from_pos, (tuple, list)) else from_pos.y

        direction = pygame.math.Vector2(self.pos.x - from_x, self.pos.y - from_y)
        if direction.length() > 0:
            direction = direction.normalize()
        self.knockback_velocity = direction * force

    def update(self, player_pos, walls_group):
        target_x = player_pos[0] if isinstance(player_pos, (tuple, list)) else player_pos.x
        target_y = player_pos[1] if isinstance(player_pos, (tuple, list)) else player_pos.y

        if self.knockback_velocity.length() > 0.5:
            move_step = self.knockback_velocity
            self.knockback_velocity *= 0.8
        else:
            self.knockback_velocity = pygame.math.Vector2(0, 0)
            direction = pygame.math.Vector2(target_x - self.pos.x, target_y - self.pos.y)
            if direction.length() > 0:
                direction = direction.normalize()
            move_step = direction * self.speed

        self.pos.x += move_step.x
        self.rect.centerx = round(self.pos.x)
        for wall in walls_group:
            if self.rect.colliderect(wall.rect):
                if move_step.x > 0: self.rect.right = wall.rect.left
                if move_step.x < 0: self.rect.left = wall.rect.right
                self.pos.x = self.rect.centerx

        self.pos.y += move_step.y
        self.rect.centery = round(self.pos.y)
        for wall in walls_group:
            if self.rect.colliderect(wall.rect):
                if move_step.y > 0: self.rect.bottom = wall.rect.top
                if move_step.y < 0: self.rect.top = wall.rect.bottom
                self.pos.y = self.rect.centery

        self.animate()

    def take_damage(self, amount):
        self.hp -= amount
        self.hit_flash_timer = 3  # Увімкнути спалах білого кольору на 3 кадри
        if self.hp <= 0:
            self.kill()