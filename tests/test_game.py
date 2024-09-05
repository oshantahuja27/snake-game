import random
import tempfile
import unittest
from collections import deque
from pathlib import Path

from snakegame import autopilot
from snakegame.game import BONUS_WORTH, DOWN, LEFT, RIGHT, UP, Game
from snakegame.levels import LEVELS, SPEEDS
from snakegame.scores import KEEP, Scores

CLASSIC, ENDLESS = LEVELS[0], LEVELS[1]


def make(level=CLASSIC, seed=1, **size):
    return Game(level, SPEEDS[0], random.Random(seed), **size)


def put_snake(game, spots, direction):
    game.snake = deque(spots)
    game.body = set(spots)
    game.direction = direction


class GameTest(unittest.TestCase):
    def test_eating_grows(self):
        game = make()
        game.food = game.ahead(game.head, LEFT)
        game.tick()
        self.assertEqual((len(game.snake), game.score), (4, 1))
        self.assertNotIn(game.food, game.body)

    def test_cant_reverse(self):
        game = make()
        game.turn(RIGHT)
        self.assertFalse(game.turns)

    def test_quick_turns_both_count(self):
        game = make()
        game.food = (0, 0)
        y, x = game.head
        game.turn(UP)
        game.turn(RIGHT)
        game.tick()
        game.tick()
        self.assertEqual(game.head, (y - 1, x + 1))

    def test_wall_ends_game(self):
        game = make()
        game.food = (0, 0)
        while not game.over:
            game.tick()
        self.assertEqual(game.over, "hit a wall")

    def test_wrap_comes_back(self):
        game = make(ENDLESS)
        game.food = (0, 0)
        put_snake(game, [(5, 0), (5, 1), (5, 2)], LEFT)
        game.tick()
        self.assertEqual(game.head, (5, game.width - 1))

    def test_can_follow_tail(self):
        game = make()
        game.food = (0, 0)
        put_snake(game, [(5, 5), (5, 6), (6, 6), (6, 5)], LEFT)
        game.turn(DOWN)
        game.tick()
        self.assertIsNone(game.over)

    def test_bites_itself(self):
        game = make()
        game.food = (0, 0)
        put_snake(game, [(5, 5), (5, 6), (6, 6), (6, 5), (6, 4)], LEFT)
        game.turn(DOWN)
        game.tick()
        self.assertEqual(game.over, "hit yourself")

    def test_bonus(self):
        game = make()
        game.food = (0, 0)
        game.bonus, game.bonus_left = game.ahead(game.head, LEFT), 5
        game.tick()
        self.assertEqual((game.score, game.bonus), (BONUS_WORTH, None))

    def test_levels_start_clear(self):
        for level in LEVELS:
            game = make(level)
            self.assertFalse(game.body & level.walls, level.name)
            for _ in range(3):
                self.assertFalse(game.blocked(game.ahead(game.head, LEFT)), level.name)
                game.tick()


class AutopilotTest(unittest.TestCase):
    def test_does_well_everywhere(self):
        for level in LEVELS:
            game = make(level, seed=4)
            for _ in range(700):
                game.turns.clear()
                game.turn(autopilot.choose(game))
                game.tick()
                if game.over:
                    break
            with self.subTest(level=level.name):
                self.assertGreater(game.eaten, 15)


class ScoresTest(unittest.TestCase):
    def test_keeps_best(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "scores.json"
            scores = Scores(path)
            for n in (3, 9, 0, 5, 1, 2, 7):
                scores.add("classic", n, "slow")
            rows = Scores(path).top("classic")
            self.assertEqual([row["score"] for row in rows], [9, 7, 5, 3, 2])
            self.assertEqual(len(rows), KEEP)

    def test_broken_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "scores.json"
            path.write_text("oops")
            self.assertEqual(Scores(path).best("classic"), 0)


if __name__ == "__main__":
    unittest.main()
