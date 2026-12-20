"""DALE and parallel DALE (P^DALE), using bit vectors and the standard library only.

A context is a list of rows, one integer per object. Among the n bits of a row,
the most significant stands for attribute m_1. Extents are integers too, with
bit k set when object g_{k+1} belongs to the set.
"""
from collections import deque
from multiprocessing import Pool


def prepare(rows, n):
    """Return the context together with its seeds, one for each distinct column.

    A seed is a pair (column extent, prefix mask P_j), listed in the order of
    the attributes. Of several equal columns only the first is kept.
    """
    full = (1 << n) - 1
    seen, seeds = set(), []
    for j in range(n):                      # j counts from 0 here
        bit = 1 << (n - 1 - j)
        col = sum(1 << k for k, r in enumerate(rows) if r & bit)
        if col not in seen:
            seen.add(col)
            prefix = full ^ ((1 << (n - j)) - 1)    # attributes before m_{j+1}
            seeds.append((col, prefix))
    return rows, full, seeds


def intent(ctx, extent):
    """The derivation A', by intersecting the rows of the objects in A."""
    rows, b, _ = ctx
    while extent:
        low = extent & -extent
        b &= rows[low.bit_length() - 1]
        extent ^= low
    return b


def explore(ctx, a, b, start):
    """Yield the concepts below (a, b), one level of the search tree at a time."""
    seeds = ctx[2]
    queue = deque([(a, b, start)])
    while queue:
        a, b, t = queue.popleft()
        yield a, b
        for i in range(t, len(seeds)):
            col, prefix = seeds[i]
            c = a & col
            if c != a:                       # the attribute is not yet in b
                d = intent(ctx, c)
                if not d & ~b & prefix:      # canonicity test
                    queue.append((c, d, i + 1))


def dale(rows, n):
    """All formal concepts, as pairs of integers (extent, intent)."""
    ctx = prepare(rows, n)
    top = (1 << len(rows)) - 1
    return list(explore(ctx, top, intent(ctx, top), 0))


def _init(ctx):
    global _CTX
    _CTX = ctx                               # read-only, shared by every task


def _branch(i):
    top = (1 << len(_CTX[0])) - 1
    col, prefix = _CTX[2][i]
    if col == top:
        return []
    d = intent(_CTX, col)
    # A seed is only a candidate child of the root: it must pass the test too,
    # or concepts belonging to another branch would be reported twice.
    if d & ~intent(_CTX, top) & prefix:
        return []
    return list(explore(_CTX, col, d, i + 1))


def parallel_dale(rows, n, workers=4):
    """All formal concepts, with one task for each seed. The order may vary."""
    ctx = prepare(rows, n)
    top = (1 << len(rows)) - 1
    result = [(top, intent(ctx, top))]
    with Pool(workers, initializer=_init, initargs=(ctx,)) as pool:
        for part in pool.imap_unordered(_branch, range(len(ctx[2]))):
            result.extend(part)
    return result
