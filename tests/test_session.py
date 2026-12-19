import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import pygame as pg
from main import options
from game.session import History, Session
from game.traffic import Rival


class SessionTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = History(Path(folder.name) / "scores.json")
        self.args = options(["--player", "Лёд", "--lives", "1"])
        self.game = Session(self.args, self.store)

    def test_idle(self):
        self.game.update(.05, 1)
        self.game.close()
        self.assertEqual(self.store.read(), [])

    def test_score_restart(self):
        g = self.game
        g.key(pg.K_RETURN)
        g.distance = 100
        g.overtakes = 2
        g.key(pg.K_r)
        self.assertEqual(g.score, 0)
        self.assertEqual(g.best, 110)
        self.assertEqual(self.store.read()[0]["player"], "Лёд")

    def test_final_crash_saved_once(self):
        g = self.game
        g.key(pg.K_RETURN)
        g.cars.append(Rival(g.x, 560, "red"))
        g.update(.05, 0)
        g.close()
        self.assertEqual(len(self.store.read()), 1)
        self.assertTrue(self.store.read()[0]["finished"])

    def test_corrupt_file(self):
        self.store.path.write_text("broken")
        with self.assertRaises(ValueError):
            self.store.append({"score": 3})
        self.assertEqual(self.store.path.read_text(), "broken")

    def test_best(self):
        for score in [70, 32]:
            self.store.append({"score": score})
        self.assertEqual(Session(self.args, self.store).best, 70)

    def test_change_difficulty(self):
        g = self.game
        g.key(pg.K_RIGHT)
        g.key(pg.K_RETURN)
        self.assertEqual(g.speed, 380)
        g.update(.05, 0)
        g.key(pg.K_p)
        self.assertFalse(g.escape())
        self.assertTrue(g.menu)
        self.assertEqual(self.store.read()[0]["difficulty"], "hard")
        g.click((120, 280))
        self.assertEqual(g.best, 0)
        g.click((310, 370))
        self.assertEqual(g.speed, 230)
        self.assertFalse(g.paused)
        g.click((300, 75))
        self.assertTrue(g.escape())

    def test_menu_after_crash(self):
        g = self.game
        g.key(pg.K_RETURN)
        g.cars.append(Rival(g.x, 560, "red"))
        g.update(.05, 0)
        g.escape()
        self.assertTrue(g.menu)
        self.assertEqual(len(self.store.read()), 1)
        g.click((320, 440))
        self.assertTrue(g.quit_requested)
