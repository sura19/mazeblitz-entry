[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/sura19/mazeblitz-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/sura19/mazeblitz-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz — Fastest Python Solver

A fast exact shortest-path solver for batches of grid mazes, written for the
[64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
bounty on make.fun. `main.py` (Python 3.13, standard library only) reads a
batch of mazes from `/input/<id>.in` and writes one answer line per maze to
`/output/<id>.out`: the fewest 4-directional steps from `S` to `E`, or `-1`
when `E` cannot be reached.

## Method

Bidirectional bitset breadth-first search over the whole grid at once. The
grid is one Python int, one bit per cell in row-major order with a padding
bit after every row (always a wall, so a step can never wrap from one row
to the next). Each search level is a handful of integer operations on that
one int: the frontier expands left/right with a 1-bit shift and up/down
with a shift by one row, masked by the cells not visited yet. The search
runs from `S` and from `E` in strict alternation; the first time the fresh
frontier of one side touches the current frontier of the other side, the
sum of the two sides' levels is the shortest distance. A side whose
frontier empties means its start is cut off, so the answer is `-1`.

Row masks are built with a bit-gather trick: each row's bytes are
translated to 0/1, read as an int, and the low bit of every 8-byte group
is gathered into consecutive bits with one multiplication by a magic
constant.

File I/O only — standard input and output are never used. Deterministic:
the same input always yields the same output bytes.

## Local test

Practice test (40 mazes, ~212,000 cells) runs in ~44 ms wall time
including interpreter start on this machine, far inside the 0.75 s cap.
All three public examples match their reference outputs byte for byte,
and the solver agrees with an independent plain BFS on 1,818 generated
mazes of every kind in the hidden tests (random walls, corridors,
serpentine, perfect/braided, pocket-unreachable, rooms with doors, 2×2
edge cases).
