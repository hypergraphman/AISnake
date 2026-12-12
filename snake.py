import pygame
from settings import CELL_SIZE, GRID_WIDTH, GRID_HEIGHT, HUD_HEIGHT


class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        """Сбрасывает змейку в стартовое положение."""
        self.body = [(10, 10), (9, 10), (8, 10)]
        self.direction = (1, 0)
        self.grow_pending = False
        self.is_dead = False

    @property
    def head(self):
        return self.body[0]

    def change_direction(self, new_dir):
        """Меняет направление, если оно не противоположно текущему."""
        if new_dir != (-self.direction[0], -self.direction[1]):
            self.direction = new_dir
            return True
        return False

    def get_next_head(self):
        """Вычисляет координаты головы на следующем шаге."""
        head_x, head_y = self.head
        dx, dy = self.direction
        return (head_x + dx, head_y + dy)

    def check_collision(self, next_pos, obstacles):
        """Проверяет столкновение со стенами, препятствиями или телом."""
        x, y = next_pos
        if x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT:
            return True
        # Если змейка не растёт на этом ходу, кончик хвоста освободится
        body_to_check = self.body if self.grow_pending else self.body[:-1]
        if next_pos in body_to_check:
            return True
        if next_pos in obstacles:
            return True
        return False

    def move(self, obstacles):
        """Продвигает змейку на одну клетку. Возвращает False при столкновении."""
        next_head = self.get_next_head()
        if self.check_collision(next_head, obstacles):
            self.is_dead = True
            return False

        self.body.insert(0, next_head)
        if self.grow_pending:
            self.grow_pending = False
        else:
            self.body.pop()
        return True

    def grow(self):
        """Помечает, что на текущем ходе хвост удалять не нужно."""
        self.grow_pending = True

    def draw(self, surface, assets):
        """Отрисовывает змейку с градиентом тела от головы к кончику хвоста."""
        total_length = len(self.body)
        for index, (grid_x, grid_y) in enumerate(self.body):
            pos = (grid_x * CELL_SIZE, grid_y * CELL_SIZE + HUD_HEIGHT)
            if index == 0:
                sprite = assets.get_rotated_head(self.direction, self.is_dead)
            else:
                sprite = assets.get_snake_body_sprite(index, total_length, self.is_dead)
            surface.blit(sprite, pos)
