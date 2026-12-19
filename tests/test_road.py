import unittest
import pygame as pg
from main import options, build
from game.road import Road


class RoadTests(unittest.TestCase):
    def setUp(self):
        self.road = Road(options([]))

    def test_edges(self):
        self.road.update(2, -1)
        self.assertEqual(self.road.x, 125)
        self.road.update(2, 1)
        self.assertEqual(self.road.x, 515)

    def test_pause_reset(self):
        self.road.key(pg.K_SPACE)
        self.assertTrue(self.road.paused)
        self.road.key(pg.K_r)
        self.assertFalse(self.road.paused)

    def test_difficulty(self):
        road = Road(options(["--difficulty", "hard"]))
        road.update(.5, 0)
        self.assertEqual(road.distance, 190)

    def test_frame(self):
        pg.font.init()
        screen = pg.Surface((640, 680))
        build(options([])).draw(screen)
        self.assertNotEqual(screen.get_at((0, 0)), screen.get_at((240, 620)))

