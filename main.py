import pygame
import sys
import random
from settings import *
from player import Player
from enemy import Enemy
from boss import Boss, BossBullet
from wall import Wall
from ui import UI
from button import Button
from interactable import Furniture, Door, Coin
from particle import Particle
from npc import NPC, FurnitureDecor


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Soul Knight Python Edition")
        self.clock = pygame.time.Clock()
        self.running = True

        self.state = "MENU"
        self.current_room = "LOBBY"
        self.unlocked_levels = 1
        self.current_level = 1
        self.score = 0
        self.active_biome = "DUNGEON"

        self.ui = UI()
        self.title_font = pygame.font.SysFont("Arial", 44, bold=True)
        self.font = pygame.font.SysFont("Arial", 22)

        self.player = Player(400, 300)
        self.boss = None

        # Global sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.boss_bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.walls = pygame.sprite.Group()
        self.furniture = pygame.sprite.Group()
        self.doors = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.npcs = pygame.sprite.Group()
        self.decorations = pygame.sprite.Group()

        self.current_dialog = None

        self.SPAWN_ENEMY_EVENT = pygame.USEREVENT + 1
        pygame.time.set_timer(self.SPAWN_ENEMY_EVENT, 1600)

        # 1. Initialize sound mixer
        pygame.mixer.init()

        # 2. Load sound effects
        try:
            self.snd_shoot = pygame.mixer.Sound("sounds/shoot.mp3")
            self.snd_hit = pygame.mixer.Sound("sounds/hit.mp3")
            self.snd_explosion = pygame.mixer.Sound("sounds/explosion.mp3")
            self.snd_click = pygame.mixer.Sound("sounds/click.mp3")
            self.snd_coin = pygame.mixer.Sound("sounds/coin.mp3")
            self.snd_dialog = pygame.mixer.Sound("sounds/dialog.mp3")

            # Set volume levels (from 0.0 to 1.0)
            self.snd_shoot.set_volume(0.3)
            self.snd_hit.set_volume(0.4)
            self.snd_explosion.set_volume(0.6)
            self.snd_click.set_volume(0.5)
            self.snd_coin.set_volume(0.4)
            self.snd_dialog.set_volume(0.5)
        except FileNotFoundError:
            print("Some sound files were not found. The game will run without missing sounds.")
            self.snd_shoot = None
            self.snd_hit = None
            self.snd_explosion = None
            self.snd_click = None
            self.snd_coin = None
            self.snd_dialog = None

        self.init_buttons()

    def play_sound(self, sound):
        """Safe sound execution"""
        if sound:
            sound.play()

    def play_bgm(self, filepath):
        """Start background music"""
        try:
            pygame.mixer.music.load(filepath)
            pygame.mixer.music.set_volume(0.2)
            pygame.mixer.music.play(-1)  # -1 enables infinite looping
        except FileNotFoundError:
            pass

    def init_buttons(self):
        btn_w, btn_h = 220, 45
        cx = WIDTH // 2 - btn_w // 2

        self.menu_buttons = [
            Button(cx, 240, btn_w, btn_h, "LOBBY", lambda: (self.play_sound(self.snd_click), self.enter_hub("LOBBY"))),
            Button(cx, 300, btn_w, btn_h, "QUIT", lambda: (self.play_sound(self.snd_click), self.quit_game()))
        ]
        self.update_level_buttons()

    def update_level_buttons(self):
        self.level_buttons = []
        btn_w, btn_h = 130, 40

        for lvl in range(1, 11):
            col = (lvl - 1) % 2
            row = (lvl - 1) // 2
            x = WIDTH // 2 - 140 + col * 150
            y = 140 + row * 50

            is_locked = lvl > self.unlocked_levels
            is_boss_lvl = lvl in [5, 8, 10]
            label = f"Level {lvl}" + (" 💀" if is_boss_lvl else "")

            btn = Button(x, y, btn_w, btn_h, label, self.create_level_start_callback(lvl), is_locked)
            self.level_buttons.append(btn)

        self.level_buttons.append(Button(WIDTH // 2 - 110, 420, 220, 45, "BACK TO LOBBY",
                                         lambda: (self.play_sound(self.snd_click), self.set_state("HUB"))))

    def create_level_start_callback(self, lvl):
        return lambda: (self.play_sound(self.snd_click), self.start_level(lvl))

    def set_state(self, new_state):
        if new_state == "LEVEL_SELECT":
            self.update_level_buttons()
        self.state = new_state

    def enter_hub(self, room_name):
        self.current_room = room_name
        self.state = "HUB"
        self.load_hub_room(room_name)

    def load_hub_room(self, room_name):
        # Clear all sprite groups when switching rooms
        self.all_sprites.empty()
        self.walls.empty()
        self.furniture.empty()
        self.doors.empty()
        self.coins.empty()
        self.npcs.empty()
        self.decorations.empty()
        self.bullets.empty()
        self.boss_bullets.empty()
        self.enemies.empty()

        self.all_sprites.add(self.player)

        if room_name == "LOBBY":
            self.player.pos = pygame.math.Vector2(400, 300)
            self.player.rect.center = (400, 300)

            rug = FurnitureDecor(250, 200, 300, 200, (60, 40, 70), is_solid=False)
            self.decorations.add(rug)

            table = FurnitureDecor(360, 270, 80, 50, (120, 70, 20), "TABLE")
            chair1 = FurnitureDecor(330, 280, 25, 25, (90, 50, 15), "C")
            chair2 = FurnitureDecor(445, 280, 25, 25, (90, 50, 15), "C")

            for item in [table, chair1, chair2]:
                self.walls.add(item)
                self.all_sprites.add(item)

            door_to_room = Door(400, 100, "MY_ROOM", (400, 420), "ROOM")
            door_to_dungeon = Door(600, 300, "LEVEL_SELECT", (0, 0), "BATTLE")
            self.doors.add(door_to_room, door_to_dungeon)
            self.all_sprites.add(door_to_room, door_to_dungeon)

            npc1 = NPC(200, 200, "Bard", "Welcome to our lobby! Ready for the dungeon?", CYAN)
            npc2 = NPC(600, 400, "Merchant", "Bring more coins and I'll sell you something valuable!", ORANGE)
            self.npcs.add(npc1, npc2)
            self.all_sprites.add(npc1, npc2)

        elif room_name == "MY_ROOM":
            self.player.pos = pygame.math.Vector2(400, 420)
            self.player.rect.center = (400, 420)

            door_to_lobby = Door(400, 500, "LOBBY", (400, 160), "EXIT")
            shop = FurnitureDecor(350, 200, 100, 40, PURPLE, "SHOP")

            self.doors.add(door_to_lobby)
            self.walls.add(shop)
            self.furniture.add(shop)
            self.all_sprites.add(door_to_lobby, shop)

        for x in range(0, WIDTH, TILE_SIZE):
            w1, w2 = Wall(x, 0), Wall(x, HEIGHT - TILE_SIZE)
            self.walls.add(w1, w2)
            self.all_sprites.add(w1, w2)
        for y in range(0, HEIGHT, TILE_SIZE):
            w1, w2 = Wall(0, y), Wall(WIDTH - TILE_SIZE, y)
            self.walls.add(w1, w2)
            self.all_sprites.add(w1, w2)

    def start_level(self, lvl_number):
        self.current_level = lvl_number
        self.score = 0
        self.boss = None

        if lvl_number in [1, 2, 3, 4, 5]:
            self.active_biome = "DUNGEON"
        elif lvl_number in [6, 7, 8]:
            self.active_biome = "ICE"
        else:
            self.active_biome = "DESERT"

        self.all_sprites.empty()
        self.bullets.empty()
        self.boss_bullets.empty()
        self.enemies.empty()
        self.walls.empty()
        self.coins.empty()
        self.npcs.empty()

        wall_color = BIOMES[self.active_biome]["wall"]
        for x in range(0, WIDTH, TILE_SIZE):
            w1, w2 = Wall(x, 0, wall_color), Wall(x, HEIGHT - TILE_SIZE, wall_color)
            self.walls.add(w1, w2)
            self.all_sprites.add(w1, w2)
        for y in range(0, HEIGHT, TILE_SIZE):
            w1, w2 = Wall(0, y, wall_color), Wall(WIDTH - TILE_SIZE, y, wall_color)
            self.walls.add(w1, w2)
            self.all_sprites.add(w1, w2)

        obstacle_color = BIOMES[self.active_biome]["obstacle"]
        num_obstacles = random.randint(4, 8)
        for _ in range(num_obstacles):
            ox = random.randint(3, (WIDTH // TILE_SIZE) - 4) * TILE_SIZE
            oy = random.randint(3, (HEIGHT // TILE_SIZE) - 4) * TILE_SIZE
            obs = Wall(ox, oy, obstacle_color)
            self.walls.add(obs)
            self.all_sprites.add(obs)

        if lvl_number == 5:
            self.boss = Boss(WIDTH // 2, 180, "GOLEM")
        elif lvl_number == 8:
            self.boss = Boss(WIDTH // 2, 180, "FROST")
        elif lvl_number == 10:
            self.boss = Boss(WIDTH // 2, 180, "FIRE")

        if self.boss:
            self.all_sprites.add(self.boss)

        self.player.pos = pygame.math.Vector2(400, 480)
        self.player.hp = self.player.max_hp
        self.player.shield = self.player.max_shield
        self.all_sprites.add(self.player)
        self.state = "PLAYING"

    def check_collisions(self):
        if self.state == "HUB":
            door_hits = pygame.sprite.spritecollide(self.player, self.doors, False)
            for door in door_hits:
                if door.target_room == "LEVEL_SELECT":
                    self.set_state("LEVEL_SELECT")
                else:
                    self.enter_hub(door.target_room)
                    self.player.pos = pygame.math.Vector2(door.target_pos)
                    self.player.rect.center = door.target_pos
                break

            furn_hits = pygame.sprite.spritecollide(self.player, self.furniture, False)
            for furn in furn_hits:
                if furn.label == "SHOP" and self.player.coins >= 30:
                    self.player.coins -= 30
                    self.player.max_hp += 20
                    self.player.hp = self.player.max_hp
                    self.player.pos.y += 20
                    self.player.rect.centery += 20
                    self.play_sound(self.snd_coin)

        elif self.state == "PLAYING":
            # Player bullets hitting enemies
            hits = pygame.sprite.groupcollide(self.bullets, self.enemies, True, False)
            for bullet, enemy_list in hits.items():
                for enemy in enemy_list:
                    enemy.take_damage(bullet.damage)
                    enemy.apply_knockback(bullet.rect.center, force=5)
                    self.play_sound(self.snd_hit)

                    if enemy.hp <= 0:
                        self.score += 10
                        self.play_sound(self.snd_explosion)
                        for _ in range(8):
                            self.all_sprites.add(Particle(enemy.rect.centerx, enemy.rect.centery, RED))
                        if random.random() < 0.5:
                            c = Coin(enemy.rect.centerx, enemy.rect.centery)
                            self.coins.add(c)
                            self.all_sprites.add(c)

            # Bullets hitting boss
            if self.boss and self.boss.alive():
                boss_hits = pygame.sprite.spritecollide(self.boss, self.bullets, True)
                for bullet in boss_hits:
                    self.boss.take_damage(bullet.damage)
                    self.play_sound(self.snd_hit)
                    if self.boss.hp <= 0:
                        self.score += 150
                        self.play_sound(self.snd_explosion)
                        for _ in range(40):
                            self.all_sprites.add(Particle(self.boss.rect.centerx, self.boss.rect.centery, GOLD))

            # Boss bullets hitting player
            player_b_hits = pygame.sprite.spritecollide(self.player, self.boss_bullets, True)
            for b in player_b_hits:
                self.player.take_damage(b.damage)
                self.play_sound(self.snd_hit)

            # Direct enemy contact with player
            player_hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
            for enemy in player_hits:
                self.player.take_damage(enemy.damage)
                enemy.apply_knockback(self.player.rect.center, force=15)
                self.play_sound(self.snd_hit)

            # Picking up coins
            for _ in pygame.sprite.spritecollide(self.player, self.coins, True):
                self.player.coins += 5
                self.play_sound(self.snd_coin)

    def quit_game(self):
        self.running = False

    def spawn_enemy(self):
        if self.state != "PLAYING":
            return
        if self.boss and self.boss.alive() and random.random() > 0.3:
            return

        x = random.randint(80, WIDTH - 80)
        y = random.randint(80, HEIGHT - 80)
        enemy = Enemy(x, y, random.choice(["orange", "red", "blue"]))
        self.enemies.add(enemy)
        self.all_sprites.add(enemy)

    def events(self):
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == "PLAYING":
                    self.play_sound(self.snd_shoot)

            if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
                if self.current_dialog:
                    self.current_dialog = None
                    for npc in self.npcs:
                        npc.is_talking = False
                else:
                    for npc in self.npcs:
                        dist = self.player.pos.distance_to(npc.pos)
                        if dist < 50:
                            npc.is_talking = True
                            self.current_dialog = (npc.name, npc.dialog_text)
                            self.play_sound(self.snd_dialog)
                            break

            if event.type == pygame.QUIT:
                self.running = False

            if event.type == self.SPAWN_ENEMY_EVENT and self.state == "PLAYING":
                self.spawn_enemy()

            if self.state == "MENU":
                for btn in self.menu_buttons:
                    btn.check_hover(mouse_pos)
                    btn.handle_event(event)
            elif self.state == "LEVEL_SELECT":
                for btn in self.level_buttons:
                    btn.check_hover(mouse_pos)
                    btn.handle_event(event)
            elif self.state in ["HUB", "PLAYING"] and event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.play_sound(self.snd_click)
                self.state = "MENU"

    def update(self):
        if self.state == "HUB":
            self.player.update(self.bullets, self.walls)
            self.npcs.update(self.walls)
            self.check_collisions()

        elif self.state == "PLAYING":
            self.player.update(self.bullets, self.walls)
            self.bullets.update(self.walls)
            self.boss_bullets.update(self.walls)
            self.enemies.update(self.player.pos, self.walls)

            if self.boss and self.boss.alive():
                self.boss.update(self.player.pos, self.walls, self.boss_bullets)

            self.check_collisions()

            if self.player.hp <= 0:
                self.enter_hub("LOBBY")
                return

            target = LEVEL_TARGETS.get(self.current_level, 100)
            is_boss_dead = (self.boss is None) or (not self.boss.alive())

            if self.score >= target and is_boss_dead:
                if self.current_level == self.unlocked_levels and self.unlocked_levels < 10:
                    self.unlocked_levels += 1
                self.enter_hub("LOBBY")

    def draw(self):
        bg_color = BIOMES[self.active_biome]["bg"] if self.state == "PLAYING" else BLACK
        self.screen.fill(bg_color)

        if self.state == "MENU":
            title = self.title_font.render("SOUL KNIGHT", True, YELLOW)
            self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 140)))
            for btn in self.menu_buttons:
                btn.draw(self.screen)

        elif self.state == "LEVEL_SELECT":
            title = self.title_font.render("SELECT LEVEL (1-10)", True, WHITE)
            self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 80)))
            for btn in self.level_buttons:
                btn.draw(self.screen)

        elif self.state in ["HUB", "PLAYING"]:
            if self.state == "HUB":
                self.decorations.draw(self.screen)

            self.all_sprites.draw(self.screen)

            if self.state == "HUB":
                for npc in self.npcs:
                    if self.player.pos.distance_to(npc.pos) < 50 and not self.current_dialog:
                        hint_surf = self.font.render("[E]", True, YELLOW)
                        self.screen.blit(hint_surf, (npc.rect.centerx - 10, npc.rect.top - 25))

            if self.state == "PLAYING":
                self.bullets.draw(self.screen)
                self.boss_bullets.draw(self.screen)
                for enemy in self.enemies:
                    enemy.draw_hp_bar(self.screen)
                if self.boss and self.boss.alive():
                    self.boss.draw_hp_bar(self.screen)
                self.ui.display(self.player, self.score, self.current_level)

            self.draw_dialog()

        pygame.display.flip()

    def draw_dialog(self):
        if self.current_dialog:
            name, text = self.current_dialog
            dialog_box = pygame.Rect(100, HEIGHT - 120, WIDTH - 200, 90)
            pygame.draw.rect(self.screen, (20, 20, 30), dialog_box, border_radius=10)
            pygame.draw.rect(self.screen, WHITE, dialog_box, 2, border_radius=10)

            font_name = pygame.font.SysFont("Arial", 16, bold=True)
            font_text = pygame.font.SysFont("Arial", 14)

            name_surf = font_name.render(f"{name}:", True, YELLOW)
            text_surf = font_text.render(text, True, WHITE)
            hint_surf = font_text.render("[E] Continue", True, GRAY)

            self.screen.blit(name_surf, (dialog_box.x + 15, dialog_box.y + 10))
            self.screen.blit(text_surf, (dialog_box.x + 15, dialog_box.y + 35))
            self.screen.blit(hint_surf, (dialog_box.right - 120, dialog_box.bottom - 25))

    def run(self):
        while self.running:
            self.events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()