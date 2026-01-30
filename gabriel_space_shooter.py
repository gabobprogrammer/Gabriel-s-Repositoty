import pygame
import random
import math
import sys

# ────────────────────────────────────────────────
# INIT
# ────────────────────────────────────────────────
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Gabriel's Epic Space Shooter – Made with Grok ❤️")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 32, bold=True)
small_font = pygame.font.SysFont("arial", 24)

# Game state
player_pos = [400, 500]
bullets = []
enemies = []
bombs = []
energies = []
score = 0
wave = 1
level = 1
boss_active = False
boss_health = 0
lives = 3

stars = [(random.randint(0, 800), random.randint(0, 600)) for _ in range(90)]

shoot_delay = 220
last_shot = 0

game_over = False

# ────────────────────────────────────────────────
# WAVE / BOSS SPAWN
# ────────────────────────────────────────────────
def spawn_wave():
    global enemies, boss_active, boss_health, wave

    num_normal = max(3, 2 + wave // 2)

    if wave % 5 == 0:
        boss_active = True
        boss_health = 50 + wave * 3
        enemies = [
            [400, 60, True]  # boss: [x, y, is_boss]
        ] + [
            [random.randint(80, 720), random.randint(60, 140), False]
            for _ in range(wave // 5 + 1)
        ]
    else:
        boss_active = False
        enemies = [
            [random.randint(50, 750), 50, False]
            for _ in range(num_normal)
        ]


spawn_wave()

# ────────────────────────────────────────────────
# MAIN LOOP
# ────────────────────────────────────────────────
running = True
while running:

    now = pygame.time.get_ticks()

    # ── Events ─────────────────────────────────────
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                if now - last_shot > shoot_delay / max(1, level):
                    bullets.append([player_pos[0] + 10, player_pos[1] - 5])
                    if level >= 3:
                        bullets.append([player_pos[0] - 10, player_pos[1] - 5])
                        bullets.append([player_pos[0] + 30, player_pos[1] - 5])
                    if level >= 5:
                        bullets.append([player_pos[0] + 10, player_pos[1] - 25])
                        bullets.append([player_pos[0] - 30, player_pos[1] - 5])
                    if level >= 7:
                        bullets.append([player_pos[0] + 50, player_pos[1] - 5])
                        bullets.append([player_pos[0] - 50, player_pos[1] - 5])
                    last_shot = now

            if event.key == pygame.K_r and game_over:
                # Restart
                player_pos[:] = [400, 500]
                bullets.clear()
                enemies.clear()
                bombs.clear()
                energies.clear()
                score = 0
                wave = 1
                level = 1
                lives = 3
                boss_active = False
                boss_health = 0
                game_over = False
                spawn_wave()

    if game_over:
        # Simple game over screen
        screen.fill((10, 0, 30))
        go_text = font.render("GAME OVER", True, (255, 60, 60))
        sc_text = small_font.render(f"Final Score: {score}   Wave {wave}", True, (220, 220, 255))
        rst_text = small_font.render("Press R to Restart", True, (180, 255, 180))
        screen.blit(go_text, (280, 220))
        screen.blit(sc_text, (280, 300))
        screen.blit(rst_text, (280, 360))
        pygame.display.flip()
        clock.tick(30)
        continue

    # ── Input ──────────────────────────────────────
    keys = pygame.key.get_pressed()
    move_speed = 5.5 + level * 0.7
    if keys[pygame.K_LEFT]:
        player_pos[0] -= move_speed
    if keys[pygame.K_RIGHT]:
        player_pos[0] += move_speed

    player_pos[0] = max(25, min(775, player_pos[0]))

    # ── Update bullets ─────────────────────────────
    for b in bullets[:]:
        b[1] -= 12 + level * 0.9
        if b[1] < -40:
            bullets.remove(b)

    # ── Update enemies ─────────────────────────────
    for e in enemies[:]:
        x, y, is_boss = e

        speed_y = 0.9 + wave * 0.13
        y += speed_y

        sway = 3.2 if is_boss else 4.8
        x += sway * math.sin(y / (20 if is_boss else 12) + wave * 0.3)

        e[0] = max(30, min(770, x))
        e[1] = y

        if y > 640:
            enemies.remove(e)
            continue

        # Bullet hits
        for bul in bullets[:]:
            dist = math.hypot(bul[0] - x, bul[1] - y)
            hit_r = 34 if is_boss else 17
            if dist < hit_r:
                bullets.remove(bul)
                if is_boss:
                    boss_health -= 1
                    if boss_health <= 0:
                        enemies.remove(e)
                        boss_active = False
                        score += 250 + wave * 60
                        level += 1
                else:
                    enemies.remove(e)
                    score += 12 + wave * 4
                if random.random() < 0.20:
                    energies.append([x, y])
                break

    # ── Enemy ↔ Player collision ──────────────────
    for e in enemies[:]:
        x, y, _ = e
        if math.hypot(x - player_pos[0], y - player_pos[1]) < 38:
            lives -= 1
            enemies.remove(e)
            if lives <= 0:
                game_over = True

    # ── Bombs ──────────────────────────────────────
    bomb_chance = 0.007 + wave * 0.0014
    if random.random() < bomb_chance and enemies:
        shooter = random.choice(enemies)
        bombs.append([shooter[0], shooter[1] + 15])

    for b in bombs[:]:
        b[1] += 6.5 + wave * 0.45
        if b[1] > 640:
            bombs.remove(b)
            continue
        if math.hypot(b[0] - player_pos[0], b[1] - player_pos[1]) < 30:
            lives -= 1
            bombs.remove(b)
            if lives <= 0:
                game_over = True

    # ── Energy pickups ─────────────────────────────
    if random.random() < 0.007 + wave * 0.0009:
        energies.append([random.randint(60, 740), -30])

    for en in energies[:]:
        en[1] += 5
        if en[1] > 640:
            energies.remove(en)
            continue
        if math.hypot(en[0] - player_pos[0], en[1] - player_pos[1]) < 34:
            energies.remove(en)
            score += 70 + wave * 6
            if random.random() < 0.12:
                lives = min(5, lives + 1)

    # ── Wave progression ───────────────────────────
    if not enemies:
        wave += 1
        spawn_wave()

    # ────────────────────────────────────────────────
    # RENDER
    # ────────────────────────────────────────────────
    screen.fill((6, 4, 28))

    # Stars
    for s in stars:
        pygame.draw.circle(screen, (210, 210, 255), s, 1)

    # Player
    px, py = player_pos
    pygame.draw.polygon(screen, (90, 255, 150),
                        [(px, py-20), (px-20, py+16), (px+20, py+16)])
    pygame.draw.polygon(screen, (140, 255, 190),
                        [(px, py-24), (px-16, py+12), (px+16, py+12)])

    # Enemies
    for e in enemies:
        x, y, is_boss = e
        color = (210, 50, 210) if is_boss else (255, 80, 60)
        size = 36 if is_boss else 15
        pygame.draw.circle(screen, color, (int(x), int(y)), size)
        if is_boss:
            pygame.draw.circle(screen, (255, 210, 90), (int(x), int(y)), 20, 4)

    # Bullets
    for b in bullets:
        pygame.draw.rect(screen, (255, 245, 90), (b[0]-5, b[1], 10, 20), border_radius=5)

    # Bombs
    for b in bombs:
        pygame.draw.circle(screen, (255, 130, 20), (int(b[0]), int(b[1])), 10)

    # Energies
    for en in energies:
        pygame.draw.circle(screen, (90, 190, 255), (int(en[0]), int(en[1])), 12)
        pygame.draw.circle(screen, (190, 230, 255), (int(en[0]), int(en[1])), 6)

    # UI
    screen.blit(font.render(f"SCORE: {score}", True, (245, 245, 255)), (20, 15))
    screen.blit(small_font.render(f"WAVE {wave}   LEVEL {level}", True, (210, 230, 255)), (20, 55))
    screen.blit(small_font.render(f"LIVES: {lives}", True, (255, 90, 90)), (640, 15))

    if boss_active:
        screen.blit(font.render(f"BOSS HP: {boss_health}", True, (255, 70, 70)), (280, 35))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()