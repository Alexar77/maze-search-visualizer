"""Four ways to search a maze. They differ only in which waiting cell they visit next."""

import heapq
from collections import deque
from dataclasses import dataclass


@dataclass
class Result:
    visited: list  # every visited cell, in order
    path: list     # cells from start to goal, empty when there is no way
    cost: int      # total cost of the path

    @property
    def steps(self):
        return max(len(self.path) - 1, 0)


def bfs(maze):
    """Breadth-first: the cell that has waited longest goes first (a queue)."""
    came_from = {maze.start: None}
    waiting = deque([maze.start])
    visited = []
    while waiting:
        cell = waiting.popleft()
        visited.append(cell)
        if cell == maze.goal:
            break
        for nearby in maze.neighbours(cell):
            if nearby not in came_from:
                came_from[nearby] = cell
                waiting.append(nearby)
    return _result(maze, visited, came_from)


def dfs(maze):
    """Depth-first: the newest cell goes first (a stack)."""
    came_from = {}
    waiting = [(maze.start, None)]
    visited = []
    while waiting:
        cell, previous = waiting.pop()
        if cell in came_from:
            continue
        came_from[cell] = previous
        visited.append(cell)
        if cell == maze.goal:
            break
        for nearby in maze.neighbours(cell):
            if nearby not in came_from:
                waiting.append((nearby, cell))
    return _result(maze, visited, came_from)


def uniform_cost(maze):
    """Uniform-cost: the cell that is cheapest to reach from the start goes first."""
    return _cheapest_first(maze, lambda cell: 0)


def a_star(maze):
    """A*: like uniform-cost, but adds a guess of the cost that is left to the goal."""
    goal_x, goal_y = maze.goal

    def distance_left(cell):
        # Without walls or mud, this is the exact cost. So the guess is never too high.
        return abs(cell[0] - goal_x) + abs(cell[1] - goal_y)

    return _cheapest_first(maze, distance_left)


def _cheapest_first(maze, guess):
    came_from = {maze.start: None}
    cost_to = {maze.start: 0}
    waiting = [(guess(maze.start), 0, maze.start)]
    done = set()
    visited = []
    added = 0  # when two cells are equally good, the newest goes first
    while waiting:
        _, _, cell = heapq.heappop(waiting)
        if cell in done:
            continue  # we already came here by a cheaper way
        done.add(cell)
        visited.append(cell)
        if cell == maze.goal:
            break
        for nearby in maze.neighbours(cell):
            cost = cost_to[cell] + maze.cost(nearby)
            if nearby not in cost_to or cost < cost_to[nearby]:
                cost_to[nearby] = cost
                came_from[nearby] = cell
                added += 1
                heapq.heappush(waiting, (cost + guess(nearby), -added, nearby))
    return _result(maze, visited, came_from)


def _result(maze, visited, came_from):
    """Walk back from the goal to the start to get the path."""
    path = []
    if maze.goal in came_from:
        cell = maze.goal
        while cell is not None:
            path.append(cell)
            cell = came_from[cell]
        path.reverse()
    return Result(visited, path, sum(maze.cost(cell) for cell in path[1:]))


ALGORITHMS = {"BFS": bfs, "DFS": dfs, "Uniform-cost": uniform_cost, "A*": a_star}
