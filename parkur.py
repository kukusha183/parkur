import pygame
import random

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Parkour Game")

# ---------------- IMAGES ----------------
player_img = pygame.image.load("main.png")
player_img = pygame.transform.scale(player_img, (40, 40))

bg1 = pygame.image.load("galaxy V2.png.png")
bg1 = pygame.transform.scale(bg1, (WIDTH, HEIGHT))

bg2 = pygame.image.load("6502013.jpg")
bg2 = pygame.transform.scale(bg2, (WIDTH, HEIGHT))

spike_img = pygame.image.load("M0wDU0-removebg-preview.png")
spike_img = pygame.transform.scale(spike_img, (40, 40))

coin_img = pygame.image.load("pngimg.com_-_coin_PNG36871-removebg-preview.png")
coin_img = pygame.transform.scale(coin_img, (30, 30))

trophy_img = pygame.image.load(
    "pngtree-elegant-gold-trophy-cup-award-championship-victory-symbol-sports-competition-prize-png-image_20427957-removebg-preview.png"
)
trophy_img = pygame.transform.scale(trophy_img, (40, 60))

jump_sound = pygame.mixer.Sound("dragon-studio-cartoon-jump-463196.mp3")
hit_sound = pygame.mixer.Sound("freesound_community-086398_game-die-81356.mp3")

font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 72)

clock = pygame.time.Clock()

# ---------------- LEVELS ----------------
def get_level_data(level):
    if level == 1:
        return {
            "platforms": [pygame.Rect(0, 360, 800, 40)],
            "coins": [],
            "spikes": [
                pygame.Rect(800 + i * 250, 320, 40, 40)
                for i in range(3)
            ],
            "spike_move": True
        }

    if level == 2:
        return {
            "platforms": [
                pygame.Rect(0, 360, 800, 40),
                pygame.Rect(120, 280, 140, 20),
                pygame.Rect(350, 220, 140, 20),
                pygame.Rect(600, 280, 140, 20),
            ],

            "coins": [
                pygame.Rect(150, 240, 30, 30),
                pygame.Rect(400, 180, 30, 30),
                pygame.Rect(650, 240, 30, 30),
            ],

            "spikes": [
                pygame.Rect(200, 320, 40, 40),
                pygame.Rect(320, 320, 40, 40),
                pygame.Rect(450, 320, 40, 40),
                pygame.Rect(580, 320, 40, 40),
            ],

            # 🏆 trophy (finish)
            "trophy": pygame.Rect(690, 240, 40, 60),

            "spike_move": False
        }

# ---------------- GAME STATE ----------------
def reset():
    return {
        "player": pygame.Rect(100, 300, 40, 40),
        "vy": 0,
        "on_ground": True,
        "jump_count": 0,
        "lives": 3,
        "level": 1,
        "speed": 3,
        "game_over": False,
        "win": False
    }

game = reset()
level_data = get_level_data(1)

# ---------------- RESPAWN ----------------
def respawn():
    global level_data

    game["player"].x = 50
    game["player"].y = 300
    game["vy"] = 0
    game["on_ground"] = True
    game["jump_count"] = 0

    level_data = get_level_data(game["level"])

# ---------------- MAIN LOOP ----------------
running = True
while running:
    clock.tick(60)

    screen.blit(bg1 if game["level"] == 1 else bg2, (0, 0))

    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if not game["game_over"]:
                if event.key == pygame.K_SPACE:
                    if game["jump_count"] < 2:
                        game["vy"] = -14
                        game["on_ground"] = False
                        game["jump_count"] += 1
                        jump_sound.play()

            else:
                if event.key == pygame.K_r:
                    game = reset()
                    level_data = get_level_data(1)

                if event.key == pygame.K_ESCAPE:
                    running = False

    if not game["game_over"]:

        # movement
        if keys[pygame.K_a]:
            game["player"].x -= game["speed"]
        if keys[pygame.K_d]:
            game["player"].x += game["speed"]

        # gravity
        game["vy"] += 1
        game["player"].y += game["vy"]

        # platform collision
        game["on_ground"] = False
        for p in level_data["platforms"]:
            if game["player"].colliderect(p) and game["vy"] >= 0:
                game["player"].bottom = p.top
                game["vy"] = 0
                game["on_ground"] = True
                game["jump_count"] = 0

        # 💀 spikes
        for s in level_data["spikes"]:
            if level_data["spike_move"]:
                s.x -= 3
                if s.x < -50:
                    s.x = random.randint(800, 1200)

            if game["player"].colliderect(s):
                hit_sound.play()
                game["lives"] -= 1
                respawn()

        # 💀 coins ALSO kill
        for c in level_data["coins"]:
            if game["player"].colliderect(c):
                hit_sound.play()
                game["lives"] -= 1
                respawn()

        # 🏆 WIN CONDITION
        if game["level"] == 2:
            if game["player"].colliderect(level_data["trophy"]):
                game["game_over"] = True
                game["win"] = True

        # level switch
        if game["level"] == 1 and game["player"].x >= WIDTH - 60:
            game["level"] = 2
            game["player"].x = 50
            game["player"].y = 300
            game["vy"] = 0
            game["jump_count"] = 0
            level_data = get_level_data(2)

        # lose
        if game["lives"] <= 0:
            game["game_over"] = True

    # ---------------- DRAW ----------------
    screen.blit(player_img, (game["player"].x, game["player"].y))

    for p in level_data["platforms"]:
        pygame.draw.rect(screen, (120,120,120), p)

    for c in level_data["coins"]:
        screen.blit(coin_img, (c.x, c.y))

    for s in level_data["spikes"]:
        screen.blit(spike_img, (s.x, s.y))

    # trophy
    if game["level"] == 2:
        screen.blit(trophy_img, (level_data["trophy"].x, level_data["trophy"].y))

    # UI
    screen.blit(font.render(f"HEARTS: {game['lives']}", True, (0,0,0)), (10,10))
    screen.blit(font.render(f"LEVEL: {game['level']}", True, (0,0,0)), (10,40))

    # END SCREEN
    if game["game_over"]:
        if game["win"]:
            text = big_font.render("YOU WIN", True, (0,255,0))
        else:
            text = big_font.render("YOU LOSE", True, (255,0,0))

        screen.blit(text, (250, 150))
        screen.blit(font.render("R - Restart | ESC - Exit", True, (0,0,0)), (200, 230))

    pygame.display.flip()

pygame.quit()