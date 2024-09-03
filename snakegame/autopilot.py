from collections import deque

from .game import DIRECTIONS


def _open_spots(game, spot, walls):
    for direction in DIRECTIONS:
        near = game.ahead(spot, direction)
        if near is not None and near not in walls:
            yield direction, near


def path_to(game, start, goal, walls):
    came = {start: None}
    queue = deque([start])
    while queue:
        spot = queue.popleft()
        if spot == goal:
            path = []
            while came[spot]:
                spot, direction = came[spot]
                path.append(direction)
            return path[::-1]
        for direction, near in _open_spots(game, spot, walls):
            if near not in came:
                came[near] = (spot, direction)
                queue.append(near)
    return None


def _room(game, start, walls):
    seen, queue = {start}, deque([start])
    while queue:
        for _, near in _open_spots(game, queue.popleft(), walls):
            if near not in seen:
                seen.add(near)
                queue.append(near)
    return len(seen)


def _safe(game, path):
    # can it still reach its tail
    snake = list(game.snake)
    for direction in path:
        snake.insert(0, game.ahead(snake[0], direction))
    snake = snake[: len(game.snake) + 1]
    walls = game.level.walls | set(snake[:-1])
    return path_to(game, snake[0], snake[-1], walls) is not None


def choose(game):
    walls = game.level.walls | set(list(game.snake)[:-1])
    path = path_to(game, game.head, game.food, walls)
    if path and _safe(game, path):
        return path[0]

    # otherwise stall where theres space
    best, best_rank = None, None
    tail = game.snake[-1]
    for direction, spot in _open_spots(game, game.head, walls):
        if game.blocked(spot):
            continue
        way = path_to(game, spot, tail, walls)
        rank = (way is not None, len(way) if way else 0, _room(game, spot, walls))
        if best_rank is None or rank > best_rank:
            best, best_rank = direction, rank
    return best or game.direction
