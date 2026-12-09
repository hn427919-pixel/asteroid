"""Игровая логика: движение объектов, стрельба и столкновения."""

import math
import random
from dataclasses import dataclass

import settings as cfg


@dataclass
class Body:
    """Общий движущийся объект игрового мира."""
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    angle: float = 0.0
    spin: float = 0.0

    def move(self, dt):
        """Перемещает объект; при выходе за край возвращает его с другой стороны."""
        self.x = (self.x + self.vx * dt) % cfg.WIDTH
        self.y = (self.y + self.vy * dt) % cfg.HEIGHT
        self.angle = (self.angle + self.spin * dt) % math.tau

    def distance(self, other):
        """Находит кратчайшее расстояние между объектами с учётом краёв экрана."""
        dx = (self.x - other.x + cfg.WIDTH / 2) % cfg.WIDTH - cfg.WIDTH / 2
        dy = (self.y - other.y + cfg.HEIGHT / 2) % cfg.HEIGHT - cfg.HEIGHT / 2
        return math.hypot(dx, dy)


@dataclass
class Missile(Body):
    """Ракета с ограниченным временем существования."""
    remaining: float = cfg.SHOT_LIFETIME


@dataclass
class Blast:
    """Данные для отображения взрыва."""
    x: float
    y: float
    age: float = 0.0


class Game:
    """Хранит состояние раунда и обновляет игровую физику."""

    def __init__(self):
        self.start()
        self.active = False

    def start(self):
        """Начинает новый раунд и сбрасывает счётчики."""
        self.active = True
        self.score = 0
        self.lives = cfg.LIVES
        self.ship = Body(cfg.WIDTH / 2, cfg.HEIGHT / 2)
        self.rocks = []
        self.shots = []
        self.blasts = []
        self.spawn_timer = 0.0
        self.reload_timer = 0.0
        for _ in range(cfg.START_ASTEROIDS):
            self.spawn_rock()

    def spawn_rock(self, force=False):
        """Создаёт астероид со случайными координатами, скоростью и вращением."""
        for _ in range(30):
            rock = Body(random.randrange(cfg.WIDTH), random.randrange(cfg.HEIGHT))
            if force or rock.distance(self.ship) >= cfg.SAFE_DISTANCE:
                direction = random.random() * math.tau
                speed = random.uniform(cfg.ROCK_SPEED_MIN, cfg.ROCK_SPEED_MAX)
                rock.vx = math.cos(direction) * speed
                rock.vy = math.sin(direction) * speed
                rock.angle = random.random() * math.tau
                rock.spin = random.uniform(-cfg.ROCK_SPIN, cfg.ROCK_SPIN)
                self.rocks.append(rock)
                return

    def control_ship(self, keys, dt):
        """Поворачивает корабль, разгоняет его и выпускает ракеты."""
        if keys[pygame_key("left")]:
            self.ship.angle -= math.radians(cfg.TURN_SPEED) * dt
        if keys[pygame_key("right")]:
            self.ship.angle += math.radians(cfg.TURN_SPEED) * dt

        dx = math.cos(self.ship.angle)
        dy = math.sin(self.ship.angle)

        if keys[pygame_key("up")]:
            self.ship.vx += dx * cfg.ACCELERATION * dt
            self.ship.vy += dy * cfg.ACCELERATION * dt
            speed = math.hypot(self.ship.vx, self.ship.vy)
            if speed > cfg.MAX_SPEED:
                scale = cfg.MAX_SPEED / speed
                self.ship.vx *= scale
                self.ship.vy *= scale
        else:
            damping = math.exp(-cfg.DRAG * dt)
            self.ship.vx *= damping
            self.ship.vy *= damping

        self.ship.move(dt)

        self.reload_timer -= dt
        if keys[pygame_key("space")] and self.reload_timer <= 0:
            self.shots.append(Missile(
                self.ship.x + dx * cfg.SHIP_RADIUS,
                self.ship.y + dy * cfg.SHIP_RADIUS,
                self.ship.vx + dx * cfg.SHOT_SPEED,
                self.ship.vy + dy * cfg.SHOT_SPEED,
            ))
            self.reload_timer = cfg.RELOAD_TIME

    def check_collisions(self):
        """Проверяет попадания ракет и столкновения корабля с астероидами."""
        for shot in self.shots[:]:
            for rock in self.rocks[:]:
                if shot.distance(rock) <= cfg.SHOT_RADIUS + cfg.ROCK_RADIUS:
                    self.rocks.remove(rock)
                    self.shots.remove(shot)
                    self.blasts.append(Blast(rock.x, rock.y))
                    self.score += 1
                    break

        for rock in self.rocks[:]:
            if self.ship.distance(rock) <= cfg.SHIP_RADIUS + cfg.ROCK_RADIUS:
                self.rocks.remove(rock)
                self.blasts.append(Blast(rock.x, rock.y))
                self.lives -= 1
                if self.lives < 0:
                    self.lives = 0
                    self.active = False
                else:
                    self.ship = Body(cfg.WIDTH / 2, cfg.HEIGHT / 2)
                break

    def step(self, keys, dt):
        """Выполняет один кадр игровой логики."""
        if not self.active:
            return

        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_rock()
            self.spawn_timer = cfg.SPAWN_INTERVAL

        self.control_ship(keys, dt)

        for rock in self.rocks:
            rock.move(dt)
        for shot in self.shots:
            shot.move(dt)
            shot.remaining -= dt
        self.shots = [shot for shot in self.shots if shot.remaining > 0]

        for blast in self.blasts:
            blast.age += dt
        self.blasts = [blast for blast in self.blasts if blast.age < cfg.BLAST_TIME]

        self.check_collisions()


# Клавиши хранятся в словаре Pygame; эта функция позволяет не импортировать
# Pygame в модуль игровой логики и оставить его независимым от графики.
def pygame_key(name):
    """Возвращает строковый идентификатор клавиши для словаря управления."""
    return name
