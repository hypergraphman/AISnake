import pygame
import random
from settings import CELL_SIZE, GRID_WIDTH, GRID_HEIGHT, HUD_HEIGHT


class Obstacles:
    def __init__(self):
        self.cells = set()

    def generate(self, snake_body, count):
        """Генерирует заданное количество препятствий вдали от старта змейки."""
        self.cells.clear()
        if count <= 0:
            return

        safe_zone = set(snake_body)
        for x in range(5, 18):
            safe_zone.add((x, 10))

        while len(self.cells) < count:
            pos = (
                random.randint(1, GRID_WIDTH - 2),
                random.randint(2, GRID_HEIGHT - 2)
            )
            if pos not in safe_zone and pos not in self.cells:
                self.cells.add(pos)

    def draw(self, surface, assets):
        """Отрисовывает текстурированные блоки препятствий."""
        for grid_x, grid_y in self.cells:
            pos = (grid_x * CELL_SIZE, grid_y * CELL_SIZE + HUD_HEIGHT)
            surface.blit(assets.obstacle, pos)
