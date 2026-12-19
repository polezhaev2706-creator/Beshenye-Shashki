"""Поток машин, постепенное ускорение и столкновения."""
from dataclasses import dataclass
import random

import pygame as pg
from game.road import Road, LANES, car, label, NIGHT

COLORS = ("#ff9663", "#f56989", "#b299ff", "#ffda77")


@dataclass
class Rival:
    """Соперник с центром в точке x, y."""

    x: int
    y: float
    color: str
    passed: bool = False

    def touches(self, x):
        """Проверить пересечение кузовов с небольшим допуском."""
        return abs(self.x - x) < 42 and abs(self.y - 560) < 80


class Race(Road):
    """Заезд с группами машин и ограниченным числом попыток."""

    def reset(self):
        """Очистить трассу и восстановить запас попыток."""
        super().reset()
        self.cars = []
        self.remaining = self.args.lives
        self.overtakes = 0
        self.cooldown = 0
        self.gap = 0
        self.finished = False

    def spawn(self):
        """Занять одну или две разные полосы, оставляя проход."""
        pair = {"easy": .15, "normal": .4, "hard": .65}[self.args.difficulty]
        count = 2 if random.random() < pair else 1
        for lane in random.sample(LANES, count):
            self.cars.append(Rival(lane, -45, random.choice(COLORS)))
        ranges = {"easy": (450, 530), "normal": (390, 470), "hard": (365, 410)}
        self.gap = random.randint(*ranges[self.args.difficulty])

    def update(self, dt, direction):
        """Переместить поток, учесть обгоны и однократный урон."""
        if self.finished:
            return
        self.speed = min(520, self.speed + dt * 4)
        super().update(dt, direction)
        self.cooldown = max(0, self.cooldown - dt)
        advance = self.speed * dt
        self.gap -= advance
        if self.gap <= 0:
            self.spawn()
        for rival in self.cars:
            rival.y += advance
            if not self.cooldown and rival.touches(self.x):
                self.remaining -= 1
                self.cooldown = 1.2
                self.cars.clear()
                self.gap = 170
                self.finished = self.remaining == 0
                return
            if rival.y >= 644 and not rival.passed:
                rival.passed = True
                self.overtakes += 1
        self.cars = [r for r in self.cars if r.y < 730]

    def key(self, key):
        """После аварии разрешить только перезапуск."""
        if not self.finished or key == pg.K_r:
            super().key(key)

    def overlay(self, screen):
        """Показать трафик, попытки и защиту после удара."""
        for rival in self.cars:
            car(screen, rival.x, rival.y, rival.color)
        if self.cooldown:
            pg.draw.circle(screen, "#ffbd68", (self.x, 560), 52, 3)
        super().overlay(screen)
        label(screen, f"Жизни  {self.remaining}", 316, 29)
        if self.finished:
            pg.draw.rect(screen, NIGHT, (110, 251, 420, 116), border_radius=18)
            label(screen, "ЗАЕЗД ОКОНЧЕН", 320, 287, 28)
            label(screen, "R   /   Повтор", 320, 331)
