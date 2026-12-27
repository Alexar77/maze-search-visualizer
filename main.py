"""Search a maze in four ways, compare the results, and show how each one searched."""

import argparse
import statistics
import time

from maze import Maze, random_maze
from search import ALGORITHMS

DEFAULT_MAZE = "mazes/muddy.txt"


def compare(maze, runs=50):
    """Run every algorithm. The time is the middle value of many runs, in milliseconds."""
    results, times = {}, {}
    for name, search in ALGORITHMS.items():
        measured = []
        for _ in range(runs):
            began = time.perf_counter()
            results[name] = search(maze)
            measured.append((time.perf_counter() - began) * 1000)
        times[name] = statistics.median(measured)
    return results, times


def print_table(results, times):
    print(f"{'Algorithm':<14}{'Steps':>7}{'Cost':>7}{'Visited':>9}{'Time (ms)':>11}")
    for name, result in results.items():
        steps, cost = (result.steps, result.cost) if result.path else ("-", "-")
        print(f"{name:<14}{steps:>7}{cost:>7}{len(result.visited):>9}{times[name]:>11.3f}")


def watch(maze, name, result, delay):
    """Play one search in the terminal: '.' is a visited cell, '*' is the path."""
    picture = [list(row) for row in maze.rows]

    def show(cells, mark):
        for x, y in cells:
            if (x, y) not in (maze.start, maze.goal):
                picture[y][x] = mark
        print("\033[H" + "\n".join("".join(row) for row in picture))

    print("\033[2J", end="")
    for cell in result.visited:
        show([cell], ".")
        time.sleep(delay)
    show(result.path, "*")
    print(f"{name}: {len(result.visited)} visited, {result.steps} steps, cost {result.cost}")


def size(text):
    width, height = text.lower().split("x")
    return int(width), int(height)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--maze", default=DEFAULT_MAZE, help="text file with a maze")
    source.add_argument("--random", type=size, metavar="WxH", help="make a random maze, for example 31x21")
    parser.add_argument("--seed", type=int, help="number that makes the random maze repeatable")
    parser.add_argument("--gif", metavar="FILE", help="save the four searches as an animated GIF")
    parser.add_argument("--watch", choices=ALGORITHMS, help="play one search in the terminal")
    parser.add_argument("--delay", type=float, default=0.03, help="seconds between two cells with --watch")
    args = parser.parse_args()

    try:
        if args.random:
            maze = random_maze(*args.random, seed=args.seed)
        else:
            with open(args.maze, encoding="utf-8") as file:
                maze = Maze(file.read())
    except (OSError, ValueError) as error:
        parser.error(str(error))

    results, times = compare(maze)
    if args.watch:
        watch(maze, args.watch, results[args.watch], args.delay)
    else:
        print(maze, end="\n\n")
        print_table(results, times)
    if args.gif:
        from draw import save_gif  # only this part needs Pillow

        save_gif(maze, results, args.gif)
        print(f"\nSaved {args.gif}")


if __name__ == "__main__":
    main()
