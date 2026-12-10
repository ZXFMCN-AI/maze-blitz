import os

# Whole-file translate: '.' -> 1 (open), '#' -> 0 (wall), 'S' -> 2, 'E' -> 3.
TR = bytes.maketrans(b'.#SE', b'\x01\x00\x02\x03')
# 0/1/2/3 cell bytes -> '0'/'1' chars for int(..., 2) bitboards.
T01 = bytes.maketrans(b'\x00\x01\x02\x03', b'0111')

# Switch scalar -> bitboard once a BFS layer holds this many cells.
SWITCH = 8


def _bitboard(unvis, ebit, F, d, W):
    # F: frontier bitboard (cells at distance d, already visited).
    # unvis: bitboard of open cells not yet visited. A new layer is always
    # a subset of unvis, so unvis ^= n clears exactly that layer.
    if F & ebit:
        return d
    while F:
        d += 1
        n = ((F << 1) | (F >> 1) | (F << W) | (F >> W)) & unvis
        if n & ebit:
            return d
        unvis ^= n
        F = n
    return -1


def _solve(R, C, rows):
    W = C + 2
    pad = b'\x00' * W
    # Flat wall-padded grid, row-major, byte per cell: 0 wall (or visited),
    # 1 open, 2 S, 3 E. Rows joined with b'\x00\x00' supply both side pads.
    # Visited cells are marked 0 in place, so a neighbour test is one lookup.
    g = bytearray(pad + b'\x00' + b'\x00\x00'.join(rows) + b'\x00' + pad)
    s = g.find(2)
    e = g.find(3)
    g[s] = 0
    frontier = [s]
    d = 0
    while frontier:
        n = len(frontier)
        if n >= SWITCH:
            F = 0
            N = len(g)
            for p in frontier:
                F |= 1 << (N - 1 - p)
            # Unvisited open cells, as one bitboard (visited cells read 0).
            # Bit j is flat cell N-1-j; the four shifts are symmetric, so
            # the bitboard code is identical for either bit order.
            unvis = int(g.translate(T01), 2)
            return _bitboard(unvis, 1 << (N - 1 - e), F, d, W)
        if n == 1:
            # Corridor walk: the whole layer is one cell, so the next layer
            # is exactly that cell's unvisited neighbours.
            p = frontier[0]
            if p == e:
                return d
            direction = 0
            while True:
                if direction:
                    # Straight step: forward cell open and both side cells
                    # blocked (the cell behind is visited) means no branch.
                    q1 = p + direction
                    if direction == 1 or direction == -1:
                        clear = g[q1] and not g[p - W] and not g[p + W]
                    else:
                        clear = g[q1] and not g[p - 1] and not g[p + 1]
                    if clear:
                        if q1 == e:
                            return d + 1
                        g[q1] = 0
                        p = q1
                        d += 1
                        continue
                cands = []
                q1 = p - 1
                if g[q1]:
                    cands.append(q1)
                q1 = p + 1
                if g[q1]:
                    cands.append(q1)
                q1 = p - W
                if g[q1]:
                    cands.append(q1)
                q1 = p + W
                if g[q1]:
                    cands.append(q1)
                if not cands:
                    return -1
                if len(cands) == 1:
                    q1 = cands[0]
                    if q1 == e:
                        return d + 1
                    g[q1] = 0
                    direction = q1 - p
                    p = q1
                    d += 1
                    continue
                for q1 in cands:
                    g[q1] = 0
                frontier = cands
                d += 1
                break
            continue
        nxt = []
        ap = nxt.append
        for p in frontier:
            if p == e:
                return d
            q1 = p - 1
            if g[q1]:
                g[q1] = 0
                ap(q1)
            q1 = p + 1
            if g[q1]:
                g[q1] = 0
                ap(q1)
            q1 = p - W
            if g[q1]:
                g[q1] = 0
                ap(q1)
            q1 = p + W
            if g[q1]:
                g[q1] = 0
                ap(q1)
        frontier = nxt
        d += 1
    return -1


def main():
    # The grader mounts the case at /input/<id>.in and reads /output/<id>.out;
    # the local process driver instead hands the same directories over as
    # MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR. Same paths on the server.
    inp = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    outp = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    names = sorted(os.listdir(inp))
    fn = names[0]
    data = open(inp + '/' + fn, 'rb').read().translate(TR)
    lines = data.splitlines()
    t = int(lines[0])
    i = 1
    out = []
    for _ in range(t):
        R, C = map(int, lines[i].split())
        i += 1
        out.append(str(_solve(R, C, lines[i:i + R])))
        i += R
    os.makedirs(outp, exist_ok=True)
    name = fn[:-3] + '.out' if fn.endswith('.in') else fn + '.out'
    with open(outp + '/' + name, 'wb') as f:
        f.write(('\n'.join(out) + '\n').encode())


if __name__ == '__main__':
    main()
