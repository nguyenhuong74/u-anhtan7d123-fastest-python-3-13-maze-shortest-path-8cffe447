"""Fastest maze shortest-path solver (Python 3.13, standard library only).

Reads every maze in the single /input/<id>.in file (mazes separated by one
empty line) and writes one answer per maze to /output/<id>.out: the number
of 4-directional moves in a shortest S -> E path through non-'#' cells, or
-1 when E is unreachable.

Method: for a large maze with few walls, first try a capped depth-first
search that only moves toward E (right/left and down/up in the directions
that shrink the Manhattan distance); reaching E that way proves the answer
is exactly the Manhattan distance, which settles open grids, pillar
lattices and lightly walled random mazes without a full search.  Otherwise
bidirectional breadth-first search, one whole level at a time,
always expanding the smaller frontier.  Each maze is flattened into a
single bytearray with a one-cell wall border (a separator wall column at
the end of every row plus a wall row above and below), so the four
neighbours of a cell are simply cell-1, cell+1, cell-stride and
cell+stride with no bounds checks and no wrap-around.  Cell states are
stored in the grid itself: 0 = wall, 1 = open and unvisited,
2 = reached from S, 3 = reached from E.  Because the two search depths
da and db only ever grow one level at a time, the first time an expansion
touches a cell reached from the other side, da + db is exactly the
shortest-path length.

Local use: if the input directory holds no .in file, mazes are read from
stdin and answers printed to stdout.  MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR override the default /input and /output directories.
"""

import os
import sys

# '#' -> 0 (wall); every other byte -> 1 (open).  S and E are overwritten
# with their side markers after the grid is built.
_TABLE = bytes(0 if i == 35 else 1 for i in range(256))


def solve(maze):
    """Shortest S -> E distance for one maze given as bytes, or -1."""
    rows = maze.split(b"\n")
    nrows = len(rows)
    ncols = max(map(len, rows))
    if ncols == 0:
        return -1

    s_pos = maze.find(83)  # 'S'
    e_pos = maze.find(69)  # 'E'
    if s_pos < 0 or e_pos < 0:
        return -1
    s_row = maze.count(b"\n", 0, s_pos)
    s_col = s_pos - maze.rfind(b"\n", 0, s_pos) - 1
    e_row = maze.count(b"\n", 0, e_pos)
    e_col = e_pos - maze.rfind(b"\n", 0, e_pos) - 1
    manhattan = abs(s_row - e_row) + abs(s_col - e_col)

    # Fast paths: no walls at all, or a single row / column (the only
    # possible route is the straight segment between S and E).
    walls = maze.count(35)
    if walls == 0:
        return manhattan
    if nrows == 1 or ncols == 1:
        lo, hi = (s_pos, e_pos) if s_pos < e_pos else (e_pos, s_pos)
        return -1 if 35 in maze[lo:hi] else manhattan

    stride = ncols + 1
    grid = bytearray((nrows + 2) * stride)  # zero-filled: all walls
    table = _TABLE
    off = stride
    for row in rows:
        # Ragged rows are fine: the slice length matches the row length,
        # so short rows simply leave wall padding behind them.
        grid[off:off + len(row)] = row.translate(table)
        off += stride

    start = (s_row + 1) * stride + s_col
    goal = (e_row + 1) * stride + e_col
    grid[start] = 2
    grid[goal] = 3

    # Monotone attempt: in a large, lightly walled maze a shortest path
    # often never moves away from E.  Depth-first search over the two
    # toward-E moves only; reaching E proves the answer is the Manhattan
    # distance.  The pop cap bounds the wasted work when no such path
    # exists (or the search order is unlucky), and the grid is left
    # untouched either way, so the full search below can reuse it.
    if manhattan > 50 and walls * 10 < nrows * ncols * 3:
        row_step = stride if e_row > s_row else -stride if e_row < s_row else 0
        col_step = 1 if e_col > s_col else -1 if e_col < s_col else 0
        if abs(e_col - s_col) >= abs(e_row - s_row):
            first, second = col_step, row_step
        else:
            first, second = row_step, col_step
        visited = bytearray(len(grid))
        visited[start] = 1
        stack = [start]
        pop = stack.pop
        push = stack.append
        cap = manhattan * 16 + 5000
        pops = 0
        g = grid
        while stack:
            cell = pop()
            pops += 1
            if pops > cap:
                break
            if cell == goal:
                return manhattan
            if second:
                n = cell + second
                if g[n] & 1 and not visited[n]:
                    visited[n] = 1
                    push(n)
            if first:
                n = cell + first
                if g[n] & 1 and not visited[n]:
                    visited[n] = 1
                    push(n)

    front_a = [start]
    front_b = [goal]
    depth_a = 0
    depth_b = 0
    g = grid
    st = stride

    while front_a and front_b:
        if len(front_a) < len(front_b) or (
            len(front_a) == len(front_b) and depth_a <= depth_b
        ):
            depth_a += 1
            nxt = []
            append = nxt.append
            for cell in front_a:
                n = cell - 1
                v = g[n]
                if v == 1:
                    g[n] = 2
                    append(n)
                elif v == 3:
                    return depth_a + depth_b
                n = cell + 1
                v = g[n]
                if v == 1:
                    g[n] = 2
                    append(n)
                elif v == 3:
                    return depth_a + depth_b
                n = cell - st
                v = g[n]
                if v == 1:
                    g[n] = 2
                    append(n)
                elif v == 3:
                    return depth_a + depth_b
                n = cell + st
                v = g[n]
                if v == 1:
                    g[n] = 2
                    append(n)
                elif v == 3:
                    return depth_a + depth_b
            front_a = nxt
        else:
            depth_b += 1
            nxt = []
            append = nxt.append
            for cell in front_b:
                n = cell - 1
                v = g[n]
                if v == 1:
                    g[n] = 3
                    append(n)
                elif v == 2:
                    return depth_a + depth_b
                n = cell + 1
                v = g[n]
                if v == 1:
                    g[n] = 3
                    append(n)
                elif v == 2:
                    return depth_a + depth_b
                n = cell - st
                v = g[n]
                if v == 1:
                    g[n] = 3
                    append(n)
                elif v == 2:
                    return depth_a + depth_b
                n = cell + st
                v = g[n]
                if v == 1:
                    g[n] = 3
                    append(n)
                elif v == 2:
                    return depth_a + depth_b
            front_b = nxt
    return -1


def answers(data):
    """One answer (as text) per maze in the whole input file."""
    if 13 in data:  # tolerate CRLF even though the spec forbids it
        data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    data = data.strip(b"\n")
    if not data:
        return []
    return [str(solve(maze)) for maze in data.split(b"\n\n") if maze.strip()]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for entry in os.listdir(in_dir):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None

    if name is None:
        # Local fallback: stdin -> stdout.
        result = answers(sys.stdin.buffer.read())
        sys.stdout.write("\n".join(result) + ("\n" if result else ""))
        return

    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    result = answers(data)
    out_path = os.path.join(out_dir, name[:-3] + ".out")
    with open(out_path, "wb") as fh:
        fh.write(("\n".join(result) + ("\n" if result else "")).encode())


if __name__ == "__main__":
    main()
