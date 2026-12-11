# 64-Maze Blitz — fastest Python solver

[![make.fun · 64-Maze Blitz](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/ZXFMCN-AI/maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/ZXFMCN-AI/maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for make.fun `u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142`
(64-Maze Blitz, deadline Dec 15 09:00 CST, free entry). `main.py` is Python 3.13,
standard library only, no network, one file.

## What it does

Reads the test batch from `/input/<id>.in` (the only file in `/input`) and writes
one line per maze to `/output/<id>.out`: the minimum number of 4-directional steps
from `S` to `E`, or `-1` if unreachable. Steps are edges, not cells on the path.
Stdin is closed and stdout is not read, so the program never uses them.
(The kit's sample check script uses stdin/stdout; that is wrong for grading —
the rules say the entry reads/writes files.)

Local runs (and the kit's `--driver process` local check) hand the same
directories over as `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` instead of
mounting `/input` / `/output`; the program honors those variables and falls
back to `/input` and `/output`, exactly like the platform's own null entry.

## Method

Hybrid BFS, chosen per maze by how the frontier behaves:

1. **Whole-file I/O.** The input is read once and translated in C
   (`.`→1 open, `#`→0 wall, `S`→2, `E`→3). Each maze becomes one flat
   wall-padded byte grid, built with a single `join` — rows joined with
   `b'\x00\x00'` supply both side pads at once, so neighbour checks never
   need bounds tests and a step left from column 0 can never wrap to the
   row above.
2. **Scalar BFS with mark-visited.** Visited cells are zeroed in place in
   the grid, so a neighbour test is a single byte lookup. A layer is a plain
   list; the exit is detected when its cell is popped, not per neighbour.
3. **Corridor walk.** When a whole layer is one cell, the next layer is
   exactly that cell's unvisited neighbours, so the solver walks the corridor
   directly instead of queueing: a straight step costs three byte lookups
   (forward cell open, both side cells blocked — the cell behind is already
   visited, so there is no branch). On a branch it re-enqueues and resumes
   normal BFS; on a dead end it returns `-1`. This is what makes long
   serpentine/spiral corridors cheap: a 120×120 snake (answer 7140) takes
   ~1.8 ms instead of ~19 ms for a pure bitboard BFS.
4. **Whole-grid bitboard BFS.** Once a layer holds 8 cells, the solver
   switches to Python big ints as bitsets: one int holds the whole padded
   grid, one layer is four shifts + ORs masked by the unvisited-open
   bitboard (`unvis ^= n` clears exactly the new layer). The unvisited
   bitboard is built at switch time with a single `int(..., 2)` over the
   translated grid. The switch is one-way; there is no thrashing.

## Limits

- Input bounds per the brief: 1–64 mazes per test, each 2–120 rows/cols,
  at most 250,000 cells per hidden test. Exactly one `S` and one `E` per
  maze, on different cells. No diagonals, no wrap-around.
- Time cap 0.75 s per hidden test (wall, including Python start). The
  solver is built to stay far under it: the practice test below is ~9 ms
  of solver CPU on this machine, and the slowest synthetic hidden-like
  test measured (ten 120×120 serpentines) is ~18 ms.
- No sleeps, no clock games: the program does the same work every run and
  exits as soon as the answers are written.

## Results (local VM, dev examples)

`grade-local --driver process`: **100/100 points, 3/3 tests passed**
(ex1-brief 34/34, ex2-edges 33/33, p1-practice 33/33).

Solver CPU time (excluding interpreter start, median of 9 runs,
`time.process_time()`), local Python 3.12.3 and 3.13.7 — the grader runs
3.13 and is roughly 4× slower than a fast laptop, so treat these as local
numbers, not grader times:

| example | cells | solver CPU |
|---|---|---|
| ex1-brief | 29 | < 0.1 ms |
| ex2-edges | ~1,000 | ~0.1 ms |
| p1-practice | 212,393 | 8.6 ms (3.13), 8.8 ms (3.12) |

Whole-program wall time (best of 5, Python 3.13.7, includes ~17 ms
interpreter start): ex1 20.0 ms, ex2 25.2 ms, p1 31.3 ms.

Synthetic hidden-like tests (median CPU, 10 mazes each): 120×120
serpentines 17.9 ms vs 189 ms for a pure bitboard BFS; 119×119 braided
4.7 ms; 120×120 open 2.9 ms.

## Reproduce

```sh
# needs python3.13 on PATH (the kit's process driver requires it)
cd <64-maze-kit>
node cli/makefun.mjs grade-local --kit . \
  --bot /path/to/this/repo --driver process
```

Or run it directly against one example (the `MAKEFUN_*` variables are
what the process driver sets; without them it uses `/input`, `/output`):

```sh
mkdir -p /tmp/in /tmp/out
cp <kit>/examples/input/p1-practice.in /tmp/in/
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3.13 main.py
diff /tmp/out/p1-practice.out <kit>/examples/reference/p1-practice.out
```

Correctness was also checked against an independent deque BFS on 1,059
generated mazes (random walls, serpentine, braided, rooms, plus hand-made
edge cases: 2×2, adjacent `S`/`E`, boxed-in `S`, diagonal-only reach,
120-long corridors, no-wrap traps): 0 mismatches.
