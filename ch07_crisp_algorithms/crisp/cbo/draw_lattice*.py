import random
import matplotlib
matplotlib.use("Agg")
import os
from pathlib import Path
import matplotlib.pyplot as plt
from crisp_cbo import CBO
from context.table import Context
from util.util import Util


def order_and_covers(extents):
    n = len(extents)
    below = [{j for j in range(n) if extents[j] < extents[i]} for i in range(n)]
    covers = [(j, i) for i in range(n) for j in below[i]
              if not any(j in below[k] for k in below[i])]   # (lower, upper)
    return below, covers


def conjugate_order(below):

    n = len(below)
    adj = [{j for j in range(n) if j != i and j not in below[i] and i not in below[j]}
           for i in range(n)]
    result = set()
    while any(adj):
        a = next(i for i in range(n) if adj[i])
        b = min(adj[a])
        forced, stack = {(a, b)}, [(a, b)]
        while stack:
            u, v = stack.pop()
            implied = [(u, w) for w in adj[u] if w != v and w not in adj[v]]
            implied += [(w, v) for w in adj[v] if w != u and w not in adj[u]]
            for x, y in implied:
                if (y, x) in forced:
                    return None
                if (x, y) not in forced:
                    forced.add((x, y))
                    stack.append((x, y))
        result |= forced
        for u, v in forced:
            adj[u].discard(v)
            adj[v].discard(u)
    return result


def dominance_layout(below, conj):
    n = len(below)
    r1 = [len(below[i]) + sum((j, i) in conj for j in range(n)) for i in range(n)]
    r2 = [len(below[i]) + sum((i, j) in conj for j in range(n)) for i in range(n)]
    return {i: (r1[i] - r2[i], r1[i] + r2[i]) for i in range(n)}


def layered_layout(below, covers, restarts=40, sweeps=12, seed=0):
    n = len(below)
    level = [0] * n
    for i in sorted(range(n), key=lambda i: len(below[i])):
        level[i] = 1 + max((level[j] for j in below[i]), default=-1)

    # Split long edges with dummy nodes so crossings are counted properly
    layers = [[] for _ in range(max(level) + 1)]
    for i in range(n):
        layers[level[i]].append(i)
    down, up = {i: [] for i in range(n)}, {i: [] for i in range(n)}
    paths, nxt = [], n
    for lo, hi in covers:
        path = [lo]
        for h in range(level[lo] + 1, level[hi]):
            layers[h].append(nxt)
            down[nxt], up[nxt] = [], []
            path.append(nxt)
            nxt += 1
        path.append(hi)
        for u, v in zip(path, path[1:]):
            up[u].append(v)
            down[v].append(u)
        paths.append(path)

    def crossings(ls):
        total = 0
        for a, b in zip(ls, ls[1:]):
            pos = {v: k for k, v in enumerate(b)}
            ends = [p for u in a for p in sorted(pos[v] for v in up[u])]
            total += sum(x > y for k, x in enumerate(ends) for y in ends[k + 1:])
        return total

    rng = random.Random(seed)
    best, best_c = None, float("inf")
    for _ in range(restarts):
        ls = [rng.sample(l, len(l)) for l in layers]
        for s in range(sweeps):
            nbrs, idx = (down, range(1, len(ls))) if s % 2 == 0 else (up, range(len(ls) - 2, -1, -1))
            for h in idx:
                ref = ls[h - 1] if s % 2 == 0 else ls[h + 1]
                pos = {v: k for k, v in enumerate(ref)}
                ls[h].sort(key=lambda v: sum(pos[u] for u in nbrs[v]) / len(nbrs[v])
                           if nbrs[v] else len(ref) / 2)
            c = crossings(ls)
            if c < best_c:
                best, best_c = [list(l) for l in ls], c

    # Pull nodes towards their neighbours while keeping order and spacing
    x = {v: k - (len(l) - 1) / 2 for l in best for k, v in enumerate(l)}
    for _ in range(30):
        for l in best:
            want = [sum(x[u] for u in down[v] + up[v]) / max(1, len(down[v] + up[v])) for v in l]
            left, right = want[:], want[:]
            for k in range(1, len(l)):
                left[k] = max(left[k], left[k - 1] + 1)
            for k in range(len(l) - 2, -1, -1):
                right[k] = min(right[k], right[k + 1] - 1)
            for v, a, b in zip(l, left, right):
                x[v] = (a + b) / 2

    pos = {v: (x[v], h) for h, l in enumerate(best) for v in l}
    return pos, paths, best_c


def reduced_labels(extents, intents, obj_names, attrib_names):
    """Each object/attribute written once, at its object/attribute concept."""
    labels = [["", ""] for _ in extents]
    for g, name in enumerate(obj_names):
        i = min((i for i, e in enumerate(extents) if g in e), key=lambda i: len(extents[i]))
        labels[i][1] += ("," if labels[i][1] else "") + str(name)
    for m, name in enumerate(attrib_names):
        i = min((i for i, b in enumerate(intents) if m in b), key=lambda i: len(intents[i]))
        labels[i][0] += ("," if labels[i][0] else "") + str(name)
    return labels


def draw_lattice(concepts, obj_names, attrib_names, path="lattice.png"):
    extents = [frozenset(e) for e, _ in concepts]
    intents = [frozenset(b) for _, b in concepts]
    below, covers = order_and_covers(extents)
    conj = conjugate_order(below)
    if conj is not None:
        pos = dominance_layout(below, conj)
        paths, n_cross = [list(c) for c in covers], 0
    else:
        pos, paths, n_cross = layered_layout(below, covers)

    xs, ys = zip(*pos.values())
    fig, ax = plt.subplots(figsize=(max(6, min(16, (max(xs) - min(xs)) * 0.7 + 3)),
                                    max(6, min(16, (max(ys) - min(ys)) * 0.5 + 2))))
    for p in paths:
        ax.plot([pos[v][0] for v in p], [pos[v][1] for v in p], color="0.35", lw=1.2, zorder=1)
    for i, (above, under) in enumerate(reduced_labels(extents, intents, obj_names, attrib_names)):
        ax.scatter(*pos[i], s=90, color="white", edgecolor="black", zorder=2)
        for text, dy, va in ((above, 8, "bottom"), (under, -8, "top")):
            if text:
                ax.annotate(text, pos[i], (0, dy), textcoords="offset points",
                            ha="center", va=va, fontsize=9, zorder=3)
    ax.axis("off")
    ax.margins(0.1)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return {"planar": conj is not None, "crossings": n_cross}

def unpack_concept(c):
    """Extract (extent, intent) regardless of Concept attribute naming."""
    for ext_name, int_name in [
        ("extent", "intent"),
        ("ext", "int"),
        ("obj", "attrib"),
        ("A", "B"),
        ("_Concept__extent", "_Concept__intent"),
        ("_Concept__ext", "_Concept__int"),
    ]:
        if hasattr(c, ext_name) and hasattr(c, int_name):
            return getattr(c, ext_name), getattr(c, int_name)

    collections = [v for v in vars(c).values() if isinstance(v, (list, set, tuple))]
    if len(collections) >= 2:
        return collections[0], collections[1]
    raise AttributeError(f"Cannot find extent/intent on Concept: {vars(c)}")


if __name__ == "__main__":
    # Load crisp context from CSV
    ctx = Context("../io/dav_11.csv")
    util = Util(ctx)

    # Initialize crisp
    cbo = CBO(util)

    # Initial concept: all objects
    extent = cbo.obj
    intent = util.up_arrow(extent)

    # Generate all formal concepts
    cbo.generate_from(extent, intent, 0)

    # Convert Concept objects to (extent, intent) tuples and draw
    pairs = [unpack_concept(c) for c in cbo.get_concepts()]
    out_file = Path(__file__).with_name("lattice.png")
    _ = draw_lattice(pairs, util.obj_names, util.attrib_names, out_file)
    print("Saved to:", out_file)
