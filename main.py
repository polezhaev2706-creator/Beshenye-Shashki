"""Запуск самой полной установленной версии трассы."""
import argparse
from importlib.util import find_spec

import pygame as pg
from game.road import Road


def options(argv=None):
    """Проверить настройки гонки."""
    parser = argparse.ArgumentParser(description="Бешеные шашки")
    parser.add_argument("--player", default="Пилот")
    parser.add_argument("--difficulty", choices=["easy", "normal", "hard"], default="normal")
    parser.add_argument("--lives", type=int, choices=range(1, 6), default=3)
    return parser.parse_args(argv)


def build(args):
    """Подключить доступные игровые модули."""
    if find_spec("game.session"):
        from game.session import Session
        return Session(args)
    if find_spec("game.traffic"):
        from game.traffic import Race
        return Race(args)
    return Road(args)


def main():
    """Обрабатывать события и ограничивать частоту кадров."""
    args = options()
    pg.init()
    try:
        screen = pg.display.set_mode((640, 680))
        pg.display.set_caption("Бешеные шашки")
        clock = pg.time.Clock()
        game = build(args)
        while True:
            dt = min(clock.tick(60) / 1000, 0.05)
            for event in pg.event.get():
                if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE and game.escape()):
                    game.close()
                    return
                if event.type == pg.KEYDOWN:
                    if event.key != pg.K_ESCAPE:
                        game.key(event.key)
                if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    game.click(event.pos)
                if getattr(game, "quit_requested", False):
                    game.close()
                    return
                if event.type == pg.WINDOWFOCUSLOST:
                    game.paused = not getattr(game, "menu", False) and not getattr(game, "finished", False)
            keys = pg.key.get_pressed()
            direction = int(keys[pg.K_RIGHT] or keys[pg.K_d]) - int(keys[pg.K_LEFT] or keys[pg.K_a])
            if not game.paused:
                game.update(dt, direction)
            game.draw(screen)
            pg.display.flip()
    finally:
        pg.quit()


if __name__ == '__main__':
    main()



