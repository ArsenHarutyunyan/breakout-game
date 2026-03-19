import pygame, sys, random

pygame.init()
W, H = 600, 500
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Breakout")
clock = pygame.time.Clock()
font = pygame.font.SysFont("couriernew", 28, bold=True)
font_sm = pygame.font.SysFont("couriernew", 20)

# Colors
BG      = (15, 15, 35)
WHITE   = (255, 255, 255)
PADDLE  = (80, 180, 255)
BALL_C  = (255, 220, 50)
BRICK_COLORS = [
    (233, 69,  96),
    (255, 140, 50),
    (255, 210, 50),
    (50,  200, 100),
    (80,  180, 255),
]

ROWS, COLS = 5, 10
BRICK_W = W // COLS
BRICK_H = 22
PAD_W, PAD_H = 100, 12
BALL_R = 8
BALL_SPEED = 5

def make_bricks():
    bricks = []
    for r in range(ROWS):
        for c in range(COLS):
            x = c * BRICK_W + 2
            y = r * BRICK_H + 60
            bricks.append(pygame.Rect(x, y, BRICK_W - 4, BRICK_H - 4))
    return bricks

def reset():
    return {
        "pad_x": W // 2 - PAD_W // 2,
        "bx": float(W // 2),
        "by": float(H - 80),
        "vx": BALL_SPEED,
        "vy": -BALL_SPEED,
        "bricks": make_bricks(),
        "lives": 3,
        "score": 0,
        "state": "wait"
    }

g = reset()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if g["state"] in ("wait", "dead"):
                    g = reset()
                    g["state"] = "play"

    keys = pygame.key.get_pressed()
    if g["state"] == "play":
        if keys[pygame.K_LEFT]:
            g["pad_x"] = max(0, g["pad_x"] - 7)
        if keys[pygame.K_RIGHT]:
            g["pad_x"] = min(W - PAD_W, g["pad_x"] + 7)

        g["bx"] += g["vx"]
        g["by"] += g["vy"]

        if g["bx"] - BALL_R < 0 or g["bx"] + BALL_R > W:
            g["vx"] *= -1
        if g["by"] - BALL_R < 0:
            g["vy"] *= -1

        pad_rect = pygame.Rect(g["pad_x"], H - 40, PAD_W, PAD_H)
        ball_rect = pygame.Rect(g["bx"] - BALL_R, g["by"] - BALL_R, BALL_R*2, BALL_R*2)

        if ball_rect.colliderect(pad_rect) and g["vy"] > 0:
            g["vy"] *= -1
            offset = (g["bx"] - (g["pad_x"] + PAD_W // 2)) / (PAD_W // 2)
            g["vx"] = BALL_SPEED * offset * 1.5

        for brick in g["bricks"][:]:
            if ball_rect.colliderect(brick):
                g["bricks"].remove(brick)
                g["score"] += 10
                g["vy"] *= -1
                break

        if g["by"] > H:
            g["lives"] -= 1
            if g["lives"] <= 0:
                g["state"] = "dead"
            else:
                g["bx"] = float(W // 2)
                g["by"] = float(H - 80)
                g["vx"] = BALL_SPEED
                g["vy"] = -BALL_SPEED

        if not g["bricks"]:
            g["state"] = "win"

    screen.fill(BG)

    for i, brick in enumerate(g["bricks"]):
        row = (brick.y - 60) // BRICK_H
        color = BRICK_COLORS[row % len(BRICK_COLORS)]
        pygame.draw.rect(screen, color, brick, border_radius=4)

    pygame.draw.rect(screen, PADDLE, (g["pad_x"], H - 40, PAD_W, PAD_H), border_radius=6)
    pygame.draw.circle(screen, BALL_C, (int(g["bx"]), int(g["by"])), BALL_R)

    score_txt = font_sm.render(f"Score: {g['score']}   Lives: {g['lives']}", True, WHITE)
    screen.blit(score_txt, (10, 10))

    if g["state"] == "wait":
        t = font.render("BREAKOUT  -  Press SPACE", True, WHITE)
        screen.blit(t, t.get_rect(center=(W//2, H//2)))
    elif g["state"] == "dead":
        t = font.render(f"GAME OVER  Score:{g['score']}", True, (233, 69, 96))
        screen.blit(t, t.get_rect(center=(W//2, H//2 - 20)))
        t2 = font_sm.render("Press SPACE to restart", True, WHITE)
        screen.blit(t2, t2.get_rect(center=(W//2, H//2 + 20)))
    elif g["state"] == "win":
        t = font.render(f"YOU WIN!  Score:{g['score']}", True, (50, 220, 100))
        screen.blit(t, t.get_rect(center=(W//2, H//2 - 20)))
        t2 = font_sm.render("Press SPACE to restart", True, WHITE)
        screen.blit(t2, t2.get_rect(center=(W//2, H//2 + 20)))

    pygame.display.flip()
    clock.tick(60)
