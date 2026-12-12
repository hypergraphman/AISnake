import unittest
from snake import Snake
from bot import SnakeBot

class TestSnakeBot(unittest.TestCase):
    def setUp(self):
        self.snake = Snake()
        self.bot = SnakeBot()

    def test_bot_moves_towards_food(self):
        """Бот должен выбрать направление прямо к яблоку, если путь свободен."""
        self.snake.body = [(10, 10), (9, 10), (8, 10)]
        self.snake.direction = (1, 0)
        food_pos = (10, 7)  # Яблоко строго сверху

        direction = self.bot.get_next_direction(self.snake, food_pos, None, obstacles=set())
        self.assertEqual(direction, (0, -1))

    def test_bot_avoids_obstacle(self):
        """Бот должен обойти стену, стоящую прямо перед головой."""
        self.snake.body = [(10, 10), (9, 10), (8, 10)]
        self.snake.direction = (1, 0)
        obstacles = {(11, 10)}  # Стена прямо по курсу
        food_pos = (15, 10)

        direction = self.bot.get_next_direction(self.snake, food_pos, None, obstacles=obstacles)
        self.assertIn(direction, [(0, -1), (0, 1)])

    def test_bot_prefers_bonus_food(self):
        """Если активен золотой бонус, бот должен приоритетно пойти к нему."""
        self.snake.body = [(10, 10), (9, 10), (8, 10)]
        self.snake.direction = (1, 0)
        food_pos = (10, 15)   # Обычное яблоко снизу
        bonus_pos = (10, 6)   # Золотой бонус сверху

        direction = self.bot.get_next_direction(self.snake, food_pos, bonus_pos, obstacles=set())
        self.assertEqual(direction, (0, -1))

if __name__ == "__main__":
    unittest.main()
