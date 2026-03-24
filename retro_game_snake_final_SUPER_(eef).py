import pygame
import random
import sys
from dataclasses import dataclass

# ==========================================================
# 1) ΡΥΘΜΙΣΕΙΣ (εύκολες αλλαγές)
# ==========================================================
CELL = 22
GRID_W, GRID_H = 30, 20
WIDTH, HEIGHT = GRID_W * CELL, GRID_H * CELL

# Βασικά FPS (θα αυξάνεται με τα levels)
BASE_FPS = 8
FPS_STEP = 1          # πόσο αυξάνει κάθε level
LEVEL_EVERY = 5       # κάθε πόσους πόντους ανεβαίνει level

# Χρώματα
BLACK = (12, 12, 14)
GRID_COLOR = (25, 25, 30)

GREEN = (0, 190, 90)
HEAD_GREEN = (0, 235, 120)
EYE_WHITE = (230, 230, 230)
EYE_BLACK = (20, 20, 20)

RED = (220, 60, 60)         # κανονικό φαγητό
GOLD = (235, 200, 60)       # “χρυσό” φαγητό

STONE = (120, 120, 130)
TEXT = (220, 220, 220)
SUBTEXT = (170, 170, 180)

# Κατευθύνσεις
DIRS = {
    "UP": (0, -1),
    "DOWN": (0, 1),
    "LEFT": (-1, 0),
    "RIGHT": (1, 0)
}

KEY_TO_DIR = {
    pygame.K_UP: "UP",
    pygame.K_w: "UP",
    pygame.K_DOWN: "DOWN",
    pygame.K_s: "DOWN",
    pygame.K_LEFT: "LEFT",
    pygame.K_a: "LEFT",
    pygame.K_RIGHT: "RIGHT",
    pygame.K_d: "RIGHT",
}


# ==========================================================
# 2) ΔΟΜΕΣ ΔΕΔΟΜΕΝΩΝ
# ==========================================================
@dataclass
class Settings:
    wrap: bool = False          # τηλεμεταφορά από άκρη σε άκρη
    obstacles: bool = True      # πέτρες
    start_speed: int = BASE_FPS # αρχική ταχύτητα


@dataclass
class GameState:
    snake: list
    direction: tuple
    next_direction: tuple
    food: tuple
    score: int
    level: int
    fps: int
    game_over: bool
    paused: bool
    high_score: int
    obstacles: set
    gold_food: tuple
    gold_timer: int            # frames που μένει το χρυσό


# ==========================================================
# 3) ΒΟΗΘΗΤΙΚΕΣ ΣΥΝΑΡΤΗΣΕΙΣ
# ==========================================================
def cell_rect(pos):
    x, y = pos
    return pygame.Rect(x * CELL, y * CELL, CELL, CELL)


def draw_rounded_cell(screen, color, pos, radius=7, inset=2):
    r = cell_rect(pos).inflate(-inset, -inset)
    pygame.draw.rect(screen, color, r, border_radius=radius)


def draw_grid(screen):
    # λεπτές γραμμές πλέγματος
    for x in range(GRID_W):
        pygame.draw.line(screen, GRID_COLOR, (x * CELL, 0), (x * CELL, HEIGHT))
    for y in range(GRID_H):
        pygame.draw.line(screen, GRID_COLOR, (0, y * CELL), (WIDTH, y * CELL))


def is_opposite(a, b):
    return a[0] == -b[0] and a[1] == -b[1]


def in_bounds(pos):
    x, y = pos
    return 0 <= x < GRID_W and 0 <= y < GRID_H


def wrap_pos(pos):
    x, y = pos
    return (x % GRID_W, y % GRID_H)


def random_empty_cell(occupied: set):
    while True:
        p = (random.randint(0, GRID_W - 1), random.randint(0, GRID_H - 1))
        if p not in occupied:
            return p


def build_occupied_set(state: GameState):
    occ = set(state.snake) | set(state.obstacles)
    if state.food:
        occ.add(state.food)
    if state.gold_food:
        occ.add(state.gold_food)
    return occ


def compute_level(score):
    # level 1 στο 0-4, level 2 στο 5-9, κτλ
    return 1 + (score // LEVEL_EVERY)


def compute_fps(settings: Settings, level):
    return settings.start_speed + (level - 1) * FPS_STEP


def add_obstacles_for_level(state: GameState, settings: Settings):
    """
    Όσο ανεβαίνει το level, προσθέτουμε λίγες πέτρες.
    Κρατάμε “λογικό” αριθμό για να μην γεμίσει.
    """
    if not settings.obstacles:
        return

    # στόχος: π.χ. level 1 => 0, level 2 => 2, level 3 => 4 ...
    target = max(0, (state.level - 1) * 2)
    if len(state.obstacles) >= target:
        return

    occupied = build_occupied_set(state)
    # πρόσθεσε όσες λείπουν
    while len(state.obstacles) < target:
        p = random_empty_cell(occupied)
        state.obstacles.add(p)
        occupied.add(p)


def spawn_gold_if_needed(state: GameState):
    """
    Σπάνια εμφανίζουμε χρυσό φαγητό για λίγα frames.
    Αν υπάρχει ήδη, το αφήνουμε να “μετράει” και να σβήσει.
    """
    if state.gold_food is not None:
        state.gold_timer -= 1
        if state.gold_timer <= 0:
            state.gold_food = None
        return

    # πιθανότητα ανά frame (ρυθμισμένη ώστε να εμφανίζεται που και που)
    # όσο μεγαλώνει το σκορ, λίγο αυξάνει η πιθανότητα
    chance = 0.003 + min(0.002, state.score * 0.0001)
    if random.random() < chance:
        occupied = build_occupied_set(state)
        state.gold_food = random_empty_cell(occupied)
        state.gold_timer = 60  # ~60 frames (ανάλογα FPS)


# ==========================================================
# 4) RESET / UPDATE
# ==========================================================
def reset_game(settings: Settings, high_score=0):
    snake = [(GRID_W // 2, GRID_H // 2)]
    direction = DIRS["RIGHT"]
    next_direction = direction

    obstacles = set()

    # προσωρινό state για να βγάλουμε food σε άδειο κελί
    tmp = GameState(
        snake=snake, direction=direction, next_direction=next_direction,
        food=(0, 0), score=0, level=1, fps=settings.start_speed, game_over=False,
        paused=False, high_score=high_score, obstacles=obstacles,
        gold_food=None, gold_timer=0
    )
    occ = build_occupied_set(tmp)
    food = random_empty_cell(occ)

    state = GameState(
        snake=snake,
        direction=direction,
        next_direction=next_direction,
        food=food,
        score=0,
        level=1,
        fps=settings.start_speed,
        game_over=False,
        paused=False,
        high_score=high_score,
        obstacles=obstacles,
        gold_food=None,
        gold_timer=0
    )
    return state


def step(state: GameState, settings: Settings):
    if state.game_over or state.paused:
        return

    # 1) αλλαγή κατεύθυνσης (χωρίς άμεση αναστροφή)
    if not is_opposite(state.direction, state.next_direction):
        state.direction = state.next_direction

    # 2) νέο κεφάλι
    hx, hy = state.snake[0]
    dx, dy = state.direction
    new_head = (hx + dx, hy + dy)

    # 3) wrap ή τοίχος
    if settings.wrap:
        new_head = wrap_pos(new_head)
    else:
        if not in_bounds(new_head):
            state.game_over = True
            return

    # 4) σύγκρουση με εαυτό ή εμπόδια
    if new_head in state.snake or new_head in state.obstacles:
        state.game_over = True
        return

    # 5) κίνηση
    state.snake.insert(0, new_head)

    # 6) φαγητό
    ate_normal = (new_head == state.food)
    ate_gold = (state.gold_food is not None and new_head == state.gold_food)

    if ate_normal:
        state.score += 1
        occupied = build_occupied_set(state)
        state.food = random_empty_cell(occupied)
    elif ate_gold:
        state.score += 3
        state.gold_food = None
        occupied = build_occupied_set(state)
        state.food = random_empty_cell(occupied)
    else:
        # δεν έφαγε => κόψε ουρά
        state.snake.pop()

    # 7) level / fps
    state.level = compute_level(state.score)
    state.fps = compute_fps(settings, state.level)

    # 8) πρόσθεσε εμπόδια ανάλογα με level
    add_obstacles_for_level(state, settings)

    # 9) χρυσό φαγητό (spawn / timer)
    spawn_gold_if_needed(state)

    # 10) high score
    if state.score > state.high_score:
        state.high_score = state.score


# ==========================================================
# 5) ΣΧΕΔΙΑΣΗ (DRAW)
# ==========================================================
def draw_text(screen, font, text, x, y, color=TEXT, center=False):
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(surf, rect)


def draw_snake(screen, snake):
    # σώμα
    for i, part in enumerate(snake):
        if i == 0:
            draw_rounded_cell(screen, HEAD_GREEN, part, radius=8, inset=1)
        else:
            draw_rounded_cell(screen, GREEN, part, radius=7, inset=2)

    # μάτια στο κεφάλι (απλό και cute)
    head = snake[0]
    x, y = head
    # μικροί κύκλοι μέσα στο κελί
    cx = x * CELL
    cy = y * CELL
    eye_offset_x = CELL // 4
    eye_offset_y = CELL // 4
    eye_r = max(2, CELL // 10)

    # δύο μάτια
    e1 = (cx + eye_offset_x, cy + eye_offset_y)
    e2 = (cx + CELL - eye_offset_x, cy + eye_offset_y)

    pygame.draw.circle(screen, EYE_WHITE, e1, eye_r + 2)
    pygame.draw.circle(screen, EYE_WHITE, e2, eye_r + 2)
    pygame.draw.circle(screen, EYE_BLACK, e1, eye_r)
    pygame.draw.circle(screen, EYE_BLACK, e2, eye_r)


def draw_game(screen, fonts, state: GameState, settings: Settings):
    big, normal, small = fonts

    screen.fill(BLACK)
    draw_grid(screen)

    # εμπόδια
    for p in state.obstacles:
        draw_rounded_cell(screen, STONE, p, radius=6, inset=3)

    # φαγητό
    draw_rounded_cell(screen, RED, state.food, radius=8, inset=2)

    # χρυσό
    if state.gold_food is not None:
        draw_rounded_cell(screen, GOLD, state.gold_food, radius=10, inset=1)

    # φίδι
    draw_snake(screen, state.snake)

    # HUD
    draw_text(screen, normal, f"Score: {state.score}", 10, 8)
    draw_text(screen, normal, f"Level: {state.level}", 10, 36, color=SUBTEXT)
    draw_text(screen, normal, f"High: {state.high_score}", 10, 64, color=SUBTEXT)

    mode = f"Wrap: {'ON' if settings.wrap else 'OFF'} | Obstacles: {'ON' if settings.obstacles else 'OFF'} | FPS: {state.fps}"
    draw_text(screen, small, mode, 10, HEIGHT - 24, color=SUBTEXT)

    if state.paused:
        draw_text(screen, big, "PAUSED", WIDTH // 2, HEIGHT // 2 - 20, center=True)
        draw_text(screen, small, "Press P or Space to continue", WIDTH // 2, HEIGHT // 2 + 18, color=SUBTEXT, center=True)

    if state.game_over:
        draw_text(screen, big, "GAME OVER", WIDTH // 2, HEIGHT // 2 - 40, center=True)
        draw_text(screen, normal, "R = Restart   M = Menu   Esc = Quit", WIDTH // 2, HEIGHT // 2 + 10, center=True)
        draw_text(screen, small, f"Final score: {state.score}", WIDTH // 2, HEIGHT // 2 + 42, color=SUBTEXT, center=True)


# ==========================================================
# 6) MENU
# ==========================================================
def draw_menu(screen, fonts, settings: Settings, selected_idx: int):
    big, normal, small = fonts
    screen.fill(BLACK)
    draw_grid(screen)

    draw_text(screen, normal, "RETRO GAME ΜΕ PYTHON : SNAKE", WIDTH // 2, 80, center=True)
    draw_text(screen, small, "Arrows/WASD to play | P/Space: pause | R: restart | M: menu | Esc: quit",
              WIDTH // 2, 125, color=SUBTEXT, center=True)

    options = [
        f"Speed: {settings.start_speed} (Left/Right to change)",
        f"Wrap: {'ON' if settings.wrap else 'OFF'} (Enter to change)",
        f"Obstacles: {'ON' if settings.obstacles else 'OFF'} (Enter to change)",
        "START GAME (Enter)"
    ]

    start_y = 200
    for i, opt in enumerate(options):
        color = TEXT if i == selected_idx else SUBTEXT
        draw_text(screen, normal, opt, WIDTH // 2, start_y + i * 46, color=color, center=True)



def menu_loop(screen, clock, fonts, settings: Settings):
    selected = 0
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

                if event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % 4
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % 4

                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    if selected == 0:
                        settings.start_speed = max(4, settings.start_speed - 1)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    if selected == 0:
                        settings.start_speed = min(20, settings.start_speed + 1)

                elif event.key == pygame.K_RETURN:
                    if selected == 1:
                        settings.wrap = not settings.wrap
                    elif selected == 2:
                        settings.obstacles = not settings.obstacles
                    elif selected == 3:
                        return  # start game
                elif event.key == pygame.K_SPACE:
                    if selected == 3:
                        return

                # quick toggles
                if event.key == pygame.K_1:
                    settings.wrap = not settings.wrap
                if event.key == pygame.K_2:
                    settings.obstacles = not settings.obstacles

        draw_menu(screen, fonts, settings, selected)
        pygame.display.flip()
        clock.tick(30)


# ==========================================================
# 7) MAIN
# ==========================================================
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game - Final Super Edition")
    clock = pygame.time.Clock()

    fonts = (
        pygame.font.SysFont(None, 54),
        pygame.font.SysFont(None, 30),
        pygame.font.SysFont(None, 22),
    )

    settings = Settings(wrap=False, obstacles=True, start_speed=BASE_FPS)

    # Μπαίνουμε πρώτα στο μενού
    menu_loop(screen, clock, fonts, settings)

    high_score = 0
    state = reset_game(settings, high_score=high_score)

    while True:
        # ------------------------------------
        # Events
        # ------------------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

                if event.key == pygame.K_m:
                    # πήγαινε στο μενού (κρατάμε high score)
                    high_score = state.high_score
                    menu_loop(screen, clock, fonts, settings)
                    state = reset_game(settings, high_score=high_score)

                if event.key in (pygame.K_p, pygame.K_SPACE):
                    if not state.game_over:
                        state.paused = not state.paused

                if event.key == pygame.K_r:
                    high_score = state.high_score
                    state = reset_game(settings, high_score=high_score)

                # αλλαγή direction
                if event.key in KEY_TO_DIR and (not state.game_over) and (not state.paused):
                    state.next_direction = DIRS[KEY_TO_DIR[event.key]]

        # ------------------------------------
        # Update
        # ------------------------------------
        step(state, settings)

        # ------------------------------------
        # Draw
        # ------------------------------------
        draw_game(screen, fonts, state, settings)
        pygame.display.flip()
        clock.tick(state.fps)


if __name__ == "__main__":
    main()
