import pygame
import math
from settings import *
from bullet import Bullet

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.base_size = 32
        self.image = pygame.Surface((self.base_size, self.base_size), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))

        self.pos = pygame.math.Vector2(x, y)
        self.speed = 4
        self.max_hp = 100
        self.hp = self.max_hp
        self.max_shield = 50
        self.shield = self.max_shield
        self.coins = 0

        self.weapons = ["PISTOL", "RIFLE", "SHOTGUN"]
        self.current_weapon_idx = 0

        self.last_shot_time = 0
        self.last_damage_time = 0
        self.anim_frame = 0
        self.is_moving = False
        self.facing_right = True

    def animate(self):
        self.anim_frame += 0.15
        if self.is_moving:
            offset_y = math.sin(self.anim_frame * 2) * 3
            scale_x = 1.0 + math.sin(self.anim_frame * 2) * 0.1
        else:
            offset_y = math.sin(self.anim_frame) * 1.5
            scale_x = 1.0

        w = int(self.base_size * scale_x)
        h = self.base_size

        self.image = pygame.Surface((self.base_size + 6, self.base_size + 6), pygame.SRCALPHA)
        body_rect = pygame.Rect(3, 3 + int(offset_y), w, h)
        pygame.draw.rect(self.image, GREEN, body_rect, border_radius=6)

        eye_x = body_rect.right - 8 if self.facing_right else body_rect.left + 4
        pygame.draw.circle(self.image, WHITE, (eye_x, body_rect.top + 10), 4)
        pygame.draw.circle(self.image, BLACK, (eye_x, body_rect.top + 10), 2)

    def move(self, walls):
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1; self.facing_right = False
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1; self.facing_right = True
        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1

        if keys[pygame.K_1]: self.current_weapon_idx = 0
        if keys[pygame.K_2]: self.current_weapon_idx = 1
        if keys[pygame.K_3]: self.current_weapon_idx = 2

        move_vec = pygame.math.Vector2(dx, dy)
        self.is_moving = move_vec.length() > 0

        if self.is_moving:
            move_vec = move_vec.normalize() * self.speed

        self.pos.x += move_vec.x
        self.rect.centerx = round(self.pos.x)
        for wall in walls:
            if self.rect.colliderect(wall.rect):
                if move_vec.x > 0: self.rect.right = wall.rect.left
                if move_vec.x < 0: self.rect.left = wall.rect.right
                self.pos.x = self.rect.centerx

        self.pos.y += move_vec.y
        self.rect.centery = round(self.pos.y)
        for wall in walls:
            if self.rect.colliderect(wall.rect):
                if move_vec.y > 0: self.rect.bottom = wall.rect.top
                if move_vec.y < 0: self.rect.top = wall.rect.bottom
                self.pos.y = self.rect.centery

    def shoot(self, bullets_group):
        mouse_buttons = pygame.mouse.get_pressed()
        now = pygame.time.get_ticks()


        w_key = self.weapons[self.current_weapon_idx]
        w_stats = WEAPONS[w_key]

        if mouse_buttons[0] and now - self.last_shot_time > w_stats["delay"]:
            self.last_shot_time = now
            mouse_pos = pygame.mouse.get_pos()

            for _ in range(w_stats["bullets"]):
                bullet = Bullet(
                    self.rect.centerx, self.rect.centery, mouse_pos,
                    damage=w_stats["damage"], spread=w_stats["spread"]
                )
                bullets_group.add(bullet)

    def take_damage(self, amount):
        self.last_damage_time = pygame.time.get_ticks()
        if self.shield > 0:
            self.shield -= amount
            if self.shield < 0:
                self.hp += self.shield
                self.shield = 0
        else:
            self.hp -= amount

    def regenerate_shield(self):
        # Відновлення щита після 3 секунд без отримання шкоди
        now = pygame.time.get_ticks()
        if now - self.last_damage_time > 3000 and self.shield < self.max_shield:
            self.shield = min(self.max_shield, self.shield + 0.5)

    def update(self, bullets_group, walls):
        self.move(walls)
        if bullets_group is not None:
            self.shoot(bullets_group)

        self.regenerate_shield()
        self.animate()