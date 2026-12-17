"""Generate and export seeded cave tilemaps."""

import argparse
import csv
import random
import sys
from collections import deque
from pathlib import Path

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


def generate(width, height, seed, steps=4, *, wall_chance=0.42):
    """Return ASCII rows with a wall border and one walkable region."""
    if width < 3 or height < 3:
        raise ValueError("width and height must be at least 3")
    if steps < 0:
        raise ValueError("steps must be nonnegative")
    if not 0 <= wall_chance <= 1:
        raise ValueError("wall chance must be between 0 and 1")

    rng = random.Random(seed)
    tiles = [[WALL] * width for _ in range(height)]
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            tiles[y][x] = WALL if rng.random() < wall_chance else FLOOR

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



def _farthest_floor(tiles, start):
    queue = deque([(start, 0)])
    seen = {start}
    farthest = start
    longest = 0
    while queue:
        (x, y), distance = queue.popleft()
        if distance > longest:
            farthest = (x, y)
            longest = distance
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) in seen or tiles[ny][nx] != FLOOR:
                continue
            seen.add((nx, ny))
            queue.append(((nx, ny), distance + 1))
    return farthest, longest


def suggest_route(tiles):
    """Return two floor coordinates and their walking distance."""
    first = next((x, y) for y, row in enumerate(tiles) for x, tile in enumerate(row) if tile == FLOOR)
    start, _ = _farthest_floor(tiles, first)
    end, steps = _farthest_floor(tiles, start)
    return start, end, steps


def _write_pgm(path, tiles):
    with path.open("w", encoding="ascii", newline="\n") as output:
        output.write(f"P2\n{len(tiles[0])} {len(tiles)}\n255\n")
        for row in tiles:
            output.write(" ".join("255" if tile == FLOOR else "0" for tile in row))
            output.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", type=int, default=48)
    parser.add_argument("--height", type=int, default=24)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--steps", type=int, default=4)
    parser.add_argument("--wall-chance", type=float, default=0.42,
                        help="initial probability of a wall, from 0 to 1")
    output_format = parser.add_mutually_exclusive_group()
    output_format.add_argument("--csv", type=Path, help="write floor (0) and wall (1) tile IDs")
    output_format.add_argument("--pgm", type=Path, help="write a grayscale map preview")
    parser.add_argument("--stats", action="store_true", help="report the walkable tile ratio")
    parser.add_argument("--route", action="store_true",
                        help="report suggested spawn and exit coordinates")
    args = parser.parse_args()
    try:
        tiles = generate(args.width, args.height, args.seed, args.steps,
                         wall_chance=args.wall_chance)
        if args.pgm is not None:
            _write_pgm(args.pgm, tiles)
        elif args.csv is not None:
            with args.csv.open("w", newline="", encoding="utf-8") as output:
                csv.writer(output).writerows(
                    [int(tile == WALL) for tile in row] for row in tiles
                )
        else:
            print("\n".join(tiles))
        if args.stats:
            floor_count = sum(row.count(FLOOR) for row in tiles)
            tile_count = args.width * args.height
            print(f"Walkable tiles: {floor_count}/{tile_count} ({floor_count / tile_count:.1%})",
                  file=sys.stderr)
        if args.route:
            (start_x, start_y), (end_x, end_y), steps = suggest_route(tiles)
            print(f"Spawn: {start_x},{start_y} | Exit: {end_x},{end_y} | Steps: {steps}",
                  file=sys.stderr)
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
