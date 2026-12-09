"""64-Maze Blitz: fastest Python shortest-path solver.

Reads one batch of grid mazes from /input/<id>.in and writes one answer
line per maze to /output/<id>.out: the fewest 4-directional steps from 'S'
to 'E', or -1 when 'E' cannot be reached.

Method: bidirectional bitset breadth-first search over the whole grid at
once. The grid is one Python int, one bit per cell in row-major order with
a padding bit after every row (always a wall, so a step can never wrap from
one row to the next). Each search level is a handful of integer operations
on that one int: the frontier expands left/right with a 1-bit shift and
up/down with a shift by one row, masked by the cells not visited yet.
The search runs from 'S' and from 'E' in strict alternation; the first
time the fresh frontier of one side touches the current frontier of the
other side, the sum of the two sides' levels is the shortest distance
(levels are checked in strictly increasing sum order, so the first touch
is the shortest path). A side whose frontier empties means its start is
cut off: the answer is -1.

Row masks are built with a bit-gather trick: each row's bytes are
translated to 0/1, read as an int, and the low bit of every 8-byte group
is gathered into consecutive bits with one multiplication by a magic
constant (verified against a plain per-cell packer).

File I/O only: standard input and output are never used.
Standard library only. Deterministic: the same input always yields the
same output bytes.
"""

import os

IN_DIR = "/input"
OUT_DIR = "/output"

# Byte translation: '#' (wall) -> 0, every other byte -> 1 (open cell).
_TR = bytes(0 if b == 35 else 1 for b in range(256))
# Magic for gathering the low bit of each byte of an 8-byte group into
# 8 consecutive bits: ((chunk * _MAGIC) >> 49) & 0xFF.
_MAGIC = sum(1 << (49 - 7 * j) for j in range(8))
_MASK64 = (1 << 64) - 1


def _pack_row(row):
    """Bitmask of one row: bit j is 1 exactly when row[j] is not '#'."""
    x = int.from_bytes(row.translate(_TR), "little")
    n = len(row)
    full = n // 8
    mask = 0
    for i in range(full):
        chunk = (x >> (64 * i)) & _MASK64
        mask |= (((chunk * _MAGIC) >> 49) & 0xFF) << (8 * i)
    if n % 8:
        chunk = x >> (64 * full)
        mask |= (((chunk * _MAGIC) >> 49) & 0xFF) << (8 * full)
    return mask


def solve_maze(rows, nrows, ncols, sr, sc, er, ec):
    """Shortest S->E steps in one maze, or -1. rows: list of bytes, len C."""
    width = ncols + 1  # one padding bit per row, always a wall
    free = 0
    for r in range(nrows):
        free |= _pack_row(rows[r]) << (r * width)
    start_bit = 1 << (sr * width + sc)
    end_bit = 1 << (er * width + ec)
    # Cells each side may still step onto (open cells it has not visited).
    avail_f = free & ~start_bit
    avail_b = free & ~end_bit
    front_f = start_bit
    front_b = end_bit
    dist_f = dist_b = 0
    while True:
        dist_f += 1
        nxt = ((front_f << 1) | (front_f >> 1)
               | (front_f << width) | (front_f >> width)) & avail_f
        if not nxt:
            return -1
        if nxt & front_b:
            return dist_f + dist_b
        avail_f ^= nxt
        front_f = nxt
        dist_b += 1
        nxt = ((front_b << 1) | (front_b >> 1)
               | (front_b << width) | (front_b >> width)) & avail_b
        if not nxt:
            return -1
        if nxt & front_f:
            return dist_f + dist_b
        avail_b ^= nxt
        front_b = nxt


def main():
    names = os.listdir(IN_DIR)
    name = None
    for n in names:
        if n.endswith(".in"):
            name = n
            break
    if name is None:
        name = names[0]
    in_path = os.path.join(IN_DIR, name)
    stem = os.path.splitext(name)[0]
    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, stem + ".out")

    with open(in_path, "rb") as fh:
        data = fh.read()
    lines = data.split(b"\n")
    total = int(lines[0])
    idx = 1
    answers = []
    for _ in range(total):
        dims = lines[idx].split()
        idx += 1
        nrows = int(dims[0])
        ncols = int(dims[1])
        rows = lines[idx:idx + nrows]
        idx += nrows
        sr = sc = er = ec = -1
        for ri, row in enumerate(rows):
            j = row.find(b"S")
            if j >= 0:
                sr, sc = ri, j
            j = row.find(b"E")
            if j >= 0:
                er, ec = ri, j
        answers.append(str(solve_maze(rows, nrows, ncols, sr, sc, er, ec)))

    with open(out_path, "wb") as fh:
        fh.write(("\n".join(answers) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
