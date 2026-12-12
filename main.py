import pygame
import sys
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, MAX_FPS, DIFFICULTIES,
    BONUS_SPAWN_EVERY, BONUS_POINTS, THEMES, KEY_DIRECTIONS, DB_FILE
)
from snake import Snake
from food import Food, BonusFood
from obstacles import Obstacles
from sounds import SoundManager
from ui import UI
from database import LeaderboardDB
from assets import AssetManager
from bot import SnakeBot


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Змейка")
        self.clock = pygame.time.Clock()

        self.db = LeaderboardDB(DB_FILE)
        self.ui = UI(self.screen)
        self.assets = AssetManager()
        self.snake = Snake()
        self.obstacles = Obstacles()
        self.food = Food()
        self.bonus_food = BonusFood()
        self.sounds = SoundManager()
        self.bot = SnakeBot()

        self.difficulty_keys = ["easy", "medium", "hard"]
        self.selected_index = 1
        self.current_diff = DIFFICULTIES["medium"]

        self.score = 0
        self.apples_eaten = 0
        self.high_score = self.db.get_best_score()
        self.top_scores = self.db.get_top_scores(limit=5)

        self.in_menu = True
        self.game_over = False
        self.paused = False
        self.is_bot_mode = False
        self.pause_start_time = 0
        self.player_name = ""
        self.score_saved = False
        self.theme = "dark"

    def refresh_leaderboard(self):
        self.high_score = self.db.get_best_score()
        self.top_scores = self.db.get_top_scores(limit=5)

    def get_current_fps(self):
        return min(MAX_FPS, self.current_diff["start_fps"] + self.apples_eaten * self.current_diff["speed_step"])

    def get_occupied_cells(self):
        occupied = set(self.snake.body) | self.obstacles.cells
        if self.food.position:
            occupied.add(self.food.position)
        if self.bonus_food.active:
            occupied.add(self.bonus_food.position)
        return occupied

    def add_score(self, base_points):
        self.score += base_points * self.current_diff["score_multiplier"]
        if self.score > self.high_score:
            self.high_score = self.score

    def start_game(self, diff_key, is_bot=False):
        self.sounds.play("select")
        self.is_bot_mode = is_bot
        self.current_diff = DIFFICULTIES[diff_key]
        self.snake.reset()
        self.obstacles.generate(self.snake.body, self.current_diff["obstacles"])
        self.bonus_food.clear()
        self.food.spawn(self.get_occupied_cells())
        self.score = 0
        self.apples_eaten = 0
        self.game_over = False
        self.paused = False
        self.in_menu = False
        self.score_saved = False

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.pause_start_time = pygame.time.get_ticks()
        elif self.bonus_food.active:
            self.bonus_food.spawn_time += pygame.time.get_ticks() - self.pause_start_time

    def exit_to_menu(self):
        self.sounds.play("select")
        self.paused = False
        self.game_over = False
        self.bonus_food.clear()
        self.refresh_leaderboard()
        self.in_menu = True

    def handle_events(self):
        can_change_direction = True
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if (self.in_menu or self.paused) and self.ui.bulb_rect.collidepoint(event.pos):
                    self.theme = "light" if self.theme == "dark" else "dark"
                    self.sounds.play("select")

            if event.type == pygame.KEYDOWN:
                if self.in_menu:
                    total = len(self.difficulty_keys) + 1
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.selected_index = (self.selected_index - 1) % total
                        self.sounds.play("select")
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.selected_index = (self.selected_index + 1) % total
                        self.sounds.play("select")
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if self.selected_index < len(self.difficulty_keys):
                            self.start_game(self.difficulty_keys[self.selected_index], is_bot=False)
                        else:
                            self.start_game("hard", is_bot=True)
                    elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                        idx = event.key - pygame.K_1
                        self.selected_index = idx
                        self.start_game(self.difficulty_keys[idx], is_bot=False)
                    elif event.key == pygame.K_4:
                        self.selected_index = 3
                        self.start_game("hard", is_bot=True)

                elif self.game_over:
                    if self.score > 0 and not self.score_saved and not self.is_bot_mode:
                        if event.key == pygame.K_RETURN:
                            self.db.add_record(self.player_name, self.score, self.current_diff["name"])
                            self.score_saved = True
                            self.refresh_leaderboard()
                            self.sounds.play("bonus")
                        elif event.key == pygame.K_ESCAPE:
                            self.score_saved = True
                        elif event.key == pygame.K_BACKSPACE:
                            self.player_name = self.player_name[:-1]
                        elif len(self.player_name) < 15 and event.unicode.isprintable() and event.unicode != " ":
                            self.player_name += event.unicode
                    else:
                        if event.key == pygame.K_r:
                            diff_key = "hard" if self.is_bot_mode else self.difficulty_keys[self.selected_index]
                            self.start_game(diff_key, is_bot=self.is_bot_mode)
                        elif event.key == pygame.K_m:
                            self.exit_to_menu()

                else:
                    if event.key == pygame.K_SPACE:
                        self.toggle_pause()
                    elif event.key == pygame.K_ESCAPE or (self.paused and event.key == pygame.K_m):
                        self.exit_to_menu()
                    elif not self.paused and not self.is_bot_mode and can_change_direction and event.key in KEY_DIRECTIONS:
                        if self.snake.change_direction(KEY_DIRECTIONS[event.key]):
                            can_change_direction = False
        return True

    def update(self):
        if self.in_menu or self.game_over or self.paused:
            return

        if self.is_bot_mode:
            bonus_pos = self.bonus_food.position if self.bonus_food.active else None
            bot_dir = self.bot.get_next_direction(self.snake, self.food.position, bonus_pos, self.obstacles.cells)
            self.snake.change_direction(bot_dir)

        self.bonus_food.update()

        if not self.snake.move(self.obstacles.cells):
            self.sounds.play("crash")
            self.game_over = True
            return

        if self.snake.head == self.food.position:
            self.sounds.play("eat")
            self.apples_eaten += 1
            self.add_score(1)
            self.snake.grow()
            self.food.spawn(self.get_occupied_cells())
            if self.apples_eaten % BONUS_SPAWN_EVERY == 0 and not self.bonus_food.active:
                self.bonus_food.spawn(self.get_occupied_cells())

        if self.bonus_food.active and self.snake.head == self.bonus_food.position:
            self.sounds.play("bonus")
            self.add_score(BONUS_POINTS)
            self.snake.grow()
            self.bonus_food.clear()

    def draw(self):
        self.screen.fill(THEMES[self.theme]["bg"])
        self.ui.draw_grid(self.theme)

        if self.in_menu:
            self.ui.draw_menu(self.difficulty_keys, self.selected_index, self.top_scores, self.theme)
        else:
            self.obstacles.draw(self.screen, self.assets)
            self.food.draw(self.screen, self.assets)
            self.bonus_food.draw(self.screen, self.assets)
            self.snake.draw(self.screen, self.assets)

            diff_label = f"{self.current_diff['name']} [БОТ]" if self.is_bot_mode else self.current_diff["name"]
            self.ui.draw_hud(
                self.score, self.high_score, diff_label,
                self.current_diff["score_multiplier"], self.get_current_fps(),
                self.theme, can_toggle=self.paused
            )
            if self.paused:
                self.ui.draw_pause(self.theme)
            elif self.game_over:
                self.ui.draw_game_over(
                    self.score, self.high_score, self.player_name,
                    self.score_saved, self.theme, is_bot=self.is_bot_mode
                )

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(15 if self.in_menu else self.get_current_fps())

        self.db.close()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
