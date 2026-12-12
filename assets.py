import pygame
from settings import (
    CELL_SIZE,
    SNAKE_HEAD_COLOR, SNAKE_BODY_COLOR, SNAKE_DEAD_COLOR,
    FOOD_COLOR, BONUS_COLOR, OBSTACLE_COLOR
)


class AssetManager:
    def __init__(self):
        self.snake_head_frames = [
            self._create_snake_head(tongue=False, dead=False),
            self._create_snake_head(tongue=True, dead=False),
        ]
        self.snake_head_dead = self._create_snake_head(tongue=False, dead=True)
        self._body_cache = {}

        self.food_frames = [
            self._create_apple(FOOD_COLOR, scale_offset=0),
            self._create_apple(FOOD_COLOR, scale_offset=2),
            self._create_apple(FOOD_COLOR, scale_offset=1),
        ]
        self.bonus_frames = [
            self._create_apple(BONUS_COLOR, scale_offset=0, is_golden=True),
            self._create_apple(BONUS_COLOR, scale_offset=3, is_golden=True),
            self._create_apple(BONUS_COLOR, scale_offset=1, is_golden=True),
        ]
        self.obstacle = self._create_obstacle()

    def _create_snake_head(self, tongue=False, dead=False):
        """Рисует спрайт головы змейки (по умолчанию смотрит вправо)."""
        surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        base_color = SNAKE_DEAD_COLOR if dead else SNAKE_HEAD_COLOR
        border_color = (90, 20, 20) if dead else (30, 110, 45)

        # Раздвоенный красный язычок спереди (справа)
        if tongue and not dead:
            pygame.draw.line(surf, (235, 65, 65), (CELL_SIZE - 4, CELL_SIZE // 2), (CELL_SIZE, CELL_SIZE // 2 - 3), 2)
            pygame.draw.line(surf, (235, 65, 65), (CELL_SIZE - 4, CELL_SIZE // 2), (CELL_SIZE, CELL_SIZE // 2 + 3), 2)

        # Основная форма головы со скруглённым носом
        head_rect = pygame.Rect(1, 2, CELL_SIZE - 5, CELL_SIZE - 4)
        pygame.draw.rect(surf, base_color, head_rect, border_radius=8)
        pygame.draw.rect(surf, border_color, head_rect, 2, border_radius=8)

        # Глаза
        eye_x = CELL_SIZE - 11
        for eye_y in (7, CELL_SIZE - 8):
            if dead:
                # Крестики вместо глаз при проигрыше
                pygame.draw.line(surf, (255, 255, 255), (eye_x - 2, eye_y - 2), (eye_x + 2, eye_y + 2), 2)
                pygame.draw.line(surf, (255, 255, 255), (eye_x - 2, eye_y + 2), (eye_x + 2, eye_y - 2), 2)
            else:
                pygame.draw.circle(surf, (255, 255, 255), (eye_x, eye_y), 4)
                pygame.draw.circle(surf, (20, 20, 25), (eye_x + 1, eye_y), 2)

        return surf

    def _create_shaded_body(self, brightness, dead=False):
        """Создаёт сегмент тела змейки с заданной яркостью (от 0.45 до 1.0)."""
        surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        if dead:
            base = (int(180 * brightness), int(60 * brightness), int(60 * brightness))
            inner = (int(215 * brightness), int(95 * brightness), int(95 * brightness))
            border = (95, 25, 25)
        else:
            base = (int(65 * brightness), int(210 * brightness), int(85 * brightness))
            inner = (int(95 * brightness), int(235 * brightness), int(115 * brightness))
            border = (25, 85, 35)

        rect = pygame.Rect(2, 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(surf, base, rect, border_radius=6)
        pygame.draw.rect(surf, border, rect, 2, border_radius=6)

        center_rect = pygame.Rect(7, 7, CELL_SIZE - 14, CELL_SIZE - 14)
        pygame.draw.rect(surf, inner, center_rect, border_radius=4)
        return surf

    def _create_apple(self, color, scale_offset=0, is_golden=False):
        """Рисует кадр анимированного яблока или золотого бонуса."""
        surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        center = (CELL_SIZE // 2, CELL_SIZE // 2 + 2)
        radius = max(6, CELL_SIZE // 2 - 5 + scale_offset)

        # Ореол свечения для золотого бонуса
        if is_golden:
            pygame.draw.circle(surf, (255, 220, 80, 70), center, radius + 3)

        pygame.draw.circle(surf, color, center, radius)

        # Световой блик
        highlight = (255, 255, 220) if is_golden else (255, 160, 160)
        pygame.draw.circle(surf, highlight, (center[0] - radius // 3, center[1] - radius // 3), max(2, radius // 4))

        # Зелёный листик сверху
        leaf_rect = pygame.Rect(CELL_SIZE // 2, 2, 7, 4)
        pygame.draw.ellipse(surf, (80, 210, 90), leaf_rect)
        return surf

    def _create_obstacle(self):
        """Рисует текстурированный каменный блок препятствия."""
        surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        rect = pygame.Rect(1, 1, CELL_SIZE - 2, CELL_SIZE - 2)
        pygame.draw.rect(surf, OBSTACLE_COLOR, rect, border_radius=4)

        # Светлая верхняя/левая фаска и тёмная нижняя/правая для объёма
        pygame.draw.line(surf, (145, 155, 175), (2, 2), (CELL_SIZE - 3, 2), 2)
        pygame.draw.line(surf, (145, 155, 175), (2, 2), (2, CELL_SIZE - 3), 2)
        pygame.draw.line(surf, (60, 68, 82), (2, CELL_SIZE - 3), (CELL_SIZE - 3, CELL_SIZE - 3), 2)
        pygame.draw.line(surf, (60, 68, 82), (CELL_SIZE - 3, 2), (CELL_SIZE - 3, CELL_SIZE - 3), 2)

        # Декоративная трещина на камне
        pygame.draw.line(surf, (70, 78, 92), (8, 9), (15, 16), 2)
        pygame.draw.line(surf, (70, 78, 92), (15, 16), (21, 13), 2)
        return surf

    def get_rotated_head(self, direction, is_dead=False):
        """Возвращает нужный кадр головы, повёрнутый по направлению движения."""
        if is_dead:
            base_surf = self.snake_head_dead
        else:
            # Переключаем кадр каждые 350 мс (анимация язычка)
            frame_idx = (pygame.time.get_ticks() // 350) % len(self.snake_head_frames)
            base_surf = self.snake_head_frames[frame_idx]

        angles = {
            (1, 0): 0,
            (0, -1): 90,
            (-1, 0): 180,
            (0, 1): -90,
        }
        return pygame.transform.rotate(base_surf, angles.get(direction, 0))

    def get_food_frame(self, is_bonus=False):
        """Возвращает текущий кадр анимации пульсации еды."""
        frames = self.bonus_frames if is_bonus else self.food_frames
        speed_ms = 180 if is_bonus else 260
        idx = (pygame.time.get_ticks() // speed_ms) % len(frames)
        return frames[idx]

    def get_snake_body_sprite(self, index, total_length, is_dead=False):
        """Возвращает спрайт сегмента с градиентом пропорционально длине змейки."""
        # Вычисляем долю положения от головы (0.0) до кончика хвоста (1.0)
        ratio = index / max(1, total_length - 1)
        # Плавно снижаем яркость от 1.0 (у головы) до 0.45 (на кончике хвоста)
        brightness = round(1.0 - ratio * 0.55, 2)

        cache_key = (brightness, is_dead)
        if cache_key not in self._body_cache:
            self._body_cache[cache_key] = self._create_shaded_body(brightness, is_dead)
        return self._body_cache[cache_key]