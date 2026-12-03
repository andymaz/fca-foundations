"""Companion script for Chapter 10: a case study on the Wine data."""
from itertools import combinations
import numpy as np
from sklearn.datasets import load_wine

data = load_wine()
X, y, n = data.data, data.target, len(data.target)
FEATURES = [("alcohol", "A"), ("flavanoids", "F"),
            ("color_intensity", "C"), ("proline", "P")]
LABELS = [s + t for _, s in FEATURES for t in ("l", "m", "h")]
M = len(LABELS)

def cuts(v, method):
    if method == "tercile":
        return np.quantile(v, [1/3, 2/3])
    step = (v.max() - v.min()) / 3
    return np.array([v.min() + step, v.min() + 2*step])

def scale(rows, method="tercile"):
    cols = []
    for name, _ in FEATURES:
        v = X[rows, data.feature_names.index(name)]
        a, b = cuts(v, method)
        cols += [v <= a, (v > a) & (v <= b), v > b]
    return np.array(cols).T

def extent(C, B):
    return np.flatnonzero(C[:, list(B)].all(axis=1))

def closure(C, B):
    return frozenset(np.flatnonzero(C[extent(C, B)].all(axis=0)).tolist())

SUBSETS = [frozenset(s) for k in range(M+1) for s in combinations(range(M), k)]

def intents(C):
    return [B for B in SUBSETS if closure(C, B) == B]

def canonical_basis(C):
    basis, pseudo = [], []
    for P in SUBSETS:                      # ordered by size
        cl = closure(C, P)
        if cl != P and all(c <= P for Q, c in pseudo if Q < P):
            pseudo.append((P, cl))
            basis.append((P, cl - P))
    return basis

def follows(basis, start):
    S = set(start)
    changed = True
    while changed:
        changed = False
        for P, Q in basis:
            if P <= S and not Q <= S:
                S |= Q
                changed = True
    return frozenset(S)

def ids(*names):
    return [LABELS.index(s) for s in names]

def name(B):
    return ",".join(LABELS[j] for j in sorted(B))

def classes(rows):
    return np.bincount(y[rows], minlength=3).tolist()

RULES = [(("Al", "Cl"), "Fm"), (("Ah", "Ph"), "Fh"), (("Fh", "Ph"), "Ah"),
         (("Ch", "Fl"), "Pm"), (("Cl", "Pl"), "Al"), (("Al", "Fm"), "Cl")]
PROFILES = [("Ah", "Fh", "Ph"), ("Al", "Cl"), ("Fl", "Ch")]

def main():
    everyone = np.arange(n)
    for name_, _ in FEATURES:
        v = X[:, data.feature_names.index(name_)]
        print(name_, "min", v.min(), "max", v.max(),
              "tercile", cuts(v, "tercile").round(3),
              "width", cuts(v, "width").round(3))
    for i in (0, 59, 130):
        print("wine", i+1, "class", y[i]+1,
              [X[i, data.feature_names.index(f)] for f, _ in FEATURES],
              name(np.flatnonzero(scale(everyone)[i])))
    for method in ("tercile", "width"):
        C = scale(everyone, method)
        I = intents(C)
        print("\n==", method, "concepts", len(I),
              "distinct rows", len({tuple(r) for r in C}),
              "attribute counts", C.sum(axis=0).tolist())
        for s in (0.05, 0.10, 0.20):
            print("support >=", s, sum(len(extent(C, B)) >= s*n for B in I))
        basis = canonical_basis(C)
        assert all(follows(basis, B) == closure(C, B) for B in SUBSETS)
        used = [(P, Q) for P, Q in basis if len(extent(C, P))]
        print("basis", len(basis), "with non-empty support", len(used))
        for P, Q in sorted(used, key=lambda r: -len(extent(C, r[0])))[:10]:
            print("  ", name(P), "->", name(Q), len(extent(C, P)),
                  classes(extent(C, P)))
        for pre, post in RULES:
            e = extent(C, ids(*pre)); f = extent(C, ids(*pre, post))
            print("rule", pre, post, len(f), "/", len(e), round(len(f)/len(e), 3))
        for p in PROFILES:
            e = extent(C, ids(*p))
            print("profile", p, len(e), classes(e),
                  "closure", name(closure(C, ids(*p))))
    C = scale(everyone)
    print("\niceberg 20%")
    for B in sorted(intents(C), key=lambda B: (len(B), -len(extent(C, B)))):
        e = extent(C, B)
        if len(e) >= 0.2*n:
            print(" ", name(B), len(e), classes(e))

    print("\nbootstrap (2000 resamples, terciles recomputed)")
    rng = np.random.default_rng(2026)
    conf = {r: [] for r in RULES}; counts = []
    for t in range(2000):
        C = scale(rng.integers(0, n, n))
        for pre, post in RULES:
            e = extent(C, ids(*pre))
            conf[(pre, post)].append(len(extent(C, ids(*pre, post)))/len(e))
        if t < 200:
            counts.append(len(intents(C)))
    for r, v in conf.items():
        print(r, np.percentile(v, [2.5, 50, 97.5]).round(3),
              "exact in", round(np.mean(np.array(v) == 1), 3))
    print("concept counts (first 200)", np.percentile(counts, [2.5, 50, 97.5]))

    print("\ngraded scaling (one-sided concepts)")
    for h in (0.0, 0.05, 0.10):
        cols = []
        for f, _ in FEATURES:
            v = X[:, data.feature_names.index(f)]
            up = []
            for q in (1/3, 2/3):
                if h == 0:
                    up.append((v > np.quantile(v, q)).astype(float))
                else:
                    a, b = np.quantile(v, [q-h, q+h])
                    up.append(np.clip((v-a)/(b-a), 0, 1))
            cols += [1-up[0], up[0]-up[1], up[1]]
        D = np.array(cols).T
        found = set()
        for B in SUBSETS:
            A = D[:, list(B)].min(axis=1, initial=1.0)
            found.add(frozenset(np.flatnonzero((D >= A[:, None]).all(axis=0)).tolist()))
        partial = int(((D > 0) & (D < 1)).any(axis=1).sum())
        print("h", h, "concepts", len(found), "wines with a partial degree", partial)
        for p in PROFILES:
            A = D[:, ids(*p)].min(axis=1)
            share = [round(float(A[y == k].sum()), 2) for k in range(3)]
            print("  ", p, "sigma-count", round(float(A.sum()), 2), share,
                  "non-zero", int((A > 0).sum()), "full", int((A == 1).sum()))

if __name__ == "__main__":
    main()
