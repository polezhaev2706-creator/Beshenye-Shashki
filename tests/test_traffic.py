import unittest
import pygame as pg
from main import options
from game.traffic import Race, Rival


class TrafficTests(unittest.TestCase):
    def setUp(self):
        self.race = Race(options(["--lives", "1"]))
        self.race.gap = 400

    def test_open_lanes(self):
        for _ in range(50):
            self.race.cars.clear()
            self.race.spawn()
            lanes = [r.x for r in self.race.cars]
            self.assertIn(len(lanes), (1, 2))
            self.assertEqual(len(set(lanes)), len(lanes))

    def test_crash_and_restart(self):
        r = self.race
        r.cars.append(Rival(r.x, 550, "red"))
        r.update(.02, 0)
        self.assertTrue(r.finished)
        distance = r.distance
        r.update(.05, 0)
        self.assertEqual(r.distance, distance)
        r.key(pg.K_r)
        self.assertEqual(r.remaining, 1)
        self.assertFalse(r.finished)

    def test_pass_once(self):
        r = self.race
        r.cars.append(Rival(485, 640, "red"))
        for _ in range(10):
            r.update(.05, 0)
        self.assertEqual(r.overtakes, 1)
        self.assertFalse(r.cars)

    def test_speed_limit(self):
        self.race.speed = 520
        self.race.update(.05, 1)
        self.assertEqual(self.race.speed, 520)

    def test_hitbox(self):
        self.assertFalse(Rival(265, 560, "red").touches(307))
