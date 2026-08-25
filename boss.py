import pygame
import math
import random
from settings import *


class Boss(pygame.sprite.Sprite):
    def __init__(self, x, y, boss_type="GOLEM"):
        super().__init__()
        self.boss_type = boss_type
        self.size = 70

        # Налаштування типів босів
        if boss_type == "FROST":
            self.color = BLUE
            self.max_hp = 600
            self.speed = 2.0
            self.name = "Крижаний Гігант"
        elif boss_type == "FIRE":
            self.color = MAGMA_RED
            self.max_hp = 800
            self.speed = 1.5
            self.name = "Вогняний Елементаль"
        else:
            self.color = (100, 100, 100)
            self.max_hp = 500
            self.speed = 2.5
            self.name = "Кам'яний Ґолем"

        self.hp = self.max_hp
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)

        self.attack_timer = 0
        self.attack_cooldown = 120  # Кадри між атаками
        self.hit_flash = 0

    def take_damage(self, amount):
        self.hp -= amount
        self.hit_flash = 3
        if self.hp <= 0:
            self.kill()

    def attack(self, player_pos, boss_bullets_group):
        attack_type = random.choice(["RING", "BURST", "SPIRAL"])

        # 1. Атака круговим залпом (кульове пекло)
        if attack_type == "RING":
            num_bullets = 12
            for i in range(num_bullets):
                angle = (360 / num_bullets) * i
                rad = math.radians(angle)
                dir_vec = pygame.math.Vector2(math.cos(rad), math.sin(rad))
                b = BossBullet(self.rect.centerx, self.rect.centery, dir_vec, speed=5, color=RED)
                boss_bullets_group.add(b)

        # 2. Швидка прицільна черга в гравця
        elif attack_type == "BURST":
            dir_to_player = pygame.math.Vector2(player_pos.x - self.pos.x, player_pos.y - self.pos.y)
            if dir_to_player.length() > 0:
                dir_to_player = dir_to_player.normalize()
            for offset in [-15, 0, 15]:
                b_dir = dir_to_player.rotate(offset)
                b = BossBullet(self.rect.centerx, self.rect.centery, b_dir, speed=7, color=ORANGE)
                boss_bullets_group.add(b)

    def update(self, player_pos, walls_group, boss_bullets_group):
        # Рух у бік гравця
        dir_vec = pygame.math.Vector2(player_pos.x - self.pos.x, player_pos.y - self.pos.y)
        if dir_vec.length() > 0:
            dir_vec = dir_vec.normalize()

        self.pos += dir_vec * self.speed
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        # Таймер атак
        self.attack_timer += 1
        if self.attack_timer >= self.attack_cooldown:
            self.attack_timer = 0
            self.attack(player_pos, boss_bullets_group)

        # Отрисовка боса
        self.image.fill((0, 0, 0, 0))
        draw_color = WHITE if self.hit_flash > 0 else self.color
        pygame.draw.rect(self.image, draw_color, (0, 0, self.size, self.size), border_radius=12)
        pygame.draw.rect(self.image, BLACK, (0, 0, self.size, self.size), 4, border_radius=12)
        if self.hit_flash > 0: self.hit_flash -= 1

    def draw_hp_bar(self, surface):
        # Великий HP бар боса вгорі екрана
        bar_w, bar_h = 400, 20
        x = (WIDTH - bar_w) // 2
        y = 20

        pygame.draw.rect(surface, DARK_GRAY, (x, y, bar_w, bar_h), border_radius=5)
        fill_w = max(0, int(bar_w * (self.hp / self.max_hp)))
        pygame.draw.rect(surface, RED, (x, y, fill_w, bar_h), border_radius=5)
        pygame.draw.rect(surface, WHITE, (x, y, bar_w, bar_h), 2, border_radius=5)

        font = pygame.font.SysFont("Arial", 14, bold=True)
        txt = font.render(f"БОС: {self.name} ({self.hp}/{self.max_hp})", True, WHITE)
        surface.blit(txt, txt.get_rect(center=(WIDTH // 2, y + bar_h // 2)))


class BossBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, direction, speed=6, color=RED):
        super().__init__()
        self.image = pygame.Surface((16, 16), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (8, 8), 8)
        pygame.draw.circle(self.image, WHITE, (8, 8), 4)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)
        self.direction = direction
        self.speed = speed
        self.damage = 15

    def update(self, walls_group):
        self.pos += self.direction * self.speed
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        for wall in walls_group:
            if self.rect.colliderect(wall.rect):
                self.kill()

        if self.rect.right < 0 or self.rect.left > WIDTH or self.rect.bottom < 0 or self.rect.top > HEIGHT:
            self.kill()