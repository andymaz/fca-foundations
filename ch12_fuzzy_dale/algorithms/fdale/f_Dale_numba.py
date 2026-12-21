"""
P^G-DALE: parallel enumeration (counting) of Goedel fuzzy concepts in rank space.
Implements Algorithms 1-3 of fuzzyDale_v2.tex.

Paper procedure                  Function in this file
-------------------------------  ----------------------------------------------
ParallelDALE                     FuzzyDALE.execute
  parallel loop over root seeds  gtce_parallel_decoupled_counts_{s,b}
Explore                          _gtce_dfs_count_{s,b}
CanonicalIntent                  gtce_decoupled_intent_and_check_{s,b}
ExtentUpdate                     gtce_extent_from_prev_{s,b}
IntentCoord                      gtce_intent_coord_{s,b}
(full derivations)               gtce_extent_closure_full,
                                 gtce_intent_closure_full_{s,b}

Suffix _s = scalar realisation, _b = bit-sliced realisation.
Attributes and objects are numbered from 0 here (from 1 in the paper).
Ranks are 0..N, where N is the top truth value.

skip_levels=False follows Algorithm 1 as written.
skip_levels=True is the level-skipping variant, which is NOT yet in the paper:
compute the pivot v first; all levels l..v give the same extent, so only v
is tested and the loop continues at v + 1.
"""

import time
from pathlib import Path

import numpy as np
from numba import njit, prange, set_parallel_chunksize

from context.table import Context



WORD = 64


# ----------------------------------------------------------------------------
# Shared helpers (rank space; all comparisons are exact integer comparisons)
# ----------------------------------------------------------------------------
@njit(inline="always")
def godel_arrow(a, b, top):
    """Goedel residuum on the rank chain {0, ..., top}."""
    return top if a <= b else b


@njit
def gtce_extent_closure_full(Y, R, G_size, M_size, N):
    """Down operator: X[g] = min over m of (Y[m] -> R[g, m])."""
    X = np.empty(G_size, dtype=np.int64)
    for g in range(G_size):
        min_val = N
        for m in range(M_size):
            val = godel_arrow(Y[m], R[g, m], N)
            if val < min_val:
                min_val = val
        X[g] = min_val
    return X


# ----------------------------------------------------------------------------
# Realisation S: scalar rank space. R_T is the |M| x |G| rank matrix.
# ----------------------------------------------------------------------------
@njit
def gtce_intent_coord_s(X, R_T, j, N):
    """IntentCoord_S: min of R_T[j, g] over all g with X[g] > R_T[j, g]."""
    v = N
    for g in range(X.shape[0]):
        r = R_T[j, g]
        if X[g] > r and r < v:
            v = r
    return v


@njit
def gtce_intent_closure_full_s(X, R_T, M_size, N):
    Y = np.empty(M_size, dtype=np.int64)
    for j in range(M_size):
        Y[j] = gtce_intent_coord_s(X, R_T, j, N)
    return Y


@njit
def gtce_extent_from_prev_s(X_prev, m, lvl, R_T, N):
    """ExtentUpdate_S: X_new[g] = min(X_prev[g], lvl -> R[g, m])."""
    X_new = np.empty(X_prev.shape[0], dtype=np.int64)
    for g in range(X_prev.shape[0]):
        X_new[g] = min(X_prev[g], godel_arrow(lvl, R_T[m, g], N))
    return X_new


@njit
def gtce_decoupled_intent_and_check_s(X, R_T, M_size, N, Y_curr, m_idx, lvl, pivot):
    """
    CanonicalIntent_S. Pass pivot = -1 if the pivot has not been computed yet;
    the stages then run in the paper's order (prefix, pivot, suffix).
    Y_star is complete only when the first return value is True.
    """
    Y_star = np.empty(M_size, dtype=np.int64)

    for j in range(m_idx):                       # Stage 1: prefix
        v = gtce_intent_coord_s(X, R_T, j, N)
        if v != Y_curr[j]:
            return False, Y_star
        Y_star[j] = v

    if pivot < 0:                                # Stage 2: pivot
        pivot = gtce_intent_coord_s(X, R_T, m_idx, N)
    if pivot != lvl:
        return False, Y_star
    Y_star[m_idx] = pivot

    for j in range(m_idx + 1, M_size):           # Stage 3: suffix
        Y_star[j] = gtce_intent_coord_s(X, R_T, j, N)
    return True, Y_star


@njit(nogil=True)
def _gtce_dfs_count_s(k, X_curr, Y_curr, R_T, M_size, N, skip, max_concepts, curr_total):
    """Explore: count the canonical descendants of (X_curr, Y_curr)."""
    count = 0
    for m in range(k, M_size):
        lvl = Y_curr[m] + 1
        while lvl <= N:
            if curr_total + count >= max_concepts:
                return count
            X_cand = gtce_extent_from_prev_s(X_curr, m, lvl, R_T, N)
            test_lvl = lvl
            pivot = -1
            if skip:
                pivot = gtce_intent_coord_s(X_cand, R_T, m, N)
                test_lvl = pivot                 # pivot >= lvl by closure
            ok, Y_star = gtce_decoupled_intent_and_check_s(
                X_cand, R_T, M_size, N, Y_curr, m, test_lvl, pivot
            )
            if ok:
                count += 1
                count += _gtce_dfs_count_s(
                    m + 1, X_cand, Y_star, R_T, M_size, N, skip,
                    max_concepts, curr_total + count
                )
            lvl = test_lvl + 1
    return count


@njit(parallel=True, nogil=True)
def gtce_parallel_decoupled_counts_s(X_0, Y_0, seed_m, seed_l, R_T, M_size, N, skip, max_concepts):
    """One parallel task per root seed; each task writes only its own counter."""
    task_counts = np.zeros(seed_m.shape[0], dtype=np.int64)
    for idx in prange(seed_m.shape[0]):
        m = seed_m[idx]
        lvl = seed_l[idx]
        X_cand = gtce_extent_from_prev_s(X_0, m, lvl, R_T, N)
        ok, Y_star = gtce_decoupled_intent_and_check_s(
            X_cand, R_T, M_size, N, Y_0, m, lvl, -1
        )
        if ok:
            sub = _gtce_dfs_count_s(
                m + 1, X_cand, Y_star, R_T, M_size, N, skip, max_concepts, 1
            )
            task_counts[idx] = 1 + sub
    return task_counts


# ----------------------------------------------------------------------------
# Realisation B: bit-sliced.
#   B[j, k, :] = bitset {g : R[g, j] >= k + 1}
#   X[k, :]    = bitset {g : x_g   >= k + 1}
# ----------------------------------------------------------------------------
@njit
def gtce_intent_coord_b(X, B, j, N):
    """IntentCoord_B: form D = {g : x_g > R[g, j]}, then count layers containing D."""
    n_words = X.shape[1]
    D = np.zeros(n_words, dtype=np.uint64)
    for k in range(N):
        for w in range(n_words):
            D[w] |= X[k, w] & ~B[j, k, w]
    v = 0
    for k in range(N):
        for w in range(n_words):
            if D[w] & ~B[j, k, w]:
                return v                         # monotone: later layers fail too
        v += 1
    return v


@njit
def gtce_intent_closure_full_b(X, B, M_size, N):
    Y = np.empty(M_size, dtype=np.int64)
    for j in range(M_size):
        Y[j] = gtce_intent_coord_b(X, B, j, N)
    return Y


@njit
def gtce_extent_from_prev_b(X_prev, m, lvl, B, N):
    """ExtentUpdate_B: X_new^(k) = X_prev^(k) AND B_m^(min(k, lvl))."""
    X_new = np.empty_like(X_prev)
    for k in range(N):
        b = min(k + 1, lvl) - 1
        for w in range(X_prev.shape[1]):
            X_new[k, w] = X_prev[k, w] & B[m, b, w]
    return X_new


@njit
def gtce_decoupled_intent_and_check_b(X, B, M_size, N, Y_curr, m_idx, lvl, pivot):
    """CanonicalIntent_B (same contract as the scalar version)."""
    Y_star = np.empty(M_size, dtype=np.int64)

    for j in range(m_idx):
        v = gtce_intent_coord_b(X, B, j, N)
        if v != Y_curr[j]:
            return False, Y_star
        Y_star[j] = v

    if pivot < 0:
        pivot = gtce_intent_coord_b(X, B, m_idx, N)
    if pivot != lvl:
        return False, Y_star
    Y_star[m_idx] = pivot

    for j in range(m_idx + 1, M_size):
        Y_star[j] = gtce_intent_coord_b(X, B, j, N)
    return True, Y_star


@njit(nogil=True)
def _gtce_dfs_count_b(k, X_curr, Y_curr, B, M_size, N, skip, max_concepts, curr_total):
    count = 0
    for m in range(k, M_size):
        lvl = Y_curr[m] + 1
        while lvl <= N:
            if curr_total + count >= max_concepts:
                return count
            X_cand = gtce_extent_from_prev_b(X_curr, m, lvl, B, N)
            test_lvl = lvl
            pivot = -1
            if skip:
                pivot = gtce_intent_coord_b(X_cand, B, m, N)
                test_lvl = pivot
            ok, Y_star = gtce_decoupled_intent_and_check_b(
                X_cand, B, M_size, N, Y_curr, m, test_lvl, pivot
            )
            if ok:
                count += 1
                count += _gtce_dfs_count_b(
                    m + 1, X_cand, Y_star, B, M_size, N, skip,
                    max_concepts, curr_total + count
                )
            lvl = test_lvl + 1
    return count


@njit(parallel=True, nogil=True)
def gtce_parallel_decoupled_counts_b(X_0, Y_0, seed_m, seed_l, B, M_size, N, skip, max_concepts):
    task_counts = np.zeros(seed_m.shape[0], dtype=np.int64)
    for idx in prange(seed_m.shape[0]):
        m = seed_m[idx]
        lvl = seed_l[idx]
        X_cand = gtce_extent_from_prev_b(X_0, m, lvl, B, N)
        ok, Y_star = gtce_decoupled_intent_and_check_b(
            X_cand, B, M_size, N, Y_0, m, lvl, -1
        )
        if ok:
            sub = _gtce_dfs_count_b(
                m + 1, X_cand, Y_star, B, M_size, N, skip, max_concepts, 1
            )
            task_counts[idx] = 1 + sub
    return task_counts


# ----------------------------------------------------------------------------
# Driver
# ----------------------------------------------------------------------------
class FuzzyDALE:
    """
    Counts the Goedel fuzzy concepts of a context.

    realisation : "S" (scalar) or "B" (bit-sliced)
    skip_levels : use the level-skipping variant inside each subtree. The root
                  tasks are the same as in Algorithm 1.
    max_concepts: limits the returned count. Each parallel task applies the
                  limit separately, so it does not bound the total work.

    Levels are compared exactly: two input values that differ in any floating-
    point digit are distinct levels.
    """

    def __init__(self, context: Context, realisation: str = "S",
                 skip_levels: bool = False, max_concepts: int = 1000000):
        self.G_size = len(context.obj)
        self.M_size = len(context.attrib)
        values = np.asarray(context.values, dtype=np.float64)

        if realisation not in ("S", "B"):
            raise ValueError('realisation must be "S" or "B"')
        if max_concepts < 1:
            raise ValueError("max_concepts must be at least 1")
        if self.G_size < 1 or self.M_size < 1 or values.shape != (self.G_size, self.M_size):
            raise ValueError("context.values must be a non-empty |G| x |M| matrix")
        if not np.all((values >= 0.0) & (values <= 1.0)):
            raise ValueError("all membership degrees must lie in [0, 1]")

        self.realisation = realisation
        self.skip_levels = bool(skip_levels)
        self.max_concepts = max_concepts

        # Lambda = {0, 1} union im(I), and the rank matrix R
        self.levels = np.unique(np.concatenate(([0.0, 1.0], values.ravel())))
        self.N = len(self.levels) - 1
        self.R = np.ascontiguousarray(np.searchsorted(self.levels, values), dtype=np.int64)

        if realisation == "S":
            self.data = np.ascontiguousarray(self.R.T)
        else:
            self.data = self._build_slices()

    def _pack(self, mask):
        """Pack a Boolean vector over G into 64-bit words (unused bits are 0)."""
        words = np.zeros((self.G_size + WORD - 1) // WORD, dtype=np.uint64)
        for g in np.flatnonzero(mask):
            words[g // WORD] |= np.uint64(1) << np.uint64(g % WORD)
        return words

    def _build_slices(self):
        n_words = (self.G_size + WORD - 1) // WORD
        B = np.zeros((self.M_size, self.N, n_words), dtype=np.uint64)
        for j in range(self.M_size):
            for k in range(self.N):
                B[j, k] = self._pack(self.R[:, j] >= k + 1)
        return B

    def execute(self):
        """ParallelDALE: return min(number of concepts, max_concepts)."""
        N, M = self.N, self.M_size

        # x_0 = (N, ..., N), which is the closure of the zero intent
        x0 = gtce_extent_closure_full(
            np.zeros(M, dtype=np.int64), self.R, self.G_size, M, N
        )
        if self.realisation == "S":
            X_0 = x0
            Y_0 = gtce_intent_closure_full_s(X_0, self.data, M, N)
        else:
            full = self._pack(np.ones(self.G_size, dtype=bool))
            X_0 = np.ascontiguousarray(np.tile(full, (N, 1)))
            Y_0 = gtce_intent_closure_full_b(X_0, self.data, M, N)

        # Root seeds T = {(m, l) : Y_0[m] < l <= N}
        seeds = [(m, l) for m in range(M) for l in range(int(Y_0[m]) + 1, N + 1)]
        if not seeds:
            return 1
        seed_m = np.array([s[0] for s in seeds], dtype=np.int64)
        seed_l = np.array([s[1] for s in seeds], dtype=np.int64)

        if self.realisation == "S":
            kernel = gtce_parallel_decoupled_counts_s
        else:
            kernel = gtce_parallel_decoupled_counts_b

        # Numba's default scheduling is static. Request chunks of one task so
        # that uneven subtrees are balanced dynamically.
        old_chunk = set_parallel_chunksize(1)
        try:
            task_counts = kernel(
                X_0, Y_0, seed_m, seed_l, self.data, M, N,
                self.skip_levels, self.max_concepts
            )
        finally:
            set_parallel_chunksize(old_chunk)

        return min(1 + int(task_counts.sum()), self.max_concepts)


if __name__ == "__main__":
    # Path relative to this file, independent of the working directory
    data_file = Path(__file__).resolve().parents[2] / "data" / "test.csv"
    if not data_file.is_file():
        raise FileNotFoundError(f"Data file not found: {data_file}")
    c = Context(str(data_file))

    for realisation in ("S", "B"):
        for skip in (False, True):
            algo = FuzzyDALE(c, realisation=realisation, skip_levels=skip)
            algo.execute()                       # JIT warm-up, not timed
            start = time.perf_counter()
            count = algo.execute()
            elapsed = time.perf_counter() - start
            print(f"Realisation {realisation}, skip_levels={skip}: "
                  f"{count} concepts in {elapsed:.6f} s (N={algo.N})")