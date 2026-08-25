import pygame
from settings import *

class UI:
    def __init__(self):
        self.display_surface = pygame.display.get_surface()
        self.font = pygame.font.SysFont("Arial", 16, bold=True)

    def draw_bar(self, x, y, current, max_val, color, label):
        bar_width = 160
        bar_height = 18

        bg_rect = pygame.Rect(x, y, bar_width, bar_height)
        pygame.draw.rect(self.display_surface, DARK_GRAY, bg_rect, border_radius=4)

        ratio = current / max_val
        fill_width = int(bar_width * ratio)
        fill_rect = pygame.Rect(x, y, fill_width, bar_height)
        if fill_width > 0:
            pygame.draw.rect(self.display_surface, color, fill_rect, border_radius=4)

        pygame.draw.rect(self.display_surface, WHITE, bg_rect, 2, border_radius=4)

        text_surf = self.font.render(f"{label}: {current}/{max_val}", True, WHITE)
        text_rect = text_surf.get_rect(center=bg_rect.center)
        self.display_surface.blit(text_surf, text_rect)

    def display(self, player, score, current_level):
        target = LEVEL_TARGETS.get(current_level, 100)
        self.draw_bar(20, 20, player.hp, player.max_hp, RED, "HP")
        self.draw_bar(20, 45, player.shield, player.max_shield, BLUE, "SHIELD")

        # Очки
        score_surf = self.font.render(f"Рівень {current_level} | Очки: {score} / {target}", True, YELLOW)
        self.display_surface.blit(score_surf, (20, 75))

        # Монети
        coin_surf = self.font.render(f"🪙 Монети: {player.coins}", True, GOLD)
        self.display_surface.blit(coin_surf, (20, 100))

        # Активна зброя
        current_w_key = player.weapons[player.current_weapon_idx]
        w_name = WEAPONS[current_w_key]["name"]
        w_surf = self.font.render(f"🔫 Зброя [1-3]: {w_name}", True, WHITE)
        self.display_surface.blit(w_surf, (20, 125))