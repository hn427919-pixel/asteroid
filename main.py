"""Графическая часть игры «Астероиды» на библиотеке Pygame."""

import math
import random
import pygame

import settings as cfg
from game import Game


BACKGROUND = (5, 10, 24)
WHITE = (235, 245, 255)
MINT = (110, 235, 205)
ORANGE = (255, 190, 90)
ROCK_COLOR = (155, 170, 190)


def draw_ship(screen, ship, thrust=False):
    """Рисует корабль в соответствии с его углом поворота."""
    angle = ship.angle
    forward = (math.cos(angle), math.sin(angle))
    side = (-math.sin(angle), math.cos(angle))
    nose = (ship.x + forward[0] * 19, ship.y + forward[1] * 19)
    rear_left = (ship.x - forward[0] * 13 + side[0] * 11,
                 ship.y - forward[1] * 13 + side[1] * 11)
    rear_right = (ship.x - forward[0] * 13 - side[0] * 11,
                  ship.y - forward[1] * 13 - side[1] * 11)
    points = [nose, rear_left, rear_right]
    pygame.draw.polygon(screen, WHITE, points, 2)
    if thrust:
        flame = (ship.x - forward[0] * 25, ship.y - forward[1] * 25)
        pygame.draw.line(screen, ORANGE, rear_left, flame, 3)
        pygame.draw.line(screen, ORANGE, rear_right, flame, 3)


def draw_rock(screen, rock):
    """Рисует многоугольный астероид с небольшими неровностями."""
    points = []
    for i in range(10):
        angle = rock.angle + i * math.tau / 10
        radius = cfg.ROCK_RADIUS * (0.78 + 0.18 * math.sin(i * 12.3))
        points.append((rock.x + math.cos(angle) * radius,
                       rock.y + math.sin(angle) * radius))
    pygame.draw.polygon(screen, ROCK_COLOR, points, 2)


def draw_wrapped(screen, draw_function, obj, radius):
    """Рисует объект также у противоположного края, если он рядом с границей."""
    xs = [obj.x]
    ys = [obj.y]
    if obj.x < radius:
        xs.append(obj.x + cfg.WIDTH)
    elif obj.x > cfg.WIDTH - radius:
        xs.append(obj.x - cfg.WIDTH)
    if obj.y < radius:
        ys.append(obj.y + cfg.HEIGHT)
    elif obj.y > cfg.HEIGHT - radius:
        ys.append(obj.y - cfg.HEIGHT)

    original_x, original_y = obj.x, obj.y
    for x in xs:
        for y in ys:
            obj.x, obj.y = x, y
            draw_function(screen, obj)
    obj.x, obj.y = original_x, original_y


def draw_game(screen, game, font, small_font, stars):
    """Отображает фон, игровые объекты, счёт и стартовое меню."""
    screen.fill(BACKGROUND)
    for star in stars:
        pygame.draw.circle(screen, (95, 115, 145), star, 1)

    if game.active:
        draw_wrapped(screen, lambda s, obj: draw_ship(s, obj, pygame.key.get_pressed()[pygame.K_UP]),
                     game.ship, cfg.SHIP_RADIUS + 8)
        for rock in game.rocks:
            draw_wrapped(screen, draw_rock, rock, cfg.ROCK_RADIUS)
        for shot in game.shots:
            pygame.draw.circle(screen, ORANGE, (int(shot.x), int(shot.y)), cfg.SHOT_RADIUS)
        for blast in game.blasts:
            progress = blast.age / cfg.BLAST_TIME
            radius = int(5 + progress * 28)
            color = (255, max(80, int(220 * (1 - progress))), 80)
            pygame.draw.circle(screen, color, (int(blast.x), int(blast.y)), radius, 2)
    else:
        panel = pygame.Rect(150, 175, cfg.WIDTH - 300, 210)
        pygame.draw.rect(screen, (15, 30, 48), panel, border_radius=12)
        pygame.draw.rect(screen, MINT, panel, 2, border_radius=12)
        title = font.render("ASTEROIDS", True, WHITE)
        message = small_font.render("Нажми ENTER, чтобы начать игру", True, MINT)
        controls = small_font.render("← → поворот   ↑ двигатель   ПРОБЕЛ выстрел", True, WHITE)
        screen.blit(title, title.get_rect(center=(cfg.WIDTH / 2, 235)))
        screen.blit(message, message.get_rect(center=(cfg.WIDTH / 2, 300)))
        screen.blit(controls, controls.get_rect(center=(cfg.WIDTH / 2, 345)))

    lives_text = small_font.render(f"ЖИЗНИ: {game.lives}", True, MINT)
    score_text = small_font.render(f"СЧЁТ: {game.score:03d}", True, WHITE)
    screen.blit(lives_text, (20, 18))
    screen.blit(score_text, (cfg.WIDTH - score_text.get_width() - 20, 18))


def main():
    """Создаёт окно Pygame и запускает главный игровой цикл."""
    pygame.init()
    screen = pygame.display.set_mode((cfg.WIDTH, cfg.HEIGHT))
    pygame.display.set_caption("Астероиды — Pygame")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 42, bold=True)
    small_font = pygame.font.SysFont("arial", 19)
    stars = [(random.randrange(cfg.WIDTH), random.randrange(cfg.HEIGHT))
             for _ in range(100)]
    game = Game()
    running = True

    while running:
        dt = min(clock.tick(cfg.FPS) / 1000, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_RETURN and not game.active:
                    game.start()

        keys = {
            "left": pygame.key.get_pressed()[pygame.K_LEFT],
            "right": pygame.key.get_pressed()[pygame.K_RIGHT],
            "up": pygame.key.get_pressed()[pygame.K_UP],
            "space": pygame.key.get_pressed()[pygame.K_SPACE],
        }
        game.step(keys, dt)
        draw_game(screen, game, font, small_font, stars)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
