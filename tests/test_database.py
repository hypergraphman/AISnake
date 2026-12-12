import unittest
from database import LeaderboardDB


class TestLeaderboardDB(unittest.TestCase):
    def setUp(self):
        """Перед каждым тестом создаём чистую базу данных в оперативной памяти."""
        self.db = LeaderboardDB(db_path=":memory:")

    def tearDown(self):
        """Закрываем соединение после теста."""
        self.db.close()

    def test_empty_leaderboard(self):
        """Новая база должна возвращать пустой список рекордов."""
        records = self.db.get_top_scores(limit=5)
        self.assertEqual(records, [])

    def test_add_and_sort_records(self):
        """Записи должны сортироваться по убыванию очков."""
        self.db.add_record("Анна", 10, "Лёгкий")
        self.db.add_record("Руслан", 35, "Сложный")
        self.db.add_record("Иван", 20, "Средний")

        records = self.db.get_top_scores(limit=5)
        self.assertEqual(len(records), 3)
        self.assertEqual(records[0]["player_name"], "Руслан")
        self.assertEqual(records[0]["score"], 35)
        self.assertEqual(records[1]["player_name"], "Иван")
        self.assertEqual(records[2]["player_name"], "Анна")

    def test_limit_top_scores(self):
        """Метод get_top_scores должен возвращать не больше записей, чем указано в limit."""
        for i in range(10):
            self.db.add_record(f"Игрок_{i}", i * 5, "Средний")

        top_5 = self.db.get_top_scores(limit=5)
        self.assertEqual(len(top_5), 5)
        self.assertEqual(top_5[0]["score"], 45)
        self.assertEqual(top_5[4]["score"], 25)

    def test_get_best_score(self):
        """Метод get_best_score должен возвращать максимальный рекорд или 0."""
        self.assertEqual(self.db.get_best_score(), 0)
        self.db.add_record("Тест1", 12, "Лёгкий")
        self.db.add_record("Тест2", 28, "Средний")
        self.assertEqual(self.db.get_best_score(), 28)


if __name__ == "__main__":
    unittest.main()
