from dataclasses import dataclass

WIDTH = 40
HEIGHT = 20


@dataclass(frozen=True)
class Level:
    name: str
    walls: frozenset
    wrap: bool = False


@dataclass(frozen=True)
class Speed:
    name: str
    start_ms: int
    floor_ms: int
    points: int


def _line(y, x1, x2):
    return {(y, x) for x in range(x1, x2)}


def _column(x, y1, y2):
    return {(y, x) for y in range(y1, y2)}


def _rooms():
    walls = _line(HEIGHT // 2 - 4, 0, WIDTH) | _column(WIDTH // 2, 0, HEIGHT)
    # leave doors to get through
    for x in (8, 9, 10, 29, 30, 31):
        walls.discard((HEIGHT // 2 - 4, x))
    for y in (2, 3, 9, 10, 11):
        walls.discard((y, WIDTH // 2))
    return walls


LEVELS = [
    Level("classic", frozenset()),
    Level("endless", frozenset(), wrap=True),
    Level("bars", frozenset(_line(5, 8, 32) | _line(14, 8, 32))),
    Level("pillars", frozenset((y, x) for y in (4, 5, 14, 15) for x in (8, 9, 19, 20, 30, 31))),
    Level("rooms", frozenset(_rooms())),
]

SPEEDS = [
    Speed("slow", 160, 100, 1),
    Speed("normal", 120, 65, 2),
    Speed("fast", 80, 45, 3),
]
