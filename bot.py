from collections import deque
from settings import GRID_WIDTH, GRID_HEIGHT

DIRECTIONS = [(0, -1), (0, 1), (-1, 0), (1, 0)]

class SnakeBot:
    def get_next_direction(self, snake, food_pos, bonus_pos, obstacles):
        """Выбирает безопасный ход с учётом точного положения хвоста."""
        body = list(snake.body)
        target = bonus_pos if bonus_pos is not None else food_pos

        # Клетки, которые гарантированно заняты на следующем ходу
        blocked = set(body) | obstacles if snake.grow_pending else set(body[:-1]) | obstacles

        # 1. Ищем кратчайший путь до цели
        path = self._bfs(body[0], target, blocked)
        if path and len(path) > 1:
            if self._is_path_safe(body, path[1:], snake.grow_pending, obstacles):
                next_cell = path[1]
                return (next_cell[0] - body[0][0], next_cell[1] - body[0][1])

        # 2. Режим выживания: ищем ход, откуда виден хвост и больше свободного пространства
        best_dir = snake.direction
        best_score = -10**9

        for dx, dy in DIRECTIONS:
            if (dx, dy) == (-snake.direction[0], -snake.direction[1]):
                continue
            next_pos = (body[0][0] + dx, body[0][1] + dy)
            if not self._is_valid(next_pos, blocked):
                continue

            will_grow = (next_pos == food_pos) or (bonus_pos is not None and next_pos == bonus_pos)
            grew_now = will_grow or snake.grow_pending

            sim_body = [next_pos] + (body if grew_now else body[:-1])
            sim_tail = sim_body[-1]

            # Если змейка выросла, её новый хвост НЕ сдвинется на следующем ходу — он остаётся препятствием!
            if grew_now:
                sim_blocked = set(sim_body) | obstacles
                # Ищем путь до любой клетки, соседней с хвостом
                tail_path = self._bfs_to_neighbors(next_pos, sim_tail, sim_blocked)
            else:
                sim_blocked = (set(sim_body) | obstacles) - {sim_tail}
                tail_path = self._bfs(next_pos, sim_tail, sim_blocked)

            space = self._count_free_cells(next_pos, set(sim_body) | obstacles)

            if tail_path:
                score = 100000 + len(tail_path) * 5 + space
            else:
                score = space

            if score > best_score:
                best_score = score
                best_dir = (dx, dy)

        return best_dir

    def _is_path_safe(self, initial_body, steps, initial_grow, obstacles):
        """Симулирует движение по всему пути до еды и проверяет, не окажется ли голова в тупике."""
        sim_body = list(initial_body)
        grow = initial_grow

        for idx, step in enumerate(steps):
            is_last_step = (idx == len(steps) - 1)
            sim_body.insert(0, step)
            if grow:
                grow = False
            elif not is_last_step:
                sim_body.pop()

        # После съедания еды на последнем шаге хвост неподвижен, поэтому ищем путь рядом с ним
        head = sim_body[0]
        tail = sim_body[-1]
        future_blocked = set(sim_body) | obstacles
        return self._bfs_to_neighbors(head, tail, future_blocked) is not None

    def _bfs_to_neighbors(self, start, target_cell, blocked):
        """Ищет путь от start до любой свободной клетки, соседней с target_cell."""
        for dx, dy in DIRECTIONS:
            neighbor = (target_cell[0] + dx, target_cell[1] + dy)
            if neighbor == start:
                return [start]
            if self._is_valid(neighbor, blocked):
                path = self._bfs(start, neighbor, blocked)
                if path:
                    return path
        return None

    def _is_valid(self, pos, blocked):
        x, y = pos
        return 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT and pos not in blocked

    def _bfs(self, start, target, blocked):
        if target is None:
            return None
        queue = deque([[start]])
        visited = {start}

        while queue:
            path = queue.popleft()
            current = path[-1]
            if current == target:
                return path

            for dx, dy in DIRECTIONS:
                next_pos = (current[0] + dx, current[1] + dy)
                if self._is_valid(next_pos, blocked) and next_pos not in visited:
                    visited.add(next_pos)
                    queue.append(path + [next_pos])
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
