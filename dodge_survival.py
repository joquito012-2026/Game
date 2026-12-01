import pygame
import random
import math
import sys

pygame.init()

# Window setup
WIDTH, HEIGHT = 800, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dodge Survival")
CLOCK = pygame.time.Clock()

# Colors
BACKGROUND = (18, 22, 35)
PLAYER_COLOR = (55, 160, 255)
ARROW_COLOR = (255, 75, 75)
WHITE = (245, 245, 245)
GRAY = (150, 160, 175)

# Fonts
FONT = pygame.font.SysFont("arial", 28, bold=True)
SMALL_FONT = pygame.font.SysFont("arial", 20)
BIG_FONT = pygame.font.SysFont("arial", 58, bold=True)

# Player settings
PLAYER_SIZE = 30
PLAYER_SPEED = 5


class Projectile:
    def __init__(self, speed):
        self.size = random.randint(18, 26)
        self.speed = speed
        self.direction = random.choice(("top", "bottom", "left", "right"))

        if self.direction == "top":
            self.x = random.randint(0, WIDTH)
            self.y = -self.size
            self.vx, self.vy = 0, speed
        elif self.direction == "bottom":
            self.x = random.randint(0, WIDTH)
            self.y = HEIGHT + self.size
            self.vx, self.vy = 0, -speed
        elif self.direction == "left":
            self.x = -self.size
            self.y = random.randint(0, HEIGHT)
            self.vx, self.vy = speed, 0
        else:
            self.x = WIDTH + self.size
            self.y = random.randint(0, HEIGHT)
            self.vx, self.vy = -speed, 0

        self.rect = pygame.Rect(0, 0, self.size, self.size)
        self.rect.center = (self.x, self.y)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))

    def draw(self, surface):
        # Draw an arrow pointing in its direction of travel.
        angle = math.atan2(self.vy, self.vx)
        length = self.size
        width = self.size * 0.55

        tip = (self.x + math.cos(angle) * length / 2,
               self.y + math.sin(angle) * length / 2)
        back = (self.x - math.cos(angle) * length / 2,
                self.y - math.sin(angle) * length / 2)
        perp = (-math.sin(angle), math.cos(angle))
        base1 = (back[0] + perp[0] * width / 2,
                 back[1] + perp[1] * width / 2)
        base2 = (back[0] - perp[0] * width / 2,
                 back[1] - perp[1] * width / 2)

        pygame.draw.polygon(surface, ARROW_COLOR, [tip, base1, base2])
        pygame.draw.line(surface, ARROW_COLOR, back, tip, 4)

    def off_screen(self):
        margin = 40
        return (
            self.x < -margin or self.x > WIDTH + margin
            or self.y < -margin or self.y > HEIGHT + margin
        )


def reset_game():
    player = pygame.Rect(
        WIDTH // 2 - PLAYER_SIZE // 2,
        HEIGHT // 2 - PLAYER_SIZE // 2,
        PLAYER_SIZE,
        PLAYER_SIZE
    )
    return player, [], pygame.time.get_ticks(), 0, False


player, projectiles, start_time, last_spawn, game_over = reset_game()
best_score = 0
running = True

while running:
    dt = CLOCK.tick(60) / 1000
    current_time = pygame.time.get_ticks()
    elapsed = (current_time - start_time) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif game_over and event.key == pygame.K_r:
                player, projectiles, start_time, last_spawn, game_over = reset_game()

    keys = pygame.key.get_pressed()

    if not game_over:
        # Move player, allowing diagonal movement at a consistent speed.
        move_x = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        move_y = int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP])
        if move_x and move_y:
            move_x *= 0.7071
            move_y *= 0.7071

        player.x += round(move_x * PLAYER_SPEED)
        player.y += round(move_y * PLAYER_SPEED)
        player.clamp_ip(SCREEN.get_rect())

        # Difficulty increases over time.
        arrow_speed = 3.0 + elapsed * 0.16
        spawn_interval = max(180, 850 - elapsed * 13)

        if current_time - last_spawn >= spawn_interval:
            projectiles.append(Projectile(arrow_speed))
            last_spawn = current_time

        # Update projectiles and check collisions.
        for arrow in projectiles:
            arrow.update()
            if player.colliderect(arrow.rect):
                game_over = True
                best_score = max(best_score, elapsed)
                break

        projectiles = [arrow for arrow in projectiles if not arrow.off_screen()]

    # Draw everything.
    SCREEN.fill(BACKGROUND)

    # Subtle center grid
    for x in range(0, WIDTH, 50):
        pygame.draw.line(SCREEN, (27, 32, 47), (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, 50):
        pygame.draw.line(SCREEN, (27, 32, 47), (0, y), (WIDTH, y), 1)

    for arrow in projectiles:
        arrow.draw(SCREEN)

    pygame.draw.rect(SCREEN, PLAYER_COLOR, player, border_radius=5)

    score_text = FONT.render(f"Time: {elapsed:.1f}s", True, WHITE)
    SCREEN.blit(score_text, (20, 18))

    difficulty_text = SMALL_FONT.render(
        f"Arrow speed: {3.0 + elapsed * 0.16:.1f}", True, GRAY
    )
    SCREEN.blit(difficulty_text, (20, 55))

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        SCREEN.blit(overlay, (0, 0))

        title = BIG_FONT.render("GAME OVER", True, ARROW_COLOR)
        score = FONT.render(f"You survived {elapsed:.1f} seconds", True, WHITE)
        restart = SMALL_FONT.render("Press R to play again  |  ESC to quit", True, WHITE)

        SCREEN.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 65)))
        SCREEN.blit(score, score.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        SCREEN.blit(restart, restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 55)))

    pygame.display.flip()

pygame.quit()
sys.exit()
