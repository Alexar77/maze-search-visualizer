# Maze search visualizer

Four classic search algorithms look for the way through the same maze, side by side: breadth-first search, depth-first search, uniform-cost search and A*. The program draws which cells each one visits and compares the results.

![The four searches running at the same speed](docs/searches.gif)

Green is the start and purple is the goal. Brown is mud: one step on it costs 5, and a step on normal floor costs 1. Blue cells were visited, and the red line is the path.

## Results

A real run on the maze above (`python main.py`):

| Algorithm | Steps | Cost | Cells visited | Time (ms) |
|---|---:|---:|---:|---:|
| BFS | **46** | 98 | 298 | 0.132 |
| DFS | 98 | 166 | 162 | 0.080 |
| Uniform-cost | 50 | **74** | 252 | 0.188 |
| A* | 50 | **74** | **121** | 0.094 |

BFS finds the way with the fewest steps, but walks through mud. Uniform-cost and A* take 4 more steps and pay less. A* gets there with about half of the visits.

I chose this maze because it shows the differences well. In other mazes they can be smaller: with `--random 41x31 --seed 7`, A* visits 536 cells and uniform-cost 615.

## How the algorithms work

All four keep a list of cells that wait to be visited. The only difference is which one goes next:

| Algorithm | Visits next | What it promises |
|---|---|---|
| BFS | The cell that has waited longest | The fewest steps. It ignores the cost. |
| DFS | The newest cell | Only that it finds a way, if there is one. It is often long. |
| Uniform-cost | The cell that is cheapest to reach from the start | The lowest cost |
| A* | The cell with the lowest cost so far **plus a guess of the cost that is left** | The lowest cost, usually with fewer visits |

The guess of A* is the distance to the goal without walls or mud. It is never higher than the real cost, and that is why A* still finds the cheapest way.

## How to run

You need Python 3.10 or newer. Pillow is used only for the GIF.

```bash
pip install -r requirements.txt
python main.py                                  # compare on the example maze
python main.py --random 41x31 --seed 7          # a random maze; the same seed gives the same maze
python main.py --watch "A*"                     # play one search in the terminal
python main.py --random 31x21 --gif maze.gif    # save the four searches as a GIF
```

You can also draw your own maze in a text file and use `--maze my_maze.txt`: `#` is a wall, a space is floor, `~` is mud, `S` is the start and `G` is the goal.

## The code

| File | What it does |
|---|---|
| `maze.py` | Loads a maze or makes a random one, and knows the neighbours and costs |
| `search.py` | The four algorithms |
| `draw.py` | The animated GIF |
| `main.py` | The commands and the comparison |

## Tests

```bash
pip install pytest
python -m pytest
```

23 tests run the searches on 120 random mazes and a few special ones. They check that every path is a real walk, that BFS finds the fewest steps, and that uniform-cost and A* find the lowest cost. The correct answers come from a separate, slower calculation.
