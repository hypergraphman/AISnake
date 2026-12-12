from collections import deque
from settings import GRID_WIDTH, GRID_HEIGHT

DIRECTIONS = [(0, -1), (0, 1), (-1, 0), (1, 0)]

class SnakeBot:
    def get_next_direction(self, snake, food_pos, bonus_pos, obstacles):
        """Выбирает безопасный ход с учётом точного положения хвоста."""
        body = list(snake.body)
        target = bonus_pos if bonus_pos is not None else food_pos
        blocked = set(body) | obstacles if snake.grow_pending else set(body[:-1]) | obstacles

        # 1. Проверяем кратчайший путь до цели
        path = self._bfs(body[0], {target}, blocked) if target else None
        if path and len(path) > 1 and self._is_path_safe(body, path[1:], snake.grow_pending, obstacles):
            next_cell = path[1]
            return (next_cell[0] - body[0][0], next_cell[1] - body[0][1])

        # 2. Режим выживания: оцениваем каждый доступный соседний шаг
        best_dir = snake.direction
        best_score = -10**9

        for dx, dy in DIRECTIONS:
            if (dx, dy) == (-snake.direction[0], -snake.direction[1]):
                continue
            next_pos = (body[0][0] + dx, body[0][1] + dy)
            if not self._is_valid(next_pos, blocked):
                continue

            tail_path, space = self._evaluate_move(
                body, next_pos, food_pos, bonus_pos, snake.grow_pending, obstacles
            )
            score = (100000 + len(tail_path) * 5 + space) if tail_path else space

            if score > best_score:
                best_score = score
                best_dir = (dx, dy)

        return best_dir

    def _evaluate_move(self, body, next_pos, food_pos, bonus_pos, grow_pending, obstacles):
        """Симулирует один шаг и возвращает (путь_к_хвосту, свободное_пространство)."""
        will_grow = (next_pos == food_pos) or (bonus_pos is not None and next_pos == bonus_pos)
        grew_now = will_grow or grow_pending

        sim_body = [next_pos] + (body if grew_now else body[:-1])
        sim_tail = sim_body[-1]
        sim_blocked = set(sim_body) | obstacles

        if grew_now:
            targets = {(sim_tail[0] + dx, sim_tail[1] + dy) for dx, dy in DIRECTIONS}
            tail_path = self._bfs(next_pos, targets, sim_blocked)
        else:
            tail_path = self._bfs(next_pos, {sim_tail}, sim_blocked - {sim_tail})

        space = self._count_free_cells(next_pos, sim_blocked)
        return tail_path, space

    def _is_path_safe(self, initial_body, steps, initial_grow, obstacles):
        """Симулирует движение по всему пути до еды и проверяет выход к хвосту."""
        sim_body = list(initial_body)
        grow = initial_grow

        for idx, step in enumerate(steps):
            sim_body.insert(0, step)
            if grow:
                grow = False
            elif idx < len(steps) - 1:
                sim_body.pop()

        head, tail = sim_body[0], sim_body[-1]
        future_blocked = set(sim_body) | obstacles
        targets = {(tail[0] + dx, tail[1] + dy) for dx, dy in DIRECTIONS}
        return self._bfs(head, targets, future_blocked) is not None

    def _is_valid(self, pos, blocked):
        x, y = pos
        return 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT and pos not in blocked

    def _bfs(self, start, targets, blocked):
        """Находит кратчайший путь от start до любой из клеток в множестве targets."""
        if start in targets:
            return [start]
        queue = deque([[start]])
        visited = {start}

        while queue:
            path = queue.popleft()
            cx, cy = path[-1]
            for dx, dy in DIRECTIONS:
                next_pos = (cx + dx, cy + dy)
                if self._is_valid(next_pos, blocked) and next_pos not in visited:
                    new_path = path + [next_pos]
                    if next_pos in targets:
                        return new_path
                    visited.add(next_pos)
                    queue.append(new_path)
        return None

    def _count_free_cells(self, start, blocked):
        queue = deque([start])
        visited = {start}

        while queue:
            cx, cy = queue.popleft()
            for dx, dy in DIRECTIONS:
                next_pos = (cx + dx, cy + dy)
                if self._is_valid(next_pos, blocked) and next_pos not in visited:
                    visited.add(next_pos)
                    queue.append(next_pos)
        return len(visited)
