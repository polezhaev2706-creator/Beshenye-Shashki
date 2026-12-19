"""Меню, подсчёт очков и история заездов."""
import json
from datetime import datetime
from pathlib import Path

import pygame as pg
from game.road import ICE, NIGHT, label
from .traffic import Race

RESULTS = Path(__file__).resolve().parents[1] / "results" / "results.json"


class History:
    """Хранилище с заменой файла только после успешной записи."""

    def __init__(self, path=RESULTS):
        self.path = path

    def read(self):
        """Прочитать историю, сохранив повреждённый файл без изменений."""
        if not self.path.exists():
            return []
        rows = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(rows, list) or not all(
            isinstance(row, dict) and isinstance(row.get("score"), int) for row in rows
        ):
            raise ValueError("Неверный формат истории")
        return rows

    def append(self, row):
        """Добавить один результат в массив JSON."""
        rows = self.read()
        rows.append(row)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(self.path)


LEVELS = {"easy": "Лёгкая", "normal": "Обычная", "hard": "Сложная"}
BUTTONS = [pg.Rect(95 + i * 152, 267, 146, 50) for i in range(3)]
START = pg.Rect(95, 348, 450, 58)
EXIT = pg.Rect(214, 420, 212, 43)
BACK = pg.Rect(240, 66, 160, 36)


class Session(Race):
    """Заезд с меню, рекордом и сохранением при выходе."""

    def __init__(self, args, history=None):
        self.history = history or History()
        self.warning = ""
        self.quit_requested = False
        super().__init__(args)
        self.menu = True
        self.select(args.difficulty)

    def select(self, level):
        """Выбрать сложность и показать её рекорд."""
        self.args.difficulty = level
        self.best = 0
        try:
            self.best = max((r["score"] for r in self.history.read()
                             if r.get("difficulty", "normal") == level), default=0)
        except (OSError, ValueError):
            self.warning = "Не удалось прочитать историю"

    def reset(self):
        """Начать заезд на выбранном уровне."""
        super().reset()
        self.saved = False
        self.menu = False

    def escape(self):
        """Из заезда вернуться в меню, из меню выйти."""
        if self.menu:
            return True
        self.close()
        self.reset()
        self.menu = True
        return False

    def click(self, pos):
        """Обработать щелчок по кнопкам меню или возврата."""
        if not self.menu:
            if BACK.collidepoint(pos):
                self.escape()
            return
        for rect, level in zip(BUTTONS, LEVELS):
            if rect.collidepoint(pos):
                self.select(level)
        if START.collidepoint(pos):
            self.reset()
        if EXIT.collidepoint(pos):
            self.quit_requested = True

    def key(self, key):
        """Управлять меню стрелками и запускать выбранную гонку."""
        if self.menu:
            levels = list(LEVELS)
            index = levels.index(self.args.difficulty)
            if key in (pg.K_LEFT, pg.K_RIGHT):
                step = 1 if key == pg.K_RIGHT else -1
                self.select(levels[(index + step) % len(levels)])
            elif key in (pg.K_RETURN, pg.K_KP_ENTER):
                self.reset()
            return
        if key == pg.K_r:
            self.close()
        super().key(key)
    @property
    def score(self):
        """Начислить очко за метр и 50 за каждый обгон."""
        return int(self.distance / 10) + 50 * self.overtakes

    def close(self):
        """Записать начатый заезд не более одного раза."""
        if self.saved or self.menu or not self.distance:
            return
        try:
            self.history.append(dict(
                player=self.args.player, date=datetime.now().astimezone().isoformat(timespec="seconds"),
                difficulty=self.args.difficulty, score=self.score, overtakes=self.overtakes,
                lives=self.args.lives, crashes=self.args.lives - self.remaining,
                meters=int(self.distance / 10), finished=self.finished,
            ))
        except (OSError, ValueError) as error:
            self.warning = "Нет записи. Проверьте results/results.json"
            print(self.warning, error)
            return
        self.best = max(self.best, self.score)
        self.saved = True


    def update(self, dt, direction):
        """Остановить движение в меню и записать итог последней аварии."""
        if not self.menu and not self.finished:
            super().update(dt, direction)
            if self.finished:
                self.close()


    def overlay(self, screen):
        """Отобразить выбор сложности или показатели заезда."""
        def button(rect, text, active=False, size=18):
            pg.draw.rect(screen, ICE if active else "#263b57", rect, border_radius=12)
            label(screen, text, *rect.center, size, NIGHT if active else "#eefaff")

        if self.menu:
            pg.draw.rect(screen, NIGHT, (64, 77, 512, 437), border_radius=26)
            label(screen, "Б Е Ш Е Н Ы Е   Ш А Ш К И", 320, 133, 31, ICE)
            label(screen, f"{self.args.player[:14]}   •   Рекорд уровня  {self.best}", 320, 188)
            label(screen, "Сложность   ←   →", 320, 239, 18)
            for rect, level in zip(BUTTONS, LEVELS):
                button(rect, LEVELS[level], level == self.args.difficulty)
            button(START, "Начать заезд   /   Enter", True, 23)
            button(EXIT, "Выйти   /   Esc")
            label(screen, "Стрелки или A и D — руль     •     Пробел — пауза", 320, 486, 15)
        else:
            super().overlay(screen)
            button(BACK, "В меню   /   Esc", size=16)
            pg.draw.rect(screen, NIGHT, (0, 628, 640, 52))
            label(screen, f"Очки  {self.score}", 103, 653, 20, ICE)
            label(screen, LEVELS[self.args.difficulty], 320, 653)
            label(screen, f"Рекорд  {self.best}", 535, 653)
        if self.warning:
            label(screen, self.warning, 320, 535, 17, "#ffb56a")
