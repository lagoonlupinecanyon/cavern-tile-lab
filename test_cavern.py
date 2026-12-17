import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from cavern import generate, suggest_route


class CavernTests(unittest.TestCase):
    def test_seed_and_wall_border(self):
        tiles = generate(32, 18, 42)
        self.assertEqual(tiles, generate(32, 18, 42))
        self.assertNotEqual(tiles, generate(32, 18, 43))
        self.assertEqual(len(tiles), 18)
        self.assertTrue(all(len(row) == 32 for row in tiles))
        self.assertEqual(tiles[0], "#" * 32)
        self.assertEqual(tiles[-1], "#" * 32)
        self.assertTrue(all(row[0] == row[-1] == "#" for row in tiles))

    def test_walkable_tiles_are_connected(self):
        tiles = generate(36, 20, 7, steps=0)
        floor = {
            (x, y)
            for y, row in enumerate(tiles)
            for x, tile in enumerate(row)
            if tile == "."
        }
        start = next(iter(floor))
        visited = {start}
        stack = [start]
        while stack:
            x, y = stack.pop()
            for point in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if point in floor and point not in visited:
                    visited.add(point)
                    stack.append(point)
        self.assertEqual(visited, floor)

    def test_minimum_map_remains_walkable(self):
        self.assertEqual(generate(3, 3, 42), ["###", "#.#", "###"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            generate(2, 5, 42)
        with self.assertRaises(ValueError):
            generate(5, 5, 42, steps=-1)

    def test_csv_matches_ascii_preview(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cave.csv"
            script = Path(__file__).with_name("cavern.py")
            subprocess.run(
                [sys.executable, str(script), "--width", "16", "--height", "10",
                 "--seed", "7", "--csv", str(path)],
                check=True,
            )
            with path.open(newline="", encoding="utf-8") as source:
                rows = list(csv.reader(source))
        self.assertEqual(rows, [
            ["1" if tile == "#" else "0" for tile in row]
            for row in generate(16, 10, 7)
        ])

    def test_route_uses_four_directional_walking_distance(self):
        tiles = ["#####", "#...#", "###.#", "#...#", "#####"]
        self.assertEqual(suggest_route(tiles), ((1, 3), (1, 1), 6))

    def test_route_preserves_preview_output_on_single_floor_tile(self):
        script = Path(__file__).with_name("cavern.py")
        result = subprocess.run(
            [sys.executable, str(script), "--width", "3", "--height", "3", "--route"],
            check=True, capture_output=True, text=True,
        )
        self.assertEqual(result.stdout, "###\n#.#\n###\n")
        self.assertEqual(result.stderr, "Spawn: 1,1 | Exit: 1,1 | Steps: 0\n")
