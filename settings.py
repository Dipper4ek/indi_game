WIDTH = 800
HEIGHT = 600
FPS = 60
TILE_SIZE = 40

# Кольори
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
GREEN = (50, 205, 50)
RED = (220, 20, 60)
ORANGE = (255, 140, 0)
BLUE = (30, 144, 255)
YELLOW = (255, 215, 0)
DARK_GRAY = (40, 40, 40)
PURPLE = (147, 112, 219)
GOLD = (255, 215, 0)
GRAY = (80, 80, 90)
CYAN = (180, 180, 90)
ICE_BLUE = (173, 216, 230)
SAND_YELLOW = (238, 214, 134)
MAGMA_RED = (180, 40, 20)

# Зброя
WEAPONS = {
    "PISTOL": {"name": "Пістолет", "delay": 250, "damage": 25, "spread": 2, "bullets": 1},
    "RIFLE":  {"name": "Автомат",  "delay": 100, "damage": 15, "spread": 8, "bullets": 1},
    "SHOTGUN":{"name": "Дробовик", "delay": 600, "damage": 20, "spread": 15, "bullets": 5}
}

# 10 Рівнів та цілі очок
LEVEL_TARGETS = {
    1: 50,  2: 100, 3: 150, 4: 200, 5: 300,  # Бос 1 на 5 рівні
    6: 350, 7: 400, 8: 450, 9: 500, 10: 600  # Бос 2 і 3 на 8 та 10 рівнях
}

# Біоми підземель (Колір підлоги, Колір стін/колони)
BIOMES = {
    "DUNGEON": {"bg": (30, 30, 35), "wall": DARK_GRAY, "obstacle": (70, 70, 80)},
    "ICE":     {"bg": (200, 230, 245), "wall": (100, 149, 237), "obstacle": ICE_BLUE},
    "DESERT":  {"bg": SAND_YELLOW, "wall": (184, 115, 51), "obstacle": MAGMA_RED}
}