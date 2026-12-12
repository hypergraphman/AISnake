import os
import sys
import pygame

import pygame

# --- Размеры окна, верхней панели и сетки ---
CELL_SIZE = 30
GRID_WIDTH = 30
GRID_HEIGHT = 20
HUD_HEIGHT = 48

SCREEN_WIDTH = CELL_SIZE * GRID_WIDTH                  # 900
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT + HUD_HEIGHT   # 648

# --- Уровни сложности ---
MAX_FPS = 16
DIFFICULTIES = {
    "easy": {
        "name": "Лёгкий",
        "start_fps": 5,
        "speed_step": 0.2,
        "obstacles": 0,
        "score_multiplier": 1,
    },
    "medium": {
        "name": "Средний",
        "start_fps": 6,
        "speed_step": 0.3,
        "obstacles": 6,
        "score_multiplier": 2,
    },
    "hard": {
        "name": "Сложный",
        "start_fps": 8,
        "speed_step": 0.4,
        "obstacles": 12,
        "score_multiplier": 3,
    },
}

# --- Бонусы ---
BONUS_SPAWN_EVERY = 5
BONUS_POINTS = 5
BONUS_DURATION_MS = 7000

# --- Цветовые темы (Тёмная и Светлая) ---
THEMES = {
    "dark": {
        "bg": (25, 25, 30),
        "hud_bg": (18, 18, 22),
        "grid": (40, 40, 48),
        "text": (240, 240, 245),
        "subtext": (180, 180, 190),
        "accent": (80, 220, 100),
        "overlay": (15, 15, 20, 190),
    },
    "light": {
        "bg": (245, 247, 250),
        "hud_bg": (228, 232, 238),
        "grid": (218, 222, 230),
        "text": (30, 35, 45),
        "subtext": (95, 105, 120),
        "accent": (35, 165, 65),
        "overlay": (235, 238, 245, 205),
    },
}

# --- Цвета игровых спрайтов ---
SNAKE_HEAD_COLOR = (80, 220, 100)
SNAKE_BODY_COLOR = (50, 170, 70)
SNAKE_DEAD_COLOR = (180, 60, 60)
FOOD_COLOR = (220, 60, 60)
BONUS_COLOR = (255, 200, 40)
OBSTACLE_COLOR = (100, 110, 130)

# --- Управление ---
KEY_DIRECTIONS = {
    pygame.K_UP: (0, -1),
    pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_d: (1, 0),
}

# --- Файлы данных (сохраняем БД всегда рядом с .exe или main.py) ---
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_FILE = os.path.join(BASE_DIR, "leaderboard.db")
