"""Reproduces every number quoted in Appendix B (iris_v2.tex).

Pipeline: fuzzify (global min/max landmarks) -> select the 4 most typical
specimens per species (smallest sum of squared z-scores) -> count the concepts
of the one-sided fuzzy context (Goedel/min t-norm, crisp intents).
Run:  python3 iris_reproduce.py   (needs numpy and scikit-learn)
"""
import random
import numpy as np
from sklearn.datasets import load_iris

X, y = load_iris().data, load_iris().target
SPECIES = ["setosa", "versicolor", "virginica"]
lo, hi = X.min(0), X.max(0)
delta = (hi - lo) / 5


def fuzzify(X):
    cols = []
    for j in range(4):
        l1 = lo[j] + delta[j]; l2 = l1 + delta[j]; l3 = l2 + delta[j]; l4 = l3 + delta[j]
        x = X[:, j]
        short = np.where(x <= l1, 1.0, np.where(x < l2, (l2 - x) / (l2 - l1), 0.0))
        long_ = np.where(x <= l3, 0.0, np.where(x < l4, (x - l3) / (l4 - l3), 1.0))
        cols += [short, 1.0 - short - long_, long_]      # S, M, L (Ruspini: sum = 1)
    return np.array(cols).T                               # 150 x 12


def concepts(F):
    """Closed intents = intersection-closure of the alpha-cuts of the rows (plus M)."""
    m = F.shape[1]
    gens = {(1 << m) - 1}
    for row in F:
        for a in set(np.round(row, 10)):
            if a > 0:
                gens.add(sum(1 << j for j in range(m) if row[j] >= a - 1e-9))
    closed, frontier = set(gens), list(gens)
    while frontier:
        new = []
        for a in frontier:
            for g in gens:
                t = a & g
                if t not in closed:
                    closed.add(t); new.append(t)
        frontier = new
    return closed


def prototypes(c, k=4):
    idx = np.where(y == c)[0]
    Xc = X[idx]
    z = (((Xc - Xc.mean(0)) / Xc.std(0, ddof=1)) ** 2).sum(1)
    return [int(idx[i]) + 1 for i in np.argsort(z, kind="stable")[:k]]   # 1-based indices


F = fuzzify(X)
print("petal-width landmarks:", [round(lo[3] + k * delta[3], 2) for k in range(1, 5)])
print("all 150 specimens:", len(concepts(F)), "concepts")
rng = random.Random(2026)
for c, name in enumerate(SPECIES):
    sel = prototypes(c)
    full = len(concepts(F[y == c]))
    core = len(concepts(F[[i - 1 for i in sel]]))
    idx = list(np.where(y == c)[0])
    r = np.array([len(concepts(F[rng.sample(idx, 4)])) for _ in range(5000)])
    print(f"{name:11s} selected={sel} core={core} all50={full} "
          f"random4 median/IQR={np.median(r):.0f} ({np.percentile(r,25):.0f}-{np.percentile(r,75):.0f})")
