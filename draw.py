"""Draw the four searches side by side as an animated GIF."""

from PIL import Image, ImageDraw, ImageFont

from maze import MUD, WALL

BACKGROUND = "#ffffff"
TEXT = "#1f2933"
COLOURS = {WALL: "#2f3b4a", MUD: "#c9a27a"}
FLOOR_COLOUR = "#eef1f4"
VISITED, VISITED_MUD = "#8ec5f0", "#6f9dc0"
PATH, START_COLOUR, GOAL_COLOUR = "#e4572e", "#2a9d5c", "#b5179e"
GAP, CAPTION = 16, 26


def _panel(image, left, top, maze, name, result, shown, size, font):
    pen = ImageDraw.Draw(image)

    def fill(cell, colour):
        x, y = left + cell[0] * size, top + CAPTION + cell[1] * size
        pen.rectangle((x, y, x + size - 1, y + size - 1), fill=colour)

    for y in range(maze.height):
        for x in range(maze.width):
            fill((x, y), COLOURS.get(maze.at((x, y)), FLOOR_COLOUR))
    for cell in result.visited[:shown]:
        fill(cell, VISITED_MUD if maze.at(cell) == MUD else VISITED)

    caption = f"{name}: {min(shown, len(result.visited))} visited"
    if shown >= len(result.visited):
        caption += f", {result.steps} steps, cost {result.cost}" if result.path else ", no path"
        middle = [(left + x * size + size // 2, top + CAPTION + y * size + size // 2) for x, y in result.path]
        if len(middle) > 1:
            pen.line(middle, fill=PATH, width=max(size // 3, 2), joint="curve")
    fill(maze.start, START_COLOUR)
    fill(maze.goal, GOAL_COLOUR)
    pen.text((left, top + 2), caption, fill=TEXT, font=font)


def frame(maze, results, shown, size=12):
    """One picture: the four searches after `shown` visited cells each."""
    font = ImageFont.load_default(15)
    panel_width, panel_height = maze.width * size, maze.height * size + CAPTION
    image = Image.new("RGB", (2 * panel_width + 3 * GAP, 2 * panel_height + 3 * GAP), BACKGROUND)
    for i, (name, result) in enumerate(results.items()):
        left = GAP + (i % 2) * (panel_width + GAP)
        top = GAP + (i // 2) * (panel_height + GAP)
        _panel(image, left, top, maze, name, result, shown, size, font)
    return image


def save_gif(maze, results, filename, size=12, frames=70):
    """All searches visit cells at the same speed, so the shortest search stops first."""
    longest = max(len(result.visited) for result in results.values())
    per_frame = max(longest // frames, 1)
    pictures = [frame(maze, results, shown, size) for shown in range(0, longest + per_frame, per_frame)]
    times = [80] * (len(pictures) - 1) + [4000]
    # One shared set of colours keeps the file small and stops flicker
    palette = pictures[-1].quantize(64)
    pictures = [picture.quantize(palette=palette, dither=Image.Dither.NONE) for picture in pictures]
    pictures[0].save(filename, save_all=True, append_images=pictures[1:], duration=times, loop=0)
