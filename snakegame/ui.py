import curses

from . import autopilot
from .game import DOWN, LEFT, RIGHT, UP, Game
from .levels import HEIGHT, LEVELS, SPEEDS, WIDTH
from .scores import Scores

KEYS = {
    curses.KEY_UP: UP,
    curses.KEY_DOWN: DOWN,
    curses.KEY_LEFT: LEFT,
    curses.KEY_RIGHT: RIGHT,
    ord("w"): UP,
    ord("s"): DOWN,
    ord("a"): LEFT,
    ord("d"): RIGHT,
}
ENTER = (10, 13, curses.KEY_ENTER)
GREEN, RED, YELLOW, BLUE = 1, 2, 3, 4


def lower(key):
    return ord(chr(key).lower()) if 0 <= key < 256 else key


class App:
    def __init__(self, screen):
        self.screen = screen
        self.scores = Scores()
        self.level = 0
        self.speed = 1
        self.auto = False
        screen.keypad(True)
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        if curses.has_colors():
            curses.start_color()
            curses.use_default_colors()
            for i, color in enumerate(
                (curses.COLOR_GREEN, curses.COLOR_RED, curses.COLOR_YELLOW, curses.COLOR_BLUE), start=1
            ):
                curses.init_pair(i, color, -1)

    def color(self, pair):
        return curses.color_pair(pair) if curses.has_colors() else 0

    def put(self, y, x, text, style=0):
        # small terminals throw at edges
        try:
            self.screen.addstr(y, x, text, style)
        except curses.error:
            pass

    def center(self, y, text, style=0):
        self.put(y, max(0, (WIDTH + 2 - len(text)) // 2), text, style)

    def fits(self):
        rows, cols = self.screen.getmaxyx()
        return rows >= HEIGHT + 4 and cols >= WIDTH + 2

    def menu(self):
        self.screen.timeout(-1)
        row = 0
        while True:
            self.screen.erase()
            level, speed = LEVELS[self.level], SPEEDS[self.speed]
            options = [f"level  < {level.name} >", f"speed  < {speed.name} >", f"autopilot  < {'on' if self.auto else 'off'} >"]
            self.center(1, "snake", curses.A_BOLD | self.color(GREEN))
            for i, text in enumerate(options):
                self.center(4 + i, text, curses.A_REVERSE if i == row else 0)
            self.center(9, f"best on {level.name}")
            rows = self.scores.top(level.name)
            for i, entry in enumerate(rows):
                self.center(10 + i, f"{entry['score']:>4}  {entry['speed']:<6}  {entry['day']}")
            if not rows:
                self.center(10, "no scores yet")
            self.center(17, "arrows to change, enter to play, q to quit")
            if not self.fits():
                self.center(18, "make the terminal a bit bigger", self.color(RED))
            self.screen.refresh()

            key = lower(self.screen.getch())
            if key == ord("q"):
                return False
            if key in ENTER and self.fits():
                return True
            move = KEYS.get(key)
            if move in (UP, DOWN):
                row = (row + move[0]) % 3
            elif move:
                if row == 0:
                    self.level = (self.level + move[1]) % len(LEVELS)
                elif row == 1:
                    self.speed = (self.speed + move[1]) % len(SPEEDS)
                else:
                    self.auto = not self.auto

    def draw(self, game, note=None):
        self.screen.erase()
        edge = "." if game.level.wrap else "#"
        style = self.color(BLUE)
        for y in (0, game.height + 1):
            self.put(y, 0, edge * (game.width + 2), style)
        for y in range(1, game.height + 1):
            self.put(y, 0, edge, style)
            self.put(y, game.width + 1, edge, style)
        for y, x in game.level.walls:
            self.put(y + 1, x + 1, "#", style)

        if game.food:
            self.put(game.food[0] + 1, game.food[1] + 1, "*", self.color(RED))
        if game.bonus:
            self.put(game.bonus[0] + 1, game.bonus[1] + 1, "$", self.color(YELLOW) | curses.A_BOLD)
        for y, x in game.snake:
            self.put(y + 1, x + 1, "o", self.color(GREEN))
        self.put(game.head[0] + 1, game.head[1] + 1, "@", self.color(GREEN) | curses.A_BOLD)

        best = max(self.scores.best(game.level.name), 0 if self.auto else game.score)
        status = f"score {game.score}  best {best}  length {len(game.snake)}"
        if game.bonus:
            status += f"  bonus {game.bonus_left}"
        self.put(game.height + 2, 0, status)
        self.put(game.height + 3, 0, "p pause  m menu  q quit")
        if note:
            for i, line in enumerate(note):
                self.center(game.height // 2 - 1 + i, f" {line} ", curses.A_REVERSE)
        self.screen.refresh()

    def play(self):
        game = Game(LEVELS[self.level], SPEEDS[self.speed])
        paused = False
        while not game.over:
            self.draw(game, ["paused"] if paused else None)
            self.screen.timeout(-1 if paused else game.delay())
            key = lower(self.screen.getch())
            if key == ord("q"):
                return "quit"
            if key == ord("m"):
                return "menu"
            if key == ord("p"):
                paused = not paused
                continue
            if paused:
                continue
            if self.auto:
                game.turns.clear()
                game.turn(autopilot.choose(game))
            elif key in KEYS:
                game.turn(KEYS[key])
            game.tick()

        note = [game.over, f"score {game.score}"]
        if self.auto:
            note.append("autopilot, not saved")
        elif self.scores.add(game.level.name, game.score, game.speed.name):
            note.append("new best")
        self.draw(game, note + ["r again, m menu, q quit"])
        self.screen.timeout(-1)
        while True:
            key = lower(self.screen.getch())
            if key == ord("q"):
                return "quit"
            if key == ord("m"):
                return "menu"
            if key == ord("r"):
                return "again"

    def run(self):
        while self.menu():
            result = "again"
            while result == "again":
                result = self.play()
            if result == "quit":
                return


def start():
    curses.wrapper(lambda screen: App(screen).run())
