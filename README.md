# Cavern Tile Lab

A small Python toolkit for generating repeatable cave tilemaps for 2D game prototypes.

## Usage

Python 3.9 or newer is sufficient.

    python3 cavern.py --width 48 --height 24 --seed 42
    python3 cavern.py --width 48 --height 24 --seed 42 --csv cave.csv
    python3 cavern.py --width 48 --height 24 --seed 42 --pgm cave.pgm

ASCII previews use `#` for walls and `.` for floor. The CSV exports one row
per map row, using `1` for walls and `0` for floor. Coordinates start at the
top-left. PGM exports a plain grayscale image with black walls and white
floor tiles. Reuse the same seed, dimensions, smoothing step count, and wall chance
to reproduce a map.

The generator applies cellular automata smoothing and keeps the largest
region reachable through four-directional movement. Try `--steps 0`
to inspect the unsmoothed map. Use `--wall-chance` to change the starting
wall probability (default 0.42).

Add `--stats` to report the walkable tile count and percentage of the
full map, including the wall border, to standard error.

Add `--route` to suggest spawn and exit coordinates for a level prototype.

    python3 cavern.py --width 48 --height 24 --seed 42 --route

The report uses zero-based `x,y` coordinates and gives the shortest walking
distance between the suggested tiles. The two breadth-first searches find a
long route candidate. Cyclic maps can have a longer route elsewhere. The
report goes to standard error, leaving the preview or export unchanged.

Run the tests with `python3 -m unittest -v`.
