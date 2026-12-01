import pygame
import random
import math
import sys

pygame.init()

# ------------------------------------------------------------
# NEON DODGE - polished arcade survival game
# ------------------------------------------------------------
WIDTH, HEIGHT = 900, 650
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON DODGE")
CLOCK = pygame.time.Clock()
FPS = 60

BG = (7, 10, 24)
PANEL = (14, 20, 40)
WHITE = (235, 245, 255)
MUTED = (115, 139, 174)
CYAN = (60, 235, 255)
PINK = (255, 65, 145)
ORANGE = (255, 165, 75)
PURPLE = (150, 105, 255)

FONT = pygame.font.SysFont("arial", 24, bold=True)
SMALL = pygame.font.SysFont("arial", 16, bold=True)
MEDIUM = pygame.font.SysFont("arial", 34, bold=True)
BIG = pygame.font.SysFont("arial", 68, bold=True)

screen_rect = SCREEN.get_rect()


def clamp(value, low, high):
    return max(low, min(high, value))


def glow_circle(surface, color, pos, radius, strength=3):
    # Layered translucent circles create a soft neon glow.
    for i in range(strength, 0, -1):
        r = radius + i * 5
        alpha = max(8, 34 - i * 6)
        layer = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(layer, (*color, alpha), (r + 1, r + 1), r)
        surface.blit(layer, (pos[0] - r - 1, pos[1] - r - 1))
    pygame.draw.circle(surface, color, pos, radius)


def draw_text(surface, text, font, color, center):
    image = font.render(text, True, color)
    surface.blit(image, image.get_rect(center=center))


class Particle:
    def __init__(self, x, y, color, burst=False):
        self.x = float(x)
        self.y = float(y)
        angle = random.random() * math.tau
        speed = random.uniform(1.0, 5.0 if burst else 2.2)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.randint(18, 38) if burst else random.randint(12, 24)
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
        radius = max(1, int(self.radius * self.life / self.max_life))
        alpha = int(255 * self.life / self.max_life)
        dot = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(dot, (*self.color, alpha),
                           (radius * 2, radius * 2), radius)
        surface.blit(dot, (self.x - radius * 2, self.y - radius * 2))


class Projectile:
    def __init__(self, speed):
        self.size = random.randint(18, 25)
        self.speed = speed
        self.direction = random.choice(("top", "bottom", "left", "right"))
        self.color = random.choice((PINK, ORANGE, PURPLE))

        if self.direction == "top":
            self.x, self.y = random.randint(40, WIDTH - 40), -30
            self.vx, self.vy = 0, speed
        elif self.direction == "bottom":
            self.x, self.y = random.randint(40, WIDTH - 40), HEIGHT + 30
            self.vx, self.vy = 0, -speed
        elif self.direction == "left":
            self.x, self.y = -30, random.randint(40, HEIGHT - 40)
            self.vx, self.vy = speed, 0
        else:
            self.x, self.y = WIDTH + 30, random.randint(40, HEIGHT - 40)
            self.vx, self.vy = -speed, 0

        self.rect = pygame.Rect(0, 0, self.size, self.size)
        self.rect.center = (round(self.x), round(self.y))
        self.trail_timer = 0

    def update(self, particles):
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))
        self.trail_timer += 1
        if self.trail_timer % 3 == 0:
            particles.append(Particle(self.x, self.y, self.color))

    def draw(self, surface):
        angle = math.atan2(self.vy, self.vx)
        length = self.size * 1.35
        half_width = self.size * 0.48
        tip = (self.x + math.cos(angle) * length / 2,
               self.y + math.sin(angle) * length / 2)
        back = (self.x - math.cos(angle) * length / 2,
                self.y - math.sin(angle) * length / 2)
        perp = (-math.sin(angle), math.cos(angle))
        p1 = (back[0] + perp[0] * half_width,
              back[1] + perp[1] * half_width)
        p2 = (back[0] - perp[0] * half_width,
              back[1] - perp[1] * half_width)

        glow_circle(surface, self.color, (int(self.x), int(self.y)), 5, 2)
        pygame.draw.polygon(surface, self.color, [tip, p1, p2])
        pygame.draw.line(surface, WHITE, back, tip, 2)

    def off_screen(self):
        return (self.x < -60 or self.x > WIDTH + 60 or
                self.y < -60 or self.y > HEIGHT + 60)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(0, 0, 30, 30)
        self.rect.center = (WIDTH // 2, HEIGHT // 2)
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.speed = 5.2
        self.trail_timer = 0

    def update(self, keys, particles):
        dx = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(
            keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = int(keys[pygame.K_DOWN] or keys[pygame.K_s]) - int(
            keys[pygame.K_UP] or keys[pygame.K_w])
        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071

        self.x += dx * self.speed
        self.y += dy * self.speed
        self.x = clamp(self.x, 0, WIDTH - self.rect.width)
        self.y = clamp(self.y, 0, HEIGHT - self.rect.height)
        self.rect.topleft = (round(self.x), round(self.y))

        self.trail_timer += 1
        if self.trail_timer % 3 == 0:
            particles.append(Particle(self.rect.centerx, self.rect.centery, CYAN))

    def draw(self, surface):
        cx, cy = self.rect.center
        glow_circle(surface, CYAN, (cx, cy), 12, 4)
        pygame.draw.rect(surface, CYAN, self.rect, border_radius=7)
        inner = self.rect.inflate(-9, -9)
        pygame.draw.rect(surface, (220, 255, 255), inner, border_radius=4)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=7)


def make_stars(count=95):
    stars = []
    for _ in range(count):
        stars.append([random.randrange(WIDTH), random.randrange(HEIGHT),
                      random.choice((1, 1, 1, 2)), random.uniform(0.2, 0.8)])
    return stars


def draw_background(surface, stars, tick):
    surface.fill(BG)
    # Subtle moving starfield.
    for star in stars:
        star[1] += star[3]
        if star[1] >= HEIGHT:
            star[1] = 0
            star[0] = random.randrange(WIDTH)
        brightness = int(80 + 100 * (0.5 + 0.5 * math.sin(tick * 0.025 + star[0])))
        pygame.draw.circle(surface, (brightness // 2, brightness, brightness),
                           (int(star[0]), int(star[1])), star[2])

    # Framed playfield.
    pygame.draw.rect(surface, (25, 44, 72), (12, 12, WIDTH - 24, HEIGHT - 24),
                     1, border_radius=18)
    pygame.draw.rect(surface, (14, 25, 48), (20, 20, WIDTH - 40, HEIGHT - 40),
                     1, border_radius=15)


def draw_hud(surface, elapsed, best, speed):
    # Top HUD panel
    pygame.draw.rect(surface, PANEL, (30, 28, WIDTH - 60, 66), border_radius=14)
    pygame.draw.rect(surface, (38, 63, 95), (30, 28, WIDTH - 60, 66),
                     1, border_radius=14)

    surface.blit(SMALL.render("SURVIVAL TIME", True, MUTED), (52, 40))
    surface.blit(MEDIUM.render(f"{elapsed:05.1f}s", True, CYAN), (50, 57))

    surface.blit(SMALL.render("BEST", True, MUTED), (WIDTH - 205, 40))
    surface.blit(FONT.render(f"{best:.1f}s", True, WHITE), (WIDTH - 205, 59))

    surface.blit(SMALL.render("THREAT LEVEL", True, MUTED), (WIDTH - 115, 40))
    level = min(99, 1 + int(elapsed // 8))
    surface.blit(FONT.render(f"{level:02d}", True, PINK), (WIDTH - 115, 59))

    # Difficulty meter
    meter_x, meter_y, meter_w = 45, HEIGHT - 38, WIDTH - 90
    pygame.draw.rect(surface, (24, 34, 58), (meter_x, meter_y, meter_w, 7),
                     border_radius=4)
    progress = min(1, elapsed / 90)
    pygame.draw.rect(surface, PINK, (meter_x, meter_y, int(meter_w * progress), 7),
                     border_radius=4)


def reset_game():
    return Player(), [], [], pygame.time.get_ticks(), 0, False


player, projectiles, particles, start_time, last_spawn, game_over = reset_game()
stars = make_stars()
best_score = 0.0
tick = 0
running = True
final_score = 0.0

while running:
    CLOCK.tick(FPS)
    tick += 1
    now = pygame.time.get_ticks()
    elapsed = (now - start_time) / 1000 if not game_over else final_score

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif game_over and event.key in (pygame.K_r, pygame.K_SPACE, pygame.K_RETURN):
                player, projectiles, particles, start_time, last_spawn, game_over = reset_game()

    keys = pygame.key.get_pressed()

    if not game_over:
        player.update(keys, particles)

        speed = 3.0 + elapsed * 0.15
        spawn_interval = max(190, 820 - elapsed * 12.5)
        if now - last_spawn >= spawn_interval:
            projectiles.append(Projectile(speed))
            last_spawn = now

        for arrow in projectiles:
            arrow.update(particles)
            if player.rect.colliderect(arrow.rect):
                game_over = True
                final_score = elapsed
                best_score = max(best_score, final_score)
                for _ in range(55):
                    particles.append(Particle(player.rect.centerx,
                                              player.rect.centery, CYAN, True))
                break

        projectiles = [a for a in projectiles if not a.off_screen()]

    for particle in particles:
        particle.update()
    particles = [p for p in particles if p.life > 0]

    draw_background(SCREEN, stars, tick)

    for particle in particles:
        particle.draw(SCREEN)
    for arrow in projectiles:
        arrow.draw(SCREEN)

    if not game_over:
        player.draw(SCREEN)

    draw_hud(SCREEN, elapsed, best_score, 3.0 + elapsed * 0.15)

    if not game_over:
        hint = SMALL.render("MOVE: ARROW KEYS / WASD     •     AVOID THE NEON ARROWS",
                            True, MUTED)
        SCREEN.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 65)))
    else:
        # Dim overlay and centered end card.
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((3, 5, 15, 190))
        SCREEN.blit(overlay, (0, 0))

        card = pygame.Rect(WIDTH // 2 - 245, HEIGHT // 2 - 180, 490, 360)
        pygame.draw.rect(SCREEN, (13, 20, 42), card, border_radius=24)
        pygame.draw.rect(SCREEN, (65, 83, 125), card, 2, border_radius=24)

        draw_text(SCREEN, "RUN ENDED", BIG, PINK, (WIDTH // 2, HEIGHT // 2 - 105))
        draw_text(SCREEN, "SURVIVAL TIME", SMALL, MUTED,
                  (WIDTH // 2, HEIGHT // 2 - 35))
        draw_text(SCREEN, f"{final_score:.1f}s", BIG, CYAN,
                  (WIDTH // 2, HEIGHT // 2 + 25))
        draw_text(SCREEN, f"BEST: {best_score:.1f}s", FONT, WHITE,
                  (WIDTH // 2, HEIGHT // 2 + 88))

        pygame.draw.rect(SCREEN, (25, 49, 76),
                         (WIDTH // 2 - 150, HEIGHT // 2 + 125, 300, 42),
                         border_radius=12)
        draw_text(SCREEN, "PRESS  R  TO RESTART", SMALL, WHITE,
                  (WIDTH // 2, HEIGHT // 2 + 146))
        draw_text(SCREEN, "ESC TO QUIT", SMALL, MUTED,
                  (WIDTH // 2, HEIGHT // 2 + 195))

    pygame.display.flip()

pygame.quit()
sys.exit()
