import pygame
import random
import json
import os

pygame.init()

# =========================
# НАЛАШТУВАННЯ
# =========================

WIDTH = 520
HEIGHT = 720

FPS = 60

GRID_SIZE = 4
CELL_SIZE = 100
GAP = 12

BOARD_X = 40
BOARD_Y = 180

SAVE_FILE = "best_score.json"

# =========================
# КОЛЬОРИ
# =========================

BACKGROUND = (250, 248, 239)
BOARD_COLOR = (187, 173, 160)
EMPTY_CELL = (205, 193, 180)

TEXT_DARK = (119, 110, 101)
TEXT_LIGHT = (249, 246, 242)

BUTTON_COLOR = (143, 122, 102)

TILE_COLORS = {
    2: (238, 228, 218),
    4: (237, 224, 200),
    8: (242, 177, 121),
    16: (245, 149, 99),
    32: (246, 124, 95),
    64: (246, 94, 59),
    128: (237, 207, 114),
    256: (237, 204, 97),
    512: (237, 200, 80),
    1024: (237, 197, 63),
    2048: (237, 194, 46)
}

# =========================
# ВІКНО
# =========================

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2048 Deluxe")

clock = pygame.time.Clock()

# =========================
# ШРИФТИ
# =========================

BIG_FONT = pygame.font.SysFont("arial", 48, bold=True)
FONT = pygame.font.SysFont("arial", 32, bold=True)
SMALL_FONT = pygame.font.SysFont("arial", 24)

# =========================
# КЛАС ПЛИТКИ
# =========================

class Tile:
    def __init__(self, value, row, col):
        self.value = value
        self.row = row
        self.col = col

        self.x = BOARD_X + col * (CELL_SIZE + GAP)
        self.y = BOARD_Y + row * (CELL_SIZE + GAP)

        self.scale = 0.5

    def update(self):
        if self.scale < 1:
            self.scale += 0.08

        if self.scale > 1:
            self.scale = 1

    def draw(self, surface):

        color = TILE_COLORS.get(self.value, (60, 58, 50))

        size = CELL_SIZE * self.scale

        rect = pygame.Rect(
            self.x + (CELL_SIZE - size) / 2,
            self.y + (CELL_SIZE - size) / 2,
            size,
            size
        )

        pygame.draw.rect(surface, color, rect, border_radius=12)

        text_color = TEXT_DARK if self.value <= 4 else TEXT_LIGHT

        if self.value < 100:
            font = FONT
        elif self.value < 1000:
            font = pygame.font.SysFont("arial", 28, bold=True)
        else:
            font = pygame.font.SysFont("arial", 22, bold=True)

        text = font.render(str(self.value), True, text_color)

        text_rect = text.get_rect(center=rect.center)

        surface.blit(text, text_rect)

# =========================
# ГРА
# =========================

class Game2048:

    def __init__(self):

        self.best_score = self.load_best_score()

        self.reset()

    def load_best_score(self):

        if os.path.exists(SAVE_FILE):

            with open(SAVE_FILE, "r") as file:
                return json.load(file).get("best", 0)

        return 0

    def save_best_score(self):

        with open(SAVE_FILE, "w") as file:
            json.dump({"best": self.best_score}, file)

    def reset(self):

        self.board = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]

        self.tiles = []

        self.score = 0

        self.game_over = False

        self.win = False

        self.paused = False

        self.add_tile()
        self.add_tile()

        self.update_tiles()

    def add_tile(self):

        empty = []

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):

                if self.board[r][c] == 0:
                    empty.append((r, c))

        if empty:

            r, c = random.choice(empty)

            value = 4 if random.random() < 0.1 else 2

            self.board[r][c] = value

    def update_tiles(self):

        self.tiles = []

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):

                value = self.board[r][c]

                if value:
                    self.tiles.append(Tile(value, r, c))

    def compress(self, row):

        new_row = [i for i in row if i != 0]

        new_row += [0] * (GRID_SIZE - len(new_row))

        return new_row

    def merge(self, row):

        for i in range(GRID_SIZE - 1):

            if row[i] == row[i + 1] and row[i] != 0:

                row[i] *= 2

                self.score += row[i]

                row[i + 1] = 0

                if row[i] == 2048:
                    self.win = True

        return row

    def move_left(self):

        moved = False

        for r in range(GRID_SIZE):

            original = self.board[r][:]

            row = self.compress(self.board[r])

            row = self.merge(row)

            row = self.compress(row)

            self.board[r] = row

            if original != row:
                moved = True

        return moved

    def reverse(self):

        for r in range(GRID_SIZE):
            self.board[r].reverse()

    def transpose(self):

        self.board = [list(row) for row in zip(*self.board)]

    def move(self, direction):

        if self.game_over or self.paused:
            return

        moved = False

        if direction == "LEFT":

            moved = self.move_left()

        elif direction == "RIGHT":

            self.reverse()

            moved = self.move_left()

            self.reverse()

        elif direction == "UP":

            self.transpose()

            moved = self.move_left()

            self.transpose()

        elif direction == "DOWN":

            self.transpose()

            self.reverse()

            moved = self.move_left()

            self.reverse()

            self.transpose()

        if moved:

            self.add_tile()

            self.update_tiles()

        if self.score > self.best_score:

            self.best_score = self.score

            self.save_best_score()

        self.check_game_over()

    def check_game_over(self):

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):

                if self.board[r][c] == 0:
                    return

                if c < GRID_SIZE - 1:

                    if self.board[r][c] == self.board[r][c + 1]:
                        return

                if r < GRID_SIZE - 1:

                    if self.board[r][c] == self.board[r + 1][c]:
                        return

        self.game_over = True

    def draw_board(self):

        board_rect = pygame.Rect(
            BOARD_X - 10,
            BOARD_Y - 10,
            GRID_SIZE * CELL_SIZE + GAP * 3 + 20,
            GRID_SIZE * CELL_SIZE + GAP * 3 + 20
        )

        pygame.draw.rect(screen, BOARD_COLOR, board_rect, border_radius=16)

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):

                x = BOARD_X + c * (CELL_SIZE + GAP)
                y = BOARD_Y + r * (CELL_SIZE + GAP)

                pygame.draw.rect(
                    screen,
                    EMPTY_CELL,
                    (x, y, CELL_SIZE, CELL_SIZE),
                    border_radius=12
                )

    def draw_ui(self):

        title = BIG_FONT.render("2048", True, TEXT_DARK)

        screen.blit(title, (40, 40))

        score_rect = pygame.Rect(300, 35, 90, 70)
        best_rect = pygame.Rect(400, 35, 90, 70)

        pygame.draw.rect(screen, BOARD_COLOR, score_rect, border_radius=10)
        pygame.draw.rect(screen, BOARD_COLOR, best_rect, border_radius=10)

        score_text = SMALL_FONT.render("SCORE", True, TEXT_LIGHT)
        best_text = SMALL_FONT.render("BEST", True, TEXT_LIGHT)

        screen.blit(score_text, (314, 42))
        screen.blit(best_text, (424, 42))

        score_value = FONT.render(str(self.score), True, TEXT_LIGHT)
        best_value = FONT.render(str(self.best_score), True, TEXT_LIGHT)

        screen.blit(score_value, score_value.get_rect(center=(345, 82)))
        screen.blit(best_value, best_value.get_rect(center=(445, 82)))

        restart_button = pygame.Rect(40, 120, 120, 45)
        pause_button = pygame.Rect(180, 120, 120, 45)

        pygame.draw.rect(screen, BUTTON_COLOR, restart_button, border_radius=10)
        pygame.draw.rect(screen, BUTTON_COLOR, pause_button, border_radius=10)

        restart_text = SMALL_FONT.render("Restart", True, TEXT_LIGHT)
        pause_text = SMALL_FONT.render("Pause", True, TEXT_LIGHT)

        screen.blit(restart_text, restart_text.get_rect(center=restart_button.center))
        screen.blit(pause_text, pause_text.get_rect(center=pause_button.center))

        return restart_button, pause_button

    def draw_overlay(self, text, color):

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        overlay.fill((0, 0, 0, 160))

        screen.blit(overlay, (0, 0))

        message = BIG_FONT.render(text, True, color)

        sub = SMALL_FONT.render("Press R to restart", True, (255, 255, 255))

        screen.blit(message, message.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))

        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))

    def draw(self):

        screen.fill(BACKGROUND)

        restart_button, pause_button = self.draw_ui()

        self.draw_board()

        for tile in self.tiles:

            tile.update()

            tile.draw(screen)

        if self.game_over:
            self.draw_overlay("GAME OVER", (255, 80, 80))

        if self.win:
            self.draw_overlay("YOU WIN!", (255, 215, 0))

        if self.paused:
            self.draw_overlay("PAUSED", (255, 255, 255))

        return restart_button, pause_button

# =========================
# ЗАПУСК
# =========================

game = Game2048()

running = True

while running:

    clock.tick(FPS)

    restart_button, pause_button = game.draw()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_LEFT:
                game.move("LEFT")

            elif event.key == pygame.K_RIGHT:
                game.move("RIGHT")

            elif event.key == pygame.K_UP:
                game.move("UP")

            elif event.key == pygame.K_DOWN:
                game.move("DOWN")

            elif event.key == pygame.K_r:
                game.reset()

            elif event.key == pygame.K_ESCAPE:
                game.paused = not game.paused

        if event.type == pygame.MOUSEBUTTONDOWN:

            mouse_pos = pygame.mouse.get_pos()

            if restart_button.collidepoint(mouse_pos):
                game.reset()

            if pause_button.collidepoint(mouse_pos):
                game.paused = not game.paused

    pygame.display.flip()

pygame.quit()