import random
import pygame


WIDTH, HEIGHT = 600, 600
CELL_SIZE = 25
GRID_WIDTH = WIDTH // CELL_SIZE
GRID_HEIGHT = HEIGHT // CELL_SIZE
FPS = 60

BLACK = (10, 10, 10)
WHITE = (245, 245, 245)
GREEN = (34, 197, 94)
DARK_GREEN = (22, 163, 74)
RED = (239, 68, 68)
ORANGE = (249, 115, 22)
BLUE = (37, 99, 235)
GRAY = (51, 65, 85)
LIGHT_GRAY = (148, 163, 184)


class SnakeGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Snake Arcade")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 24)
        self.small_font = pygame.font.SysFont("consolas", 18)
        self.title_font = pygame.font.SysFont("consolas", 46, bold=True)
        self.reset()
        self.load_high_score()

    def reset(self):
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.food = self.spawn_food()
        self.score = 0
        self.game_over = False
        self.paused = False
        self.started = False
        self.move_timer = 0
        self.move_interval = 110

    def load_high_score(self):
        try:
            with open("high_score.txt", "r", encoding="utf-8") as file:
                self.high_score = int(file.read().strip())
        except FileNotFoundError:
            self.high_score = 0

    def save_high_score(self):
        with open("high_score.txt", "w", encoding="utf-8") as file:
            file.write(str(self.high_score))

    def spawn_food(self):
        while True:
            position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if position not in self.snake:
                return position

    def draw_grid(self):
        for x in range(0, WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (WIDTH, y))

    def draw_snake(self):
        for index, segment in enumerate(self.snake):
            rect = pygame.Rect(segment[0] * CELL_SIZE, segment[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            color = GREEN if index == 0 else DARK_GREEN
            pygame.draw.rect(self.screen, color, rect, border_radius=6)
            pygame.draw.rect(self.screen, BLACK, rect, 1, border_radius=6)

    def draw_food(self):
        rect = pygame.Rect(self.food[0] * CELL_SIZE, self.food[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(self.screen, RED, rect, border_radius=6)
        pygame.draw.rect(self.screen, BLACK, rect, 1, border_radius=6)

    def draw_hud(self):
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        high_score_text = self.font.render(f"Best: {self.high_score}", True, WHITE)
        self.screen.blit(score_text, (20, 20))
        self.screen.blit(high_score_text, (WIDTH - high_score_text.get_width() - 20, 20))

    def draw_start_screen(self):
        self.screen.fill(BLACK)
        title = self.title_font.render("SNAKE", True, GREEN)
        subtitle = self.small_font.render("Eat, grow, and survive", True, LIGHT_GRAY)
        help_text = self.small_font.render("Press SPACE to start", True, WHITE)
        controls = self.small_font.render("Arrow keys or WASD to move • P to pause", True, LIGHT_GRAY)
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 180))
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 245))
        self.screen.blit(help_text, (WIDTH // 2 - help_text.get_width() // 2, 320))
        self.screen.blit(controls, (WIDTH // 2 - controls.get_width() // 2, 360))
        pygame.display.flip()

    def draw_game_over(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        game_over_text = self.title_font.render("GAME OVER", True, RED)
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        restart_text = self.small_font.render("Press SPACE to play again", True, WHITE)
        self.screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, 200))
        self.screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 270))
        self.screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, 320))
        pygame.display.flip()

    def handle_input(self, event):
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_q):
                pygame.quit()
                raise SystemExit

            if not self.started:
                if event.key == pygame.K_SPACE:
                    self.started = True
                    self.paused = False
                return

            if self.game_over:
                if event.key == pygame.K_SPACE:
                    self.reset()
                    self.started = True
                return

            if event.key in (pygame.K_UP, pygame.K_w) and self.direction != (0, 1):
                self.next_direction = (0, -1)
            elif event.key in (pygame.K_DOWN, pygame.K_s) and self.direction != (0, -1):
                self.next_direction = (0, 1)
            elif event.key in (pygame.K_LEFT, pygame.K_a) and self.direction != (1, 0):
                self.next_direction = (-1, 0)
            elif event.key in (pygame.K_RIGHT, pygame.K_d) and self.direction != (-1, 0):
                self.next_direction = (1, 0)
            elif event.key == pygame.K_p:
                self.paused = not self.paused

    def move(self):
        if self.paused or self.game_over:
            return

        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        if (
            new_head[0] < 0
            or new_head[0] >= GRID_WIDTH
            or new_head[1] < 0
            or new_head[1] >= GRID_HEIGHT
            or new_head in self.snake[1:]
        ):
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
                self.save_high_score()
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            self.move_interval = max(55, 120 - self.score * 3)
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                self.handle_input(event)

            if not self.started:
                self.draw_start_screen()
                pygame.display.flip()
                self.clock.tick(FPS)
                continue

            if self.paused and not self.game_over:
                self.draw_board()
                pause_text = self.font.render("Paused", True, WHITE)
                self.screen.blit(pause_text, (WIDTH // 2 - pause_text.get_width() // 2, HEIGHT // 2 - 20))
                pygame.display.flip()
                self.clock.tick(FPS)
                continue

            self.draw_board()
            if self.game_over:
                self.draw_game_over()
            pygame.display.flip()
            self.clock.tick(FPS)

            now = pygame.time.get_ticks()
            if now - self.move_timer >= self.move_interval:
                self.move_timer = now
                self.move()

    def draw_board(self):
        self.screen.fill(BLACK)
        self.draw_grid()
        self.draw_food()
        self.draw_snake()
        self.draw_hud()


if __name__ == "__main__":
    game = SnakeGame()
    game.run()
