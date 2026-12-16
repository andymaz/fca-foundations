"""DALE and parallel DALE. Row k of a context is an integer whose most
significant of n bits stands for attribute m_1."""
from collections import deque
from multiprocessing import Pool


def prepare(rows, n):
    full = (1 << n) - 1
    seen, seeds = set(), []
    for j in range(n):                      # j is 0-based here
        bit = 1 << (n - 1 - j)
        col = sum(1 << k for k, r in enumerate(rows) if r & bit)
        if col not in seen:                 # keep the smallest index
            seen.add(col)
            prefix = full ^ ((1 << (n - j)) - 1)
            seeds.append((col, prefix))
    return rows, full, seeds


def intent(ctx, extent):
    rows, b, _ = ctx
    while extent:
        low = extent & -extent
        b &= rows[low.bit_length() - 1]
        extent ^= low
    return b


def explore(ctx, a, b, start):
    seeds = ctx[2]
    queue = deque([(a, b, start)])
    while queue:
        a, b, s = queue.popleft()
        yield a, b
        for i in range(s, len(seeds)):
            col, prefix = seeds[i]
            c = a & col
            if c != a:
                d = intent(ctx, c)
                if not d & ~b & prefix:
                    queue.append((c, d, i + 1))


def dale(rows, n):
    ctx = prepare(rows, n)
    top = (1 << len(rows)) - 1
    return list(explore(ctx, top, intent(ctx, top), 0))


def _init(ctx):
    global _CTX
    _CTX = ctx


def _branch(i):
    top = (1 << len(_CTX[0])) - 1
    col, prefix = _CTX[2][i]
    if col == top:
        return []
    d = intent(_CTX, col)
    if d & ~intent(_CTX, top) & prefix:
        return []
    return list(explore(_CTX, col, d, i + 1))


def parallel_dale(rows, n, workers=4):
    ctx = prepare(rows, n)
    top = (1 << len(rows)) - 1
    result = [(top, intent(ctx, top))]
    with Pool(workers, initializer=_init, initargs=(ctx,)) as pool:
        for part in pool.imap_unordered(_branch, range(len(ctx[2]))):
            result.extend(part)
    return result
