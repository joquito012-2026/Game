import pygame
import random
import math
import sys

pygame.init()

# ============================================================
# NEON BLOCK ARENA - survive, aim, and destroy enemy blocks
# ============================================================
WIDTH, HEIGHT = 960, 680
FPS = 60
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON BLOCK ARENA")
CLOCK = pygame.time.Clock()

BG = (7, 10, 24)
PANEL = (14, 20, 40)
WHITE = (235, 245, 255)
MUTED = (115, 139, 174)
CYAN = (60, 235, 255)
PINK = (255, 65, 145)
ORANGE = (255, 165, 75)
PURPLE = (150, 105, 255)
GREEN = (85, 255, 170)
RED = (255, 75, 85)

FONT = pygame.font.SysFont("arial", 24, bold=True)
SMALL = pygame.font.SysFont("arial", 16, bold=True)
MEDIUM = pygame.font.SysFont("arial", 34, bold=True)
BIG = pygame.font.SysFont("arial", 66, bold=True)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def vec_normalize(x, y):
    length = math.hypot(x, y)
    if length == 0:
        return 0.0, -1.0
    return x / length, y / length


def glow_circle(surface, color, pos, radius, strength=3):
    for i in range(strength, 0, -1):
        r = radius + i * 5
        alpha = max(7, 30 - i * 5)
        layer = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(layer, (*color, alpha), (r + 1, r + 1), r)
        surface.blit(layer, (int(pos[0] - r - 1), int(pos[1] - r - 1)))
    pygame.draw.circle(surface, color, (int(pos[0]), int(pos[1])), radius)


def draw_text(surface, text, font, color, center):
    image = font.render(text, True, color)
    surface.blit(image, image.get_rect(center=center))


class Particle:
    def __init__(self, x, y, color, burst=False):
        self.x, self.y = float(x), float(y)
        angle = random.random() * math.tau
        speed = random.uniform(1, 6 if burst else 2.4)
        self.vx, self.vy = math.cos(angle) * speed, math.sin(angle) * speed
        self.life = random.randint(20, 42) if burst else random.randint(12, 25)
        self.max_life = self.life
        self.radius = random.uniform(1.5, 3.5)
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.97
        self.vy *= 0.97
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        r = max(1, int(self.radius * self.life / self.max_life))
        alpha = int(255 * self.life / self.max_life)
        layer = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
        pygame.draw.circle(layer, (*self.color, alpha), (r * 2, r * 2), r)
        surface.blit(layer, (self.x - r * 2, self.y - r * 2))


class Bullet:
    def __init__(self, x, y, vx, vy, color, owner, damage=1, radius=5):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = vx, vy
        self.color = color
        self.owner = owner
        self.damage = damage
        self.radius = radius
        self.rect = pygame.Rect(0, 0, radius * 2, radius * 2)
        self.rect.center = (round(x), round(y))

    def update(self, particles):
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))
        if random.random() < 0.28:
            particles.append(Particle(self.x, self.y, self.color))

    def draw(self, surface):
        glow_circle(surface, self.color, (self.x, self.y), self.radius, 2)

    def offscreen(self):
        return (self.x < -30 or self.x > WIDTH + 30 or
                self.y < -30 or self.y > HEIGHT + 30)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(0, 0, 34, 34)
        self.rect.center = (WIDTH // 2, HEIGHT // 2)
        self.x, self.y = float(self.rect.x), float(self.rect.y)
        self.speed = 5.0
        self.health = 100
        self.max_health = 100
        self.last_shot = 0
        self.shot_delay = 170
        self.invulnerable_until = 0

    def update(self, keys, particles):
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(
            keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(
            keys[pygame.K_w] or keys[pygame.K_UP])
        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071

        self.x += dx * self.speed
        self.y += dy * self.speed
        self.x = clamp(self.x, 24, WIDTH - self.rect.width - 24)
        self.y = clamp(self.y, 112, HEIGHT - self.rect.height - 24)
        self.rect.topleft = (round(self.x), round(self.y))

        if (dx or dy) and random.random() < 0.55:
            particles.append(Particle(self.rect.centerx, self.rect.centery, CYAN))

    def shoot(self, target, now, bullets):
        if now - self.last_shot < self.shot_delay:
            return
        dx, dy = target[0] - self.rect.centerx, target[1] - self.rect.centery
        nx, ny = vec_normalize(dx, dy)
        speed = 11
        bullets.append(Bullet(
            self.rect.centerx + nx * 22,
            self.rect.centery + ny * 22,
            nx * speed, ny * speed, CYAN, "player", damage=1, radius=6
        ))
        self.last_shot = now

    def draw(self, surface, now):
        if now < self.invulnerable_until and (now // 90) % 2 == 0:
            return
        cx, cy = self.rect.center
        glow_circle(surface, CYAN, (cx, cy), 13, 4)
        pygame.draw.rect(surface, CYAN, self.rect, border_radius=7)
        pygame.draw.rect(surface, (220, 255, 255), self.rect.inflate(-10, -10),
                         border_radius=4)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=7)


class Enemy:
    def __init__(self, difficulty):
        self.size = random.randint(28, 39)
        edge = random.choice(("top", "bottom", "left", "right"))
        if edge == "top":
            self.x, self.y = random.randint(55, WIDTH - 55), 115
        elif edge == "bottom":
            self.x, self.y = random.randint(55, WIDTH - 55), HEIGHT - 45
        elif edge == "left":
            self.x, self.y = 35, random.randint(135, HEIGHT - 55)
        else:
            self.x, self.y = WIDTH - 35, random.randint(135, HEIGHT - 55)

        self.rect = pygame.Rect(0, 0, self.size, self.size)
        self.rect.center = (self.x, self.y)
        self.max_health = 2 + min(3, int(difficulty // 18))
        self.health = self.max_health
        self.speed = random.uniform(0.55, 1.05) + min(1.1, difficulty * 0.012)
        self.color = random.choice((PINK, ORANGE, PURPLE))
        self.last_shot = pygame.time.get_ticks() + random.randint(250, 900)
        self.shot_delay = max(650, 1550 - difficulty * 12)

    def update(self, player, now, enemy_bullets):
        dx = player.rect.centerx - self.x
        dy = player.rect.centery - self.y
        nx, ny = vec_normalize(dx, dy)

        # Enemies drift toward the player while keeping some space.
        distance = math.hypot(dx, dy)
        if distance > 175:
            self.x += nx * self.speed
            self.y += ny * self.speed

        self.rect.center = (round(self.x), round(self.y))

        if now - self.last_shot >= self.shot_delay:
            bullet_speed = 4.0 + min(2.0, self.speed)
            enemy_bullets.append(Bullet(
                self.x, self.y, nx * bullet_speed, ny * bullet_speed,
                self.color, "enemy", damage=12, radius=6
            ))
            self.last_shot = now

    def draw(self, surface):
        cx, cy = self.rect.center
        glow_circle(surface, self.color, (cx, cy), 10, 3)
        pygame.draw.rect(surface, self.color, self.rect, border_radius=6)
        pygame.draw.rect(surface, (255, 235, 245),
                         self.rect.inflate(-11, -11), border_radius=3)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=6)

        # Tiny health bar above enemy.
        bar_w = self.size
        pygame.draw.rect(surface, (35, 40, 58),
                         (self.x - bar_w / 2, self.y - self.size / 2 - 9,
                          bar_w, 4), border_radius=2)
        pygame.draw.rect(surface, GREEN,
                         (self.x - bar_w / 2, self.y - self.size / 2 - 9,
                          bar_w * self.health / self.max_health, 4),
                         border_radius=2)


def make_stars():
    return [[random.randrange(WIDTH), random.randrange(HEIGHT),
             random.choice((1, 1, 1, 2)), random.uniform(0.2, 0.8)]
            for _ in range(100)]


def draw_background(surface, stars, tick):
    surface.fill(BG)
    for star in stars:
        star[1] += star[3]
        if star[1] >= HEIGHT:
            star[1] = 0
            star[0] = random.randrange(WIDTH)
        b = int(80 + 90 * (0.5 + 0.5 * math.sin(tick * 0.025 + star[0])))
        pygame.draw.circle(surface, (b // 2, b, b), (int(star[0]), int(star[1])),
                           star[2])
    pygame.draw.rect(surface, (25, 44, 72), (12, 12, WIDTH - 24, HEIGHT - 24),
                     1, border_radius=18)


def draw_hud(surface, score, elapsed, player, wave):
    pygame.draw.rect(surface, PANEL, (28, 24, WIDTH - 56, 74), border_radius=14)
    pygame.draw.rect(surface, (38, 63, 95), (28, 24, WIDTH - 56, 74),
                     1, border_radius=14)

    surface.blit(SMALL.render("SCORE", True, MUTED), (48, 35))
    surface.blit(MEDIUM.render(str(score), True, CYAN), (48, 51))

    surface.blit(SMALL.render("WAVE", True, MUTED), (230, 35))
    surface.blit(FONT.render(str(wave), True, WHITE), (230, 57))

    surface.blit(SMALL.render("TIME", True, MUTED), (340, 35))
    surface.blit(FONT.render(f"{elapsed:.1f}s", True, WHITE), (340, 57))

    # Health bar
    x, y, w, h = 550, 56, 210, 15
    surface.blit(SMALL.render("HEALTH", True, MUTED), (550, 35))
    pygame.draw.rect(surface, (35, 40, 58), (x, y, w, h), border_radius=7)
    health_w = int(w * player.health / player.max_health)
    health_color = GREEN if player.health > 45 else ORANGE if player.health > 20 else RED
    if health_w:
        pygame.draw.rect(surface, health_color, (x, y, health_w, h), border_radius=7)
    surface.blit(SMALL.render(f"{player.health}%", True, WHITE), (775, 53))

    draw_text(surface, "NEON BLOCK ARENA", SMALL, CYAN, (WIDTH - 145, 35))


def reset_game():
    return Player(), [], [], [], pygame.time.get_ticks(), 0, 0, False


player, player_bullets, enemy_bullets, enemies, start_time, last_spawn, score, game_over = reset_game()
particles = []
stars = make_stars()
tick = 0
best_score = 0
final_time = 0
running = True

while running:
    CLOCK.tick(FPS)
    tick += 1
    now = pygame.time.get_ticks()
    elapsed = (now - start_time) / 1000 if not game_over else final_time
    wave = 1 + score // 10
    difficulty = elapsed + score * 0.6

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif game_over and event.key in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE):
                player, player_bullets, enemy_bullets, enemies, start_time, last_spawn, score, game_over = reset_game()
                particles = []

    keys = pygame.key.get_pressed()
    mouse_buttons = pygame.mouse.get_pressed()
    mouse_pos = pygame.mouse.get_pos()

    if not game_over:
        player.update(keys, particles)

        # Aim with mouse. Hold left mouse button or SPACE to fire.
        if keys[pygame.K_SPACE] or mouse_buttons[0]:
            player.shoot(mouse_pos, now, player_bullets)

        # Enemies spawn faster as score/time rises.
        spawn_delay = max(480, 1550 - difficulty * 18)
        max_enemies = min(12, 3 + wave)
        if now - last_spawn >= spawn_delay and len(enemies) < max_enemies:
            enemies.append(Enemy(difficulty))
            last_spawn = now

        for enemy in enemies:
            enemy.update(player, now, enemy_bullets)

        for bullet in player_bullets:
            bullet.update(particles)
            for enemy in enemies:
                if bullet.rect.colliderect(enemy.rect):
                    enemy.health -= bullet.damage
                    bullet.x = -1000  # remove after one hit
                    if enemy.health <= 0:
                        score += 1
                        for _ in range(22):
                            particles.append(Particle(enemy.x, enemy.y, enemy.color, True))
                    else:
                        for _ in range(5):
                            particles.append(Particle(enemy.x, enemy.y, WHITE))
                    break

        enemies = [e for e in enemies if e.health > 0]
        player_bullets = [b for b in player_bullets if not b.offscreen() and b.x > -500]

        for bullet in enemy_bullets:
            bullet.update(particles)
            if bullet.rect.colliderect(player.rect) and now >= player.invulnerable_until:
                player.health -= bullet.damage
                bullet.x = -1000
                player.invulnerable_until = now + 450
                for _ in range(12):
                    particles.append(Particle(player.rect.centerx,
                                              player.rect.centery, RED, True))
                if player.health <= 0:
                    player.health = 0
                    game_over = True
                    final_time = elapsed
                    best_score = max(best_score, score)
                    for _ in range(60):
                        particles.append(Particle(player.rect.centerx,
                                                  player.rect.centery, CYAN, True))

        enemy_bullets = [b for b in enemy_bullets if not b.offscreen() and b.x > -500]

        # Enemy contact also hurts, but uses the same brief damage cooldown.
        for enemy in enemies:
            if enemy.rect.colliderect(player.rect) and now >= player.invulnerable_until:
                player.health -= 18
                player.invulnerable_until = now + 650
                if player.health <= 0:
                    player.health = 0
                    game_over = True
                    final_time = elapsed
                    best_score = max(best_score, score)

    for particle in particles:
        particle.update()
    particles = [p for p in particles if p.life > 0]

    draw_background(SCREEN, stars, tick)

    # Arena playfield starts below the HUD.
    for particle in particles:
        particle.draw(SCREEN)
    for bullet in player_bullets:
        bullet.draw(SCREEN)
    for bullet in enemy_bullets:
        bullet.draw(SCREEN)
    for enemy in enemies:
        enemy.draw(SCREEN)
    if not game_over:
        player.draw(SCREEN, now)

    draw_hud(SCREEN, score, elapsed, player, wave)

    if not game_over:
        draw_text(SCREEN, "MOVE: WASD / ARROWS     AIM: MOUSE     SHOOT: SPACE / LEFT CLICK",
                  SMALL, MUTED, (WIDTH // 2, HEIGHT - 24))
    else:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((3, 5, 15, 195))
        SCREEN.blit(overlay, (0, 0))

        card = pygame.Rect(WIDTH // 2 - 250, HEIGHT // 2 - 190, 500, 380)
        pygame.draw.rect(SCREEN, (13, 20, 42), card, border_radius=24)
        pygame.draw.rect(SCREEN, (65, 83, 125), card, 2, border_radius=24)

        draw_text(SCREEN, "BLOCKED!", BIG, PINK, (WIDTH // 2, HEIGHT // 2 - 112))
        draw_text(SCREEN, "FINAL SCORE", SMALL, MUTED, (WIDTH // 2, HEIGHT // 2 - 42))
        draw_text(SCREEN, str(score), BIG, CYAN, (WIDTH // 2, HEIGHT // 2 + 20))
        draw_text(SCREEN, f"Survived {final_time:.1f}s   •   Wave {wave}",
                  FONT, WHITE, (WIDTH // 2, HEIGHT // 2 + 88))
        pygame.draw.rect(SCREEN, (25, 49, 76),
                         (WIDTH // 2 - 155, HEIGHT // 2 + 130, 310, 44),
                         border_radius=12)
        draw_text(SCREEN, "PRESS  R  TO RESTART", SMALL, WHITE,
                  (WIDTH // 2, HEIGHT // 2 + 152))
        draw_text(SCREEN, "ESC TO QUIT", SMALL, MUTED,
                  (WIDTH // 2, HEIGHT // 2 + 205))

    pygame.display.flip()

pygame.quit()
sys.exit()
