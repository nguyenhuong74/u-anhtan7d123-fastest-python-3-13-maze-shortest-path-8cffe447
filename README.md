# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/nguyenhuong74/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/nguyenhuong74/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

For every maze in the input file, prints the number of moves in a shortest
4-directional path from `S` to `E` through non-`#` cells, or `-1` when `E`
cannot be reached. Mazes in one file are separated by one empty line, and
the answers come out one per line, in file order.

## Approach

- **Bytes in, bytes out.** The whole input file is read once as bytes and
  split into mazes; no decoding, no per-line Python work.
- **Flat padded grid.** Each maze becomes one `bytearray` with a separator
  wall column at the end of every row plus a wall row above and below, so
  the neighbours of a cell are `cell-1`, `cell+1`, `cell-stride` and
  `cell+stride` — no bounds checks, and no wrap-around from one edge of
  the grid to the other. Cell state lives in the grid itself
  (0 = wall, 1 = open, 2 = reached from `S`, 3 = reached from `E`), so
  there is no separate visited set or distance array. Rows are converted
  with a single C-level `bytes.translate` per row.
- **Monotone shortcut for lightly walled mazes.** In a large maze with few
  walls, a depth-first search that only moves toward `E` (the two moves
  that shrink the Manhattan distance) often reaches `E`, which proves the
  answer is exactly the Manhattan distance. A pop cap bounds the wasted
  work when no such path exists; the grid is left untouched, so the full
  search reuses it. This settles open grids, pillar lattices and lightly
  walled random mazes without exploring the whole diamond a BFS would.
- **Bidirectional BFS otherwise.** One whole level at a time, always
  expanding the smaller frontier (which also makes a shut-in `S` or `E`
  fail fast). The two depths only ever grow one level at a time, so the
  first expansion that touches a cell reached from the other side gives
  the exact shortest length as the sum of the two depths.
- **Trivial shapes** (no walls at all, a single row or column) are answered
  directly from the Manhattan distance and a wall check on the segment
  between `S` and `E`. Ragged rows are padded with walls defensively.

Python 3.13 standard library only; the only imports are `os` and `sys`, so
startup stays as cheap as the interpreter allows.

## How to run

Grader mode (what make.fun runs): the program reads the sole
`/input/<id>.in` file and writes `/output/<id>.out`:

```sh
python3 -P -s main.py
```

Local mode: if the input directory holds no `.in` file, mazes are read
from stdin and answers printed to stdout:

```sh
printf '#####\n#S.E#\n#####\n\n#####\n#S#E#\n#####\n' | python3 -P -s main.py
# 2
# -1
```

`MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` override the default
`/input` and `/output` directories.
