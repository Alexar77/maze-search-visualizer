import pytest

from maze import MUD, WALL, Maze, random_maze
from search import ALGORITHMS, a_star, bfs, dfs, uniform_cost

RANDOM_MAZES = [random_maze(21, 15, seed=seed) for seed in range(60)]
# More open mazes with more mud, so there are many routes to compare
RANDOM_MAZES += [random_maze(21, 15, seed=seed, openings=0.6, mud=0.4) for seed in range(60)]

# The straight way is short but muddy, the way around is long but dry
SHORTCUT = Maze("""
#######
#S~~~G#
# ### #
#     #
#######
""")

# Here A* first reaches one cell by a way that is too expensive, and must correct it.
# This is rare: the random mazes do not show it.
CORRECTION = Maze("""
#######
#  ~ ##
#S# #G#
# ~  ~#
#~  ~##
#######
""")

NO_WAY = Maze("""
#####
#S#G#
#####
""")


def cheapest_cost(maze):
    """Slow but simple check: improve all costs again and again until nothing changes."""
    cost = {maze.start: 0}
    changed = True
    while changed:
        changed = False
        for cell in list(cost):
            for nearby in maze.neighbours(cell):
                new = cost[cell] + maze.cost(nearby)
                if new < cost.get(nearby, float("inf")):
                    cost[nearby] = new
                    changed = True
    return cost[maze.goal]


@pytest.mark.parametrize("search", ALGORITHMS.values(), ids=ALGORITHMS)
def test_path_is_a_real_walk_from_start_to_goal(search):
    for maze in RANDOM_MAZES:
        path = search(maze).path
        assert path[0] == maze.start and path[-1] == maze.goal
        for cell, following in zip(path, path[1:]):
            assert following in maze.neighbours(cell)


@pytest.mark.parametrize("search", ALGORITHMS.values(), ids=ALGORITHMS)
def test_no_cell_is_visited_twice(search):
    for maze in RANDOM_MAZES:
        visited = search(maze).visited
        assert len(visited) == len(set(visited))


@pytest.mark.parametrize("search", ALGORITHMS.values(), ids=ALGORITHMS)
def test_maze_without_a_way(search):
    result = search(NO_WAY)
    assert result.path == [] and result.steps == 0 and result.cost == 0


def test_uniform_cost_and_a_star_find_the_lowest_cost():
    for maze in RANDOM_MAZES:
        assert uniform_cost(maze).cost == a_star(maze).cost == cheapest_cost(maze)


def test_a_star_corrects_a_way_that_was_too_expensive():
    assert a_star(CORRECTION).cost == cheapest_cost(CORRECTION) == 14


def test_bfs_finds_the_fewest_steps():
    for maze in RANDOM_MAZES:
        without_mud = Maze(str(maze).replace(MUD, " "))
        assert bfs(maze).steps == cheapest_cost(without_mud)


def test_a_star_never_visits_more_cells_than_uniform_cost():
    for maze in RANDOM_MAZES:
        assert len(a_star(maze).visited) <= len(uniform_cost(maze).visited)


def test_mud_makes_the_short_way_expensive():
    assert (bfs(SHORTCUT).steps, bfs(SHORTCUT).cost) == (4, 16)
    assert (uniform_cost(SHORTCUT).steps, uniform_cost(SHORTCUT).cost) == (8, 8)


def test_dfs_can_take_a_long_way():
    open_room = Maze("#####\n#S  #\n#   #\n#G  #\n#####")
    assert dfs(open_room).steps >= bfs(open_room).steps == 2


def test_random_maze_is_repeatable_and_closed():
    maze = random_maze(20, 14, seed=5)
    assert (maze.width, maze.height) == (21, 15)
    assert str(maze) == str(random_maze(20, 14, seed=5)) != str(random_maze(20, 14, seed=6))
    border = maze.rows[0] + maze.rows[-1] + "".join(row[0] + row[-1] for row in maze.rows)
    assert set(border) == {WALL}


@pytest.mark.parametrize("text", ["#S G#\n###", "# G #", "#SSG#", "#S?G#"])
def test_bad_mazes_are_refused(text):
    with pytest.raises(ValueError):
        Maze(text)
