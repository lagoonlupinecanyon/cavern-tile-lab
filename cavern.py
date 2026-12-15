"""Generate and export seeded cave tilemaps."""

import random

WALL = "#"
FLOOR = "."


def _largest_floor(tiles):
    remaining = {
        (x, y)
        for y, row in enumerate(tiles)
        for x, tile in enumerate(row)
        if tile == FLOOR
    }
    largest = set()
    for y, row in enumerate(tiles):
        for x in range(len(row)):
            start = (x, y)
            if start not in remaining:
                continue
            remaining.remove(start)
            component = {start}
            stack = [start]
            while stack:
                cx, cy = stack.pop()
                for neighbor in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if neighbor in remaining:
                        remaining.remove(neighbor)
                        component.add(neighbor)
                        stack.append(neighbor)
            if len(component) > len(largest):
                largest = component
    return largest


def generate(width, height, seed, steps=4):
    """Return ASCII rows with a wall border and one walkable region."""
    if width < 3 or height < 3:
        raise ValueError("width and height must be at least 3")
    if steps < 0:
        raise ValueError("steps must be nonnegative")

    rng = random.Random(seed)
    tiles = [[WALL] * width for _ in range(height)]
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            tiles[y][x] = WALL if rng.random() < 0.42 else FLOOR

    for _ in range(steps):
        smoothed = [[WALL] * width for _ in range(height)]
        for y in range(1, height - 1):
            for x in range(1, width - 1):
                walls = sum(
                    tile == WALL
                    for row in tiles[y - 1:y + 2]
                    for tile in row[x - 1:x + 2]
                )
                smoothed[y][x] = WALL if walls >= 5 else FLOOR
        tiles = smoothed

    floor = _largest_floor(tiles)
    if not floor:
        floor.add((width // 2, height // 2))
    return [
        "".join(FLOOR if (x, y) in floor else WALL for x in range(width))
        for y in range(height)
    ]
