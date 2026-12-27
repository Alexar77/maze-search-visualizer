"""The maze: a grid of walls, floor and mud, loaded from text or made at random."""

import random

WALL, FLOOR, MUD, START, GOAL = "#", " ", "~", "S", "G"
STEP_COST = {FLOOR: 1, START: 1, GOAL: 1, MUD: 5}


class Maze:
    def __init__(self, text):
        self.rows = text.strip("\n").split("\n")
        self.height = len(self.rows)
        self.width = len(self.rows[0])
        if any(len(row) != self.width for row in self.rows):
            raise ValueError("Every line of the maze must have the same length")
        unknown = set("".join(self.rows)) - {WALL, *STEP_COST}
        if unknown:
            raise ValueError(f"Unknown characters in the maze: {sorted(unknown)}")
        self.start = self._find(START)
        self.goal = self._find(GOAL)

    def _find(self, mark):
        cells = [(x, y) for y in range(self.height) for x in range(self.width) if self.rows[y][x] == mark]
        if len(cells) != 1:
            raise ValueError(f"The maze needs exactly one '{mark}', found {len(cells)}")
        return cells[0]

    def at(self, cell):
        x, y = cell
        return self.rows[y][x]

    def neighbours(self, cell):
        """The open cells next to this one: up, right, down, left."""
        x, y = cell
        for nx, ny in ((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)):
            if 0 <= nx < self.width and 0 <= ny < self.height and self.at((nx, ny)) != WALL:
                yield nx, ny

    def cost(self, cell):
        """What it costs to step onto this cell."""
        return STEP_COST[self.at(cell)]

    def __str__(self):
        return "\n".join(self.rows)


def random_maze(width=31, height=21, seed=None, openings=0.12, mud=0.2):
    """Dig a maze, open some extra walls so there are several routes, and add mud.

    The same seed always gives the same maze.
    """
    if width < 5 or height < 5:
        raise ValueError("The maze must be at least 5 by 5")
    width, height = width | 1, height | 1  # odd sizes, so there is a wall around every corridor
    rng = random.Random(seed)
    grid = [[WALL] * width for _ in range(height)]

    # Walk at random, two cells at a time, and step back at every dead end
    grid[1][1] = FLOOR
    trail = [(1, 1)]
    while trail:
        x, y = trail[-1]
        closed = [
            (dx, dy)
            for dx, dy in ((0, -2), (2, 0), (0, 2), (-2, 0))
            if 0 < x + dx < width and 0 < y + dy < height and grid[y + dy][x + dx] == WALL
        ]
        if not closed:
            trail.pop()
            continue
        dx, dy = rng.choice(closed)
        grid[y + dy // 2][x + dx // 2] = FLOOR
        grid[y + dy][x + dx] = FLOOR
        trail.append((x + dx, y + dy))

    for y in range(1, height - 1):
        for x in range(1, width - 1):
            between_two_cells = (x + y) % 2 == 1
            if grid[y][x] == WALL and between_two_cells and rng.random() < openings:
                grid[y][x] = FLOOR
            if grid[y][x] == FLOOR and rng.random() < mud:
                grid[y][x] = MUD

    grid[1][1] = START
    grid[height - 2][width - 2] = GOAL
    return Maze("\n".join("".join(row) for row in grid))
