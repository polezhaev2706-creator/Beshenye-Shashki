"""Геометрия трассы, управление и отрисовка."""
from functools import lru_cache

import pygame as pg

ICE = "#69ffe2"
WHITE = "#eefaff"
NIGHT = "#091426"
LANES = (155, 265, 375, 485)


@lru_cache(maxsize=24)
def font(size):
    """Переиспользовать шрифт одного размера."""
    return pg.font.SysFont("segoeui,dejavusans,arial", size, bold=True)


def label(screen, value, x, y, size=20, color=WHITE):
    """Вывести подпись по центру заданной точки."""
    image = font(size).render(str(value), True, color)
    screen.blit(image, image.get_rect(center=(x, y)))


def car(screen, x, y, color):
    """Нарисовать автомобиль относительно центра кузова."""
    def box(c, dx, dy, width, height, radius=3):
        pg.draw.rect(screen, c, (x + dx, y + dy, width, height), border_radius=radius)

    box("#08101f", -24, -36, 52, 86, 12)
    for side in (-25, 17):
        for top in (-29, 15):
            box("#060c1b", side, top, 8, 17)
    box(color, -22, -42, 44, 84, 10)
    box("#203455", -17, -23, 34, 48, 8)
    box("#46759a", -13, -20, 26, 8)
    box(color, -15, -7, 30, 21, 5)
    for left in (-17, 7):
        box(WHITE, left, -39, 10, 5)
        box("#ff345c", left, 34, 10, 5)


class Road:
    """Тренировочная трасса с плавным рулевым управлением."""

    def __init__(self, args):
        self.args = args
        self.reset()

    def reset(self):
        """Начать движение с исходной скоростью."""
        self.x = LANES[1]
        self.distance = 0
        self.speed = {"easy": 230, "normal": 300, "hard": 380}[self.args.difficulty]
        self.paused = False

    def escape(self):
        """В тренировочной версии Escape закрывает окно."""
        return True

    def click(self, pos):
        """В тренировке управление только клавиатурное."""

    def close(self):
        """Завершить тренировку без записи результата."""

    def key(self, key):
        """Обработать паузу и перезапуск."""
        if key in (pg.K_p, pg.K_SPACE):
            self.paused = not self.paused
        if key == pg.K_r:
            self.reset()

    def update(self, dt, direction):
        """Сдвинуть игрока и разметку с учётом времени кадра."""
        self.x = max(125, min(515, self.x + direction * dt * 430))
        self.distance += self.speed * dt

    def draw(self, screen):
        """Нарисовать заснеженную обочину и четыре полосы."""
        screen.fill("#153052")
        shift = int(self.distance)
        for i in range(90):
            x = (i * 197) % 640
            y = (i * 89 + shift // 2) % 680
            pg.draw.circle(screen, "#83bcda", (x, y), 1 + i % 2)
        pg.draw.rect(screen, "#202c45", (100, 0, 440, 680))
        for x in (210, 320, 430):
            for y in range(shift % 80 - 80, 680, 80):
                pg.draw.rect(screen, "#61718b", (x - 2, y, 4, 38))
        for x in (92, 540):
            pg.draw.rect(screen, WHITE, (x, 0, 8, 680))
            for y in range(shift % 64 - 64, 680, 64):
                pg.draw.rect(screen, "#18b6c5", (x, y, 8, 32))
                tree = x - 43 if x < 100 else x + 51
                pg.draw.polygon(screen, "#42849c", [(tree, y), (tree-20, y+45), (tree+20, y+45)])
                pg.draw.polygon(screen, WHITE, [(tree, y), (tree-12, y+24), (tree+12, y+24)])
        car(screen, self.x, 560, ICE)
        self.overlay(screen)

    def overlay(self, screen):
        """Показать дистанцию и состояние паузы."""
        pg.draw.rect(screen, NIGHT, (0, 0, 640, 60))
        label(screen, "БЕШЕНЫЕ ШАШКИ", 110, 29, 19, ICE)
        label(screen, f"{int(self.distance / 10)} м", 530, 29)
        if self.paused:
            label(screen, "ПАУЗА", 320, 310, 38)

