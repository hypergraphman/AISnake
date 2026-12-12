import unittest
import pygame
from settings import GRID_WIDTH, GRID_HEIGHT, BONUS_DURATION_MS
from snake import Snake
from food import Food, BonusFood
from obstacles import Obstacles


class TestSnake(unittest.TestCase):
    def setUp(self):
        self.snake = Snake()

    def test_initial_state(self):
        """Проверяем стартовую позицию, длину и направление змейки."""
        self.assertEqual(len(self.snake.body), 3)
        self.assertEqual(self.snake.head, (10, 10))
        self.assertEqual(self.snake.direction, (1, 0))
        self.assertFalse(self.snake.is_dead)

    def test_move_forward(self):
        """Змейка должна сдвинуться на 1 клетку вправо и сохранить длину."""
        moved = self.snake.move(obstacles=set())
        self.assertTrue(moved)
        self.assertEqual(self.snake.head, (11, 10))
        self.assertEqual(len(self.snake.body), 3)

    def test_prevent_180_turn(self):
        """Нельзя мгновенно развернуться в противоположную сторону."""
        changed = self.snake.change_direction((-1, 0))
        self.assertFalse(changed)
        self.assertEqual(self.snake.direction, (1, 0))

    def test_valid_turn(self):
        """Поворот на 90 градусов должен срабатывать."""
        changed = self.snake.change_direction((0, -1))
        self.assertTrue(changed)
        self.assertEqual(self.snake.direction, (0, -1))

    def test_grow(self):
        """После вызова grow() длина змейки увеличивается на 1 при следующем ходе."""
        self.snake.grow()
        self.snake.move(obstacles=set())
        self.assertEqual(len(self.snake.body), 4)

    def test_wall_collision(self):
        """Выход за границы поля должен фиксировать смерть змейки."""
        self.snake.body = [(GRID_WIDTH - 1, 5), (GRID_WIDTH - 2, 5)]
        self.snake.direction = (1, 0)
        moved = self.snake.move(obstacles=set())
        self.assertFalse(moved)
        self.assertTrue(self.snake.is_dead)

    def test_self_collision(self):
        """Врезание головы в собственный хвост должно останавливать игру."""
        # Формируем змейку, свернувшуюся буквой П
        self.snake.body = [(5, 5), (6, 5), (6, 6), (5, 6), (4, 6)]
        self.snake.direction = (0, 1)  # Движение вниз прямо в сегмент (5, 6)
        moved = self.snake.move(obstacles=set())
        self.assertFalse(moved)
        self.assertTrue(self.snake.is_dead)

    def test_obstacle_collision(self):
        """Столкновение с препятствием должно убивать змейку."""
        obstacles = {(11, 10)}
        moved = self.snake.move(obstacles=obstacles)
        self.assertFalse(moved)
        self.assertTrue(self.snake.is_dead)


class TestFoodAndObstacles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_food_spawns_only_on_free_cells(self):
        """Еда не должна появляться на занятых клетках."""
        food = Food()
        # Оставляем свободной только одну клетку (0, 0) на всём поле
        all_cells = {(x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT)}
        occupied = all_cells - {(0, 0)}

        food.spawn(occupied)
        self.assertEqual(food.position, (0, 0))

    def test_bonus_food_expiration(self):
        """Золотой бонус должен исчезать по истечении таймера."""
        bonus = BonusFood()
        bonus.spawn(occupied_cells=set())
        self.assertTrue(bonus.active)

        # Имитируем, что бонус появился раньше, чем лимит времени
        bonus.spawn_time = pygame.time.get_ticks() - (BONUS_DURATION_MS + 100)
        bonus.update()
        self.assertFalse(bonus.active)

    def test_obstacles_generation_and_safe_zone(self):
        """Препятствия должны генерироваться в нужном количестве и не задевать старт."""
        snake = Snake()
        obstacles = Obstacles()
        obstacles.generate(snake.body, count=15)

        self.assertEqual(len(obstacles.cells), 15)
        # Проверяем, что ни одна стена не попала на тело змейки или прямо перед ней
        for cell in snake.body:
            self.assertNotIn(cell, obstacles.cells)
        self.assertNotIn((11, 10), obstacles.cells)


if __name__ == "__main__":
    unittest.main()
