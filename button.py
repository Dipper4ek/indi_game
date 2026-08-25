import pygame
from settings import *

class Button:
    def __init__(self, x, y, width, height, text, callback, is_locked=False):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.is_locked = is_locked
        self.is_hovered = False
        self.font = pygame.font.SysFont("Arial", 20, bold=True)

    def check_hover(self, mouse_pos):
        if not self.is_locked:
            self.is_hovered = self.rect.collidepoint(mouse_pos)
        else:
            self.is_hovered = False

    def handle_event(self, event):
        if not self.is_locked and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered and self.callback:
                self.callback()

    def draw(self, surface):
        if self.is_locked:
            bg_color = (50, 50, 50)
            text_color = (120, 120, 120)
        else:
            # Використовуємо кольори із settings.py
            bg_color = YELLOW if self.is_hovered else GRAY
            text_color = BLACK if self.is_hovered else WHITE

        pygame.draw.rect(surface, bg_color, self.rect, border_radius=6)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=6)

        text_surf = self.font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)