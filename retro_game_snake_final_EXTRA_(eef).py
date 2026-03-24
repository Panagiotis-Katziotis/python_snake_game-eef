# RETRO GAMES SNAKE - FINAL CODE - WITH EXTRAS #
# EXTRAS ->  High Score, Pause, Grid Lines, Αύξηση Ταχύτητας, Start screen #

import pygame
import random
import sys

pygame.init()

# ---------------------------
# 1) Βασικές ρυθμίσεις
# ---------------------------

CELL = 20
GRID_W, GRID_H = 30, 20
WIDTH = GRID_W * CELL
HEIGHT = GRID_H * CELL

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game - WITH EXTRAS")

clock = pygame.time.Clock()
BASE_FPS = 8  # βασική ταχύτητα

# Χρώματα (RGB)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
HEAD_GREEN = (0, 255, 0)
RED = (200, 0, 0)
WHITE = (240, 240, 240)
GRAY = (40, 40, 40)
YELLOW = (255, 255, 0)

# High Score
high_score = 0

# ---------------------------
# 2) Βοηθητικές συναρτήσεις
# ---------------------------

def random_food_position(snake):
    while True:
        x = random.randint(0, GRID_W - 1)
        y = random.randint(0, GRID_H - 1)
        if (x, y) not in snake:
            return (x, y)

def draw_cell(pos, color):
    x, y = pos
    rect = pygame.Rect(x * CELL, y * CELL, CELL, CELL)
    pygame.draw.rect(screen, color, rect)

def draw_grid():
    for x in range(0, WIDTH, CELL):
        pygame.draw.line(screen, GRAY, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, CELL):
        pygame.draw.line(screen, GRAY, (0, y), (WIDTH, y))

def draw_score(score, high_score, speed):
    font = pygame.font.SysFont(None, 30)
    text = font.render(
        f"Score: {score}   High Score: {high_score}   Speed: {speed}",
        True,
        WHITE
    )
    screen.blit(text, (10, 10))

def start_screen():
    title_font = pygame.font.SysFont(None, 60)
    info_font = pygame.font.SysFont(None, 30)

    title = title_font.render("SNAKE GAME", True, YELLOW)
    line1 = info_font.render("Press SPACE to start", True, WHITE)
    line2 = info_font.render("Use ARROW KEYS to move", True, WHITE)
    line3 = info_font.render("Press P to pause", True, WHITE)
    line4 = info_font.render("Press ESC to quit", True, WHITE)

    while True:
        screen.fill(BLACK)

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 100))
        screen.blit(line1, (WIDTH // 2 - line1.get_width() // 2, HEIGHT // 2 - 20))
        screen.blit(line2, (WIDTH // 2 - line2.get_width() // 2, HEIGHT // 2 + 20))
        screen.blit(line3, (WIDTH // 2 - line3.get_width() // 2, HEIGHT // 2 + 60))
        screen.blit(line4, (WIDTH // 2 - line4.get_width() // 2, HEIGHT // 2 + 100))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_SPACE:
                    return

def pause_screen():
    font = pygame.font.SysFont(None, 50)
    text = font.render("PAUSED", True, WHITE)
    text2 = pygame.font.SysFont(None, 28).render("Press P to continue", True, WHITE)

    screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 30))
    screen.blit(text2, (WIDTH // 2 - text2.get_width() // 2, HEIGHT // 2 + 20))
    pygame.display.flip()

def game_over_screen(score, high_score):
    text = pygame.font.SysFont(None, 48).render("GAME OVER", True, WHITE)
    text2 = pygame.font.SysFont(None, 28).render(f"Final Score: {score}", True, WHITE)
    text3 = pygame.font.SysFont(None, 28).render(f"High Score: {high_score}", True, WHITE)
    text4 = pygame.font.SysFont(None, 28).render("Press R to restart or ESC to quit", True, WHITE)

    screen.fill(BLACK)
    screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 80))
    screen.blit(text2, (WIDTH // 2 - text2.get_width() // 2, HEIGHT // 2 - 30))
    screen.blit(text3, (WIDTH // 2 - text3.get_width() // 2, HEIGHT // 2 + 10))
    screen.blit(text4, (WIDTH // 2 - text4.get_width() // 2, HEIGHT // 2 + 50))
    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_r:
                    return

# ---------------------------
# 3) Αρχική οθόνη
# ---------------------------

start_screen()

# ---------------------------
# 4) Κύκλος παιχνιδιού (με restart)
# ---------------------------

while True:
    snake = [(7,8), (6,8), (5,8), (4,8) ]
    dx = 1 #κίνηση προς τα δεξιά
    dy = 0 
    food = random_food_position(snake)
    score = 0
    paused = False

    running = True
    while running:

        # Ταχύτητα που αυξάνεται όσο αυξάνεται το score
        current_fps = BASE_FPS + score // 8

        # A) Χειρισμός
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = not paused

                if event.key == pygame.K_UP and dy != 1 and not paused:
                    dx = 0
                    dy = -1 
                elif event.key == pygame.K_DOWN and dy != -1 and not paused:
                    dx = 0
                    dy = 1
                elif event.key == pygame.K_LEFT and dx != 1 and not paused:
                    dx = -1
                    dy = 0
                elif event.key == pygame.K_RIGHT and dx != -1 and not paused:
                    dx = 1
                    dy = 0

        if not paused:
            # B) Κίνηση
            head_x, head_y = snake[0]
            new_head = (head_x + dx, head_y + dy)

            # συγκρούσεις
            if new_head[0] < 0 or new_head[0] >= GRID_W or new_head[1] < 0 or new_head[1] >= GRID_H:
                running = False
            elif new_head in snake:
                running = False
            else:
                snake.insert(0, new_head)

                # Αν έφαγε
                if new_head == food:
                    score += 1
                    food = random_food_position(snake)
                else:
                    snake.pop()

        # C) Ζωγραφική
        screen.fill(BLACK)

        # grid lines
        draw_grid()

        # φαγητό
        draw_cell(food, RED)

        # φίδι
        for i, part in enumerate(snake):
            color = HEAD_GREEN if i == 0 else GREEN
            draw_cell(part, color)

        # score + high score + speed
        draw_score(score, high_score, current_fps)

        # pause μήνυμα
        if paused:
            pause_screen()
        else:
            pygame.display.flip()

        clock.tick(current_fps)

    # Ενημέρωση high score
    if score > high_score:
        high_score = score

    game_over_screen(score, high_score)