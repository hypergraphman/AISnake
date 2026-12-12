import pygame
from settings import (
    CELL_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT, HUD_HEIGHT,
    DIFFICULTIES, THEMES,
    SNAKE_DEAD_COLOR, BONUS_COLOR
)

class UI:
    def __init__(self, screen):
        self.screen = screen
        self.score_font = pygame.font.SysFont("arial", 22, bold=True)
        self.title_font = pygame.font.SysFont("arial", 46, bold=True)
        self.info_font = pygame.font.SysFont("arial", 24)
        self.table_font = pygame.font.SysFont("arial", 20)

        self.bulb_rect = pygame.Rect(SCREEN_WIDTH - 46, 6, 36, 36)

    def draw_bulb_button(self, theme_name, can_toggle):
        """Рисует кнопку-лампочку в правом верхнем углу."""
        theme = THEMES[theme_name]
        is_light = theme_name == "light"

        btn_bg = (210, 215, 225) if is_light else (35, 35, 45)
        pygame.draw.rect(self.screen, btn_bg, self.bulb_rect, border_radius=8)
        if can_toggle:
            pygame.draw.rect(self.screen, theme["accent"], self.bulb_rect, 2, border_radius=8)

        cx, cy = self.bulb_rect.centerx, self.bulb_rect.centery - 2

        if is_light:
            bulb_color = (255, 200, 30)
            pygame.draw.circle(self.screen, bulb_color, (cx, cy), 8)
            pygame.draw.rect(self.screen, (110, 115, 125), (cx - 4, cy + 7, 8, 5), border_radius=2)
            for dx, dy in [(-12, 0), (12, 0), (0, -12), (-9, -9), (9, -9)]:
                pygame.draw.line(self.screen, bulb_color, (cx + dx // 2, cy + dy // 2), (cx + dx, cy + dy), 2)
        else:
            bulb_color = (120, 125, 135)
            pygame.draw.circle(self.screen, bulb_color, (cx, cy), 8, 2)
            pygame.draw.rect(self.screen, (90, 95, 105), (cx - 4, cy + 7, 8, 5), border_radius=2)

    def draw_top_bar(self, theme_name, can_toggle, hud_text=""):
        """Отрисовывает верхнюю панель статуса за пределами игрового поля."""
        theme = THEMES[theme_name]
        bar_rect = pygame.Rect(0, 0, SCREEN_WIDTH, HUD_HEIGHT)
        pygame.draw.rect(self.screen, theme["hud_bg"], bar_rect)
        pygame.draw.line(self.screen, theme["grid"], (0, HUD_HEIGHT - 1), (SCREEN_WIDTH, HUD_HEIGHT - 1), 2)

        if hud_text:
            score_surf = self.score_font.render(hud_text, True, theme["text"])
            self.screen.blit(score_surf, (15, 11))

        self.draw_bulb_button(theme_name, can_toggle)

    def draw_grid(self, theme_name):
        """Отрисовывает сетку игрового поля строго под верхней панелью."""
        grid_color = THEMES[theme_name]["grid"]
        for x in range(0, SCREEN_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, grid_color, (x, HUD_HEIGHT), (x, SCREEN_HEIGHT))
        for y in range(HUD_HEIGHT, SCREEN_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, grid_color, (0, y), (SCREEN_WIDTH, y))

    def draw_menu(self, difficulty_keys, selected_index, top_scores, theme_name):
        """Отрисовывает стартовый экран выбора сложности и таблицу лидеров."""
        theme = THEMES[theme_name]
        self.draw_top_bar(theme_name, can_toggle=True, hud_text="Нажмите на лампочку справа для смены темы")

        offset = HUD_HEIGHT
        title_surf = self.title_font.render("ЗМЕЙКА", True, theme["accent"])
        subtitle_surf = self.info_font.render("Выберите режим игры:", True, theme["text"])

        self.screen.blit(title_surf, title_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 55)))
        self.screen.blit(subtitle_surf, subtitle_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 105)))

        for idx, key in enumerate(difficulty_keys):
            diff = DIFFICULTIES[key]
            is_selected = idx == selected_index
            prefix = "▶ " if is_selected else "   "
            color = theme["accent"] if is_selected else theme["subtext"]

            label = (
                f"{prefix}{idx + 1}. {diff['name']} "
                f"(x{diff['score_multiplier']} очки, скорость: {diff['start_fps']}, стен: {diff['obstacles']})"
            )
            item_surf = self.info_font.render(label, True, color)
            self.screen.blit(item_surf, item_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 150 + idx * 38)))

        bot_idx = len(difficulty_keys)
        is_bot_selected = selected_index == bot_idx
        bot_prefix = "▶ " if is_bot_selected else "   "
        bot_color = theme["accent"] if is_bot_selected else theme["subtext"]
        bot_surf = self.info_font.render(
            f"{bot_prefix}4. Демо-режим (Компьютер играет сам)", True, bot_color
        )
        self.screen.blit(bot_surf, bot_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 150 + bot_idx * 38)))

        board_title = self.score_font.render("ТОП-5 ЛИДЕРОВ", True, BONUS_COLOR)
        self.screen.blit(board_title, board_title.get_rect(center=(SCREEN_WIDTH // 2, offset + 335)))

        if not top_scores:
            empty_surf = self.table_font.render("Рекордов пока нет — стань первым!", True, theme["subtext"])
            self.screen.blit(empty_surf, empty_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 375)))
        else:
            for rank, row in enumerate(top_scores, start=1):
                line = f"{rank}. {row['player_name']} — {row['score']} очк. ({row['difficulty']})"
                row_color = theme["text"] if rank == 1 else theme["subtext"]
                row_surf = self.table_font.render(line, True, row_color)
                self.screen.blit(row_surf, row_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 370 + (rank - 1) * 28)))

        hint_surf = self.table_font.render(
            "Стрелки + Enter или клавиши 1 / 2 / 3 / 4 для старта", True, theme["subtext"]
        )
        self.screen.blit(hint_surf, hint_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 555)))

    def draw_hud(self, score, high_score, diff_name, multiplier, current_speed, theme_name, can_toggle):
        """Отрисовывает верхнюю панель во время активной партии."""
        hud_text = f"Счёт: {score}  |  Рекорд: {high_score}  |  {diff_name} (x{multiplier}, {current_speed:.1f})"
        self.draw_top_bar(theme_name, can_toggle=can_toggle, hud_text=hud_text)

    def draw_pause(self, theme_name):
        """Отрисовывает экран паузы поверх игрового поля."""
        theme = THEMES[theme_name]
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT - HUD_HEIGHT), pygame.SRCALPHA)
        overlay.fill(theme["overlay"])
        self.screen.blit(overlay, (0, HUD_HEIGHT))

        center_y = HUD_HEIGHT + (SCREEN_HEIGHT - HUD_HEIGHT) // 2
        pause_surf = self.title_font.render("ПАУЗА", True, theme["text"])
        hint_surf = self.info_font.render("ПРОБЕЛ — продолжить   |   M / ESC — в меню", True, theme["subtext"])
        theme_hint = self.table_font.render("(тему можно переключить лампочкой справа сверху)", True, theme["subtext"])

        self.screen.blit(pause_surf, pause_surf.get_rect(center=(SCREEN_WIDTH // 2, center_y - 35)))
        self.screen.blit(hint_surf, hint_surf.get_rect(center=(SCREEN_WIDTH // 2, center_y + 15)))
        self.screen.blit(theme_hint, theme_hint.get_rect(center=(SCREEN_WIDTH // 2, center_y + 55)))

    def draw_game_over(self, score, high_score, player_name, is_saved, theme_name, is_bot=False):
        """Отрисовывает экран окончания игры с вводом имени."""
        theme = THEMES[theme_name]
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT - HUD_HEIGHT), pygame.SRCALPHA)
        overlay.fill(theme["overlay"])
        self.screen.blit(overlay, (0, HUD_HEIGHT))

        offset = HUD_HEIGHT
        title_surf = self.title_font.render("ИГРА ОКОНЧЕНА", True, SNAKE_DEAD_COLOR)
        score_surf = self.info_font.render(
            f"Итоговый счёт: {score}  (Лучший в БД: {high_score})", True, theme["text"]
        )
        self.screen.blit(title_surf, title_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 160)))
        self.screen.blit(score_surf, score_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 220)))

        if score > 0 and not is_saved and not is_bot:
            prompt_surf = self.info_font.render("Введите имя и нажмите ENTER:", True, BONUS_COLOR)
            name_surf = self.title_font.render(f"{player_name}_", True, theme["accent"])
            skip_surf = self.table_font.render("(или нажмите ESC, чтобы пропустить сохранение)", True, theme["subtext"])

            self.screen.blit(prompt_surf, prompt_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 290)))
            self.screen.blit(name_surf, name_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 345)))
            self.screen.blit(skip_surf, skip_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 405)))
        else:
            if is_saved and not is_bot:
                saved_surf = self.info_font.render("Результат сохранён в таблицу лидеров!", True, theme["accent"])
                self.screen.blit(saved_surf, saved_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 290)))

            restart_surf = self.info_font.render("R — играть снова   |   M — в меню", True, theme["text"])
            self.screen.blit(restart_surf, restart_surf.get_rect(center=(SCREEN_WIDTH // 2, offset + 360)))
