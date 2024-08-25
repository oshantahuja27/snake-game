import random
from collections import deque

from .levels import HEIGHT, WIDTH

UP, DOWN, LEFT, RIGHT = (-1, 0), (1, 0), (0, -1), (0, 1)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)
BONUS_EVERY = 5
BONUS_TICKS = 45
BONUS_WORTH = 5


class Game:
    def __init__(self, level, speed, rng=None, width=WIDTH, height=HEIGHT):
        self.level = level
        self.speed = speed
        self.rng = rng or random.Random()
        self.width = width
        self.height = height

        y, x = height // 2, width // 2 + 2
        self.snake = deque((y, x + i) for i in range(3))
        self.body = set(self.snake)
        self.direction = LEFT
        self.turns = deque(maxlen=2)
        self.score = 0
        self.eaten = 0
        self.ticks = 0
        self.bonus = None
        self.bonus_left = 0
        self.over = None
        self.food = self._free_spot()

    @property
    def head(self):
        return self.snake[0]

    def _free_spot(self):
        spots = [
            (y, x)
            for y in range(self.height)
            for x in range(self.width)
            if (y, x) not in self.body and (y, x) not in self.level.walls and (y, x) != self.bonus
        ]
        return self.rng.choice(spots) if spots else None

    def turn(self, direction):
        # queue turns so quick taps count
        last = self.turns[-1] if self.turns else self.direction
        if direction == last or direction == (-last[0], -last[1]):
            return
        if len(self.turns) < 2:
            self.turns.append(direction)

    def ahead(self, spot, direction):
        y, x = spot[0] + direction[0], spot[1] + direction[1]
        if self.level.wrap:
            return y % self.height, x % self.width
        if 0 <= y < self.height and 0 <= x < self.width:
            return y, x
        return None

    def blocked(self, spot):
        if spot is None or spot in self.level.walls:
            return True
        # tail moves away unless eating
        if spot == self.snake[-1] and spot != self.food:
            return False
        return spot in self.body

    def tick(self):
        if self.over:
            return
        self.ticks += 1
        if self.turns:
            self.direction = self.turns.popleft()
        spot = self.ahead(self.head, self.direction)
        if self.blocked(spot):
            self.over = "hit yourself" if spot in self.body else "hit a wall"
            return

        ate = spot == self.food
        if not ate:
            self.body.discard(self.snake.pop())
        self.snake.appendleft(spot)
        self.body.add(spot)

        if spot == self.bonus:
            self.score += BONUS_WORTH * self.speed.points
            self.bonus = None
        elif self.bonus:
            self.bonus_left -= 1
            if self.bonus_left <= 0:
                self.bonus = None

        if ate:
            self.eaten += 1
            self.score += self.speed.points
            self.food = self._free_spot()
            if self.food is None:
                self.over = "board cleared"
                return
            if self.eaten % BONUS_EVERY == 0 and not self.bonus:
                spot = self._free_spot()
                if spot != self.food:
                    self.bonus = spot
                    self.bonus_left = BONUS_TICKS

    def delay(self):
        return max(self.speed.floor_ms, self.speed.start_ms - self.eaten * 2)
