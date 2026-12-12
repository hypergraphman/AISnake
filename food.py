import pygame
import random
from settings import CELL_SIZE, GRID_WIDTH, GRID_HEIGHT, HUD_HEIGHT, BONUS_COLOR, BONUS_DURATION_MS



class Food:
    def __init__(self):
        self.position = (0, 0)

    def spawn(self, occupied_cells):
        """Размещает обычную еду в случайной свободной клетке."""
        while True:
            pos = (
                random.randint(0, GRID_WIDTH - 1),
                random.randint(0, GRID_HEIGHT - 1)
            )
            if pos not in occupied_cells:
                self.position = pos
                break

    def draw(self, surface, assets):
        """Отрисовывает анимированное яблоко."""
        pos = (self.position[0] * CELL_SIZE, self.position[1] * CELL_SIZE + HUD_HEIGHT)
        surface.blit(assets.get_food_frame(is_bonus=False), pos)


class BonusFood:
    def __init__(self):
        self.position = None
        self.spawn_time = 0

    @property
    def active(self):
        return self.position is not None

    def spawn(self, occupied_cells):
        """Активирует золотой бонус на свободной клетке."""
        while True:
            pos = (
                random.randint(0, GRID_WIDTH - 1),
                random.randint(0, GRID_HEIGHT - 1)
            )
            if pos not in occupied_cells:
                self.position = pos
                self.spawn_time = pygame.time.get_ticks()
                break

    def clear(self):
        """Убирает бонус с поля."""
        self.position = None

    def update(self):
        """Проверяет, не истёк ли таймер жизни бонуса."""
        if self.active:
            elapsed = pygame.time.get_ticks() - self.spawn_time
            if elapsed >= BONUS_DURATION_MS:
                self.clear()

    def draw(self, surface, assets):
        """Отрисовывает золотой бонус и полоску оставшегося времени над ним."""
        if not self.active:
            return

        grid_x, grid_y = self.position
        pos = (grid_x * CELL_SIZE, grid_y * CELL_SIZE + HUD_HEIGHT)
        surface.blit(assets.get_food_frame(is_bonus=True), pos)

        elapsed = pygame.time.get_ticks() - self.spawn_time
        ratio = max(0.0, 1.0 - elapsed / BONUS_DURATION_MS)
        bar_width = int((CELL_SIZE - 4) * ratio)
        bar_rect = pygame.Rect(grid_x * CELL_SIZE + 2, grid_y * CELL_SIZE + HUD_HEIGHT - 5, bar_width, 3)
        pygame.draw.rect(surface, BONUS_COLOR, bar_rect)
