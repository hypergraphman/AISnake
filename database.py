import sqlite3
from datetime import datetime


class LeaderboardDB:
    def __init__(self, db_path="leaderboard.db"):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self):
        """Создаёт таблицу рекордов, если она ещё не существует."""
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_name TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    difficulty TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def add_record(self, player_name, score, difficulty):
        """Добавляет новый результат в таблицу лидеров."""
        clean_name = player_name.strip() or "Игрок"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        with self.conn:
            self.conn.execute(
                "INSERT INTO scores (player_name, score, difficulty, created_at) VALUES (?, ?, ?, ?)",
                (clean_name, score, difficulty, timestamp)
            )

    def get_top_scores(self, limit=5):
        """Возвращает список лучших результатов, отсортированных по убыванию очков."""
        cursor = self.conn.execute(
            "SELECT player_name, score, difficulty, created_at FROM scores ORDER BY score DESC, id ASC LIMIT ?",
            (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_best_score(self):
        """Возвращает максимальный счёт из базы или 0, если записей нет."""
        cursor = self.conn.execute("SELECT MAX(score) AS max_score FROM scores")
        row = cursor.fetchone()
        return row["max_score"] if row and row["max_score"] is not None else 0

    def close(self):
        """Закрывает соединение с базой данных."""
        self.conn.close()
