# RETRO GAMES SNAKE - FINAL CODE - SIMPLE #

import pygame  #βιβλιοθήκη για παιχνίδια/γραφικά/ήχο
import random  #βιβλιοθήκη για τυχαία επιλογή
import sys     #καθαρό κλείσιμο προγράμματος με την sys.exit()

pygame.init()  #αρχικοποιεί όλα τα “modules” του pygame (γραφικά, πληκτρολόγιο, fonts κλπ)

# ---------------------------
# 1) Βασικές ρυθμίσεις
# ---------------------------

CELL = 20  #Κάθε “κελί” έχει μέγεθος CELL = 20 pixels.
GRID_W, GRID_H = 30, 20 #Το grid έχει πλάτος 30 κελιά και ύψος 20 κελιά
WIDTH = GRID_W * CELL   #συνολικό μήκος παραθύρου
HEIGHT = GRID_H * CELL  #συνολικό ύψος παραθύρου

screen = pygame.display.set_mode((WIDTH, HEIGHT)) #Δημιουργεί το παράθυρο
pygame.display.set_caption("Snake Game - SIMPLE")          #Βάζει τίτλο στο παράθυρο

clock = pygame.time.Clock()  #Δημιουργεί έναν μηχανισμό χρονισμού για να ελέγχεται η ταχύτητα του παιχνιδιού
FPS = 8  #Ορίζει πόσο γρήγορα θα τρέχει το παιχνίδι

# Χρώματα (RGB)
BLACK = (0, 0, 0)  #μαύρο φόντο
GREEN = (0, 200, 0) #σώμα φιδιού
HEAD_GREEN = (0, 255, 0) #κεφάλι φιδιού σε πιο φωτεινό πράσινο
RED = (200, 0, 0) #φαγητό
WHITE = (240, 240, 240) #κείμενα, όπως το score και το game over

# ---------------------------
# 2) Βοηθητικές συναρτήσεις
# ---------------------------

def random_food_position(snake): #Συνάρτηση για επιλογή τυχαίας θέσης για φαγητό που δεν είναι πάνω στο φίδι
    while True:
        x = random.randint(0, GRID_W - 1)
        y = random.randint(0, GRID_H - 1)
        if (x, y) not in snake:
            return (x, y)

def draw_cell(pos, color): #Συνάρτηση που ζωγραφίζει ένα τετραγωνάκι στο grid
    x, y = pos
    rect = pygame.Rect(x * CELL, y * CELL, CELL, CELL) #φτιάχνει ορθογώνιο
    pygame.draw.rect(screen, color, rect) #το σχεδιάζει στην οθόνη

def draw_score(score):
    font = pygame.font.SysFont(None, 36) #Δημιουργεί ένα font
    text = font.render(f"Score: {score}", True, WHITE) #φτιάχνει εικόνα κειμένου
    screen.blit(text, (10, 10)) #τοποθετεί την εικόνα στο παράθυρο

def game_over_screen(score): #Συνα΄ρτηση σε περίπτωση game over με δικό της while true
    text = pygame.font.SysFont(None, 48).render("GAME OVER", True, WHITE)
    text2 = pygame.font.SysFont(None, 28).render(f"Final Score: {score}", True, WHITE)
    text3 = pygame.font.SysFont(None, 28).render("Press R to restart or ESC to quit", True, WHITE)

    screen.fill(BLACK)
    screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 70)) #Βάζει το κείμενο οριζόντια στο κέντρο του παραθύρου
    screen.blit(text2, (WIDTH // 2 - text2.get_width() // 2, HEIGHT // 2 - 20))
    screen.blit(text3, (WIDTH // 2 - text3.get_width() // 2, HEIGHT // 2 + 20))
    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: #Αν κλείσεις το παράθυρο, κλείνει το πρόγραμμα.
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: #Αν πατήσεις ESC, κλείνει το πρόγραμμα.
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_r: #Αν πατηθεί το R, γίνεται restart.
                    return  # restart

# ---------------------------
# 3) Κύκλος παιχνιδιού (με restart)
# ---------------------------

while True:
    snake = [(7,8), (6,8), (5,8), (4,8) ]
    dx = 1 #κίνηση προς τα δεξιά
    dy = 0 
    food = random_food_position(snake) #φαγητό σε τυχαία θέση
    score = 0 #ξεκινάμε score από 0

    running = True
    while running:
        
        # A) Χειρισμός
        for event in pygame.event.get():
            if event.type == pygame.QUIT:  #Αν κλείσεις το παράθυρο, κλείνει το πρόγραμμα.
                pygame.quit()
                sys.exit() 

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and dy != 1:
                    dx = 0
                    dy = -1     # πάνω
                elif event.key == pygame.K_DOWN and dy != -1:
                    dx = 0
                    dy = 1     # κάτω
                elif event.key == pygame.K_LEFT and dx != 1:
                    dx = -1
                    dy = 0     # αριστερά
                elif event.key == pygame.K_RIGHT and dx != -1:
                    dx = 1
                    dy = 0      # δεξιά

        # B) Κίνηση
        head_x, head_y = snake[0]  #Παίρνει το κεφάλι (πάντα το πρώτο στοιχείο στη λίστα)
        new_head = (head_x + dx, head_y + dy) #Υπολογίζει νέο κεφάλι ένα βήμα μπροστά

        # συγκρούσεις
        if new_head[0] < 0 or new_head[0] >= GRID_W or new_head[1] < 0 or new_head[1] >= GRID_H:
            running = False  # Αν βγει έξω από το grid → game over
        elif new_head in snake:
            running = False  # Αν το νέο κεφάλι πατήσει πάνω σε κάποιο κομμάτι του φιδιού → game over
        else:
            snake.insert(0, new_head) # Αν δεν υπάρχει σύγκρουση, βάζει νέο κεφάλι μπροστά στη λίστα
            # Αν έφαγε
            if new_head == food:
                score += 1     # <-- αυξάνουμε score
                food = random_food_position(snake) #Δημιουργεί νέο φαγητό (σε θέση που δεν είναι πάνω στο φίδι)
            else:
                snake.pop() # Αφαιρεί την ουρά, το φίδι “μετακινείται” χωρίς να αλλάξει μήκος

        # C) Ζωγραφική
        screen.fill(BLACK) #Καθαρίζει το προηγούμενο frame

        draw_cell(food, RED)  #Ζωγραφίζει το φαγητό

        for i, part in enumerate(snake):   #Διατρέχει όλα τα κομμάτια του φιδιού (Η συνάρτηση enumerate() 
                                           #επιστρέφει:τον δείκτη (index) του στοιχείου και το ίδιο το στοιχείο
            color = HEAD_GREEN  if i == 0 else GREEN  #Αν i == 0, είναι το κεφάλι → φωτεινό πράσινο αλλιώς είναι σώμα → κανονικό πράσινο
            draw_cell(part, color)

        draw_score(score)  # <-- δείχνουμε score

        pygame.display.flip() #ανεβάζει το νέο frame στο παράθυρο
        clock.tick(FPS) #Επιβάλλει την ταχύτητα που θα τρέχει το παιχνίδι

    game_over_screen(score)
