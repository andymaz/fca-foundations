"""
P^G-DALE: parallel enumeration (counting) of Goedel fuzzy concepts in rank space.
Implements Algorithm 1 and Section 5 of the Goedel fuzzy concepts chapter (v3).

Chapter / Paper procedure        Function in this file
-------------------------------  ----------------------------------------------
Parallel execution               FuzzyDALE.execute
  root children generation       _gtce_root_children_{s,b}
  parallel loop over subtrees    gtce_parallel_subtree_counts_{s,b}
Explore                          _gtce_dfs_count_{s,b}
Prefix / pivot / suffix closure  gtce_step_closure_{s,b}
Extent update (Lemma 2)          gtce_extent_from_prev_{s,b}
Intent coordinate (Lemma 3)      gtce_intent_coord_{s,b}
(full derivations)               gtce_extent_closure_full,
                                 gtce_intent_closure_full_{s,b}

Suffix _s = scalar realisation, _b = bit-sliced realisation.
Attributes and objects are numbered from 0 here (from 1 in the chapter).
Ranks are 0..N, where N is the top truth value.

Flags (for Exercise 7 benchmarks):
  skip_levels=True   : Lemma 4 (level skipping: jump to y'(m_j) + 1)
  stop_on_fail=True  : Lemma 5 (stopping: break out of m_j on prefix failure)
"""

import time
from pathlib import Path

import numpy as np
from numba import njit, prange, set_parallel_chunksize

from context.table import Context


WORD = 64

# Step closure return codes
STATUS_PREFIX_FAIL = 0   # Prefix test failed (Lemma 5: abandon attribute m)
STATUS_PIVOT_FAIL = 1    # Prefix passed, but pivot > lvl (only when skip_levels=False)
STATUS_ACCEPT = 2        # Canonical step accepted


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
def gtce_step_closure_s(X, R_T, M_size, N, Y_curr, m_idx, lvl, skip_levels):
    """
    Compute y' = X^up from left to right and apply prefix/pivot tests.
    Returns (status, Y_star, next_lvl).
    """
    Y_star = np.empty(M_size, dtype=np.int64)

    # 1. Prefix test (left to right; abort immediately on first mismatch)
    for j in range(m_idx):
        v = gtce_intent_coord_s(X, R_T, j, N)
        if v != Y_curr[j]:
            return STATUS_PREFIX_FAIL, Y_star, N + 1
        Y_star[j] = v

    # 2. Pivot coordinate at m_idx
    v_m = gtce_intent_coord_s(X, R_T, m_idx, N)
    Y_star[m_idx] = v_m

    if not skip_levels and v_m != lvl:
        return STATUS_PIVOT_FAIL, Y_star, lvl + 1

    # 3. Suffix coordinates (only needed when the step is accepted)
    for j in range(m_idx + 1, M_size):
        Y_star[j] = gtce_intent_coord_s(X, R_T, j, N)

    return STATUS_ACCEPT, Y_star, v_m + 1


@njit(nogil=True)
def _gtce_dfs_count_s(k, X_curr, Y_curr, R_T, M_size, N,
                      skip_levels, stop_on_fail, max_concepts, curr_total):
    """Explore: count the canonical descendants of (X_curr, Y_curr)."""
    count = 0
    for m in range(k, M_size):
        lvl = Y_curr[m] + 1
        while lvl <= N:
            if curr_total + count >= max_concepts:
                return count
            X_cand = gtce_extent_from_prev_s(X_curr, m, lvl, R_T, N)
            status, Y_star, next_lvl = gtce_step_closure_s(
                X_cand, R_T, M_size, N, Y_curr, m, lvl, skip_levels
            )
            if status == STATUS_ACCEPT:
                count += 1
                count += _gtce_dfs_count_s(
                    m + 1, X_cand, Y_star, R_T, M_size, N,
                    skip_levels, stop_on_fail, max_concepts, curr_total + count
                )
                lvl = next_lvl
            elif status == STATUS_PREFIX_FAIL and stop_on_fail:
                break                            # Lemma 5: higher levels fail too
            elif skip_levels:
                # Lemma 4 holds after a failed prefix test too
                lvl = gtce_intent_coord_s(X_cand, R_T, m, N) + 1
            else:
                lvl += 1
    return count


@njit
def _gtce_root_children_s(X_0, Y_0, R_T, M_size, N, skip_levels, stop_on_fail):
    """Generate accepted children of the root sequentially (Section 5)."""
    max_children = M_size * N
    child_X = np.empty((max_children, X_0.shape[0]), dtype=np.int64)
    child_Y = np.empty((max_children, M_size), dtype=np.int64)
    child_s = np.empty(max_children, dtype=np.int64)
    n_children = 0

    for m in range(M_size):
        lvl = Y_0[m] + 1
        while lvl <= N:
            X_cand = gtce_extent_from_prev_s(X_0, m, lvl, R_T, N)
            status, Y_star, next_lvl = gtce_step_closure_s(
                X_cand, R_T, M_size, N, Y_0, m, lvl, skip_levels
            )
            if status == STATUS_ACCEPT:
                child_X[n_children] = X_cand
                child_Y[n_children] = Y_star
                child_s[n_children] = m + 1
                n_children += 1
                lvl = next_lvl
            elif status == STATUS_PREFIX_FAIL and stop_on_fail:
                break
            elif skip_levels:
                # Lemma 4 holds after a failed prefix test too
                lvl = gtce_intent_coord_s(X_cand, R_T, m, N) + 1
            else:
                lvl += 1

    return child_X[:n_children], child_Y[:n_children], child_s[:n_children]


@njit(parallel=True, nogil=True)
def gtce_parallel_subtree_counts_s(child_X, child_Y, child_s, R_T, M_size, N,
                                     skip_levels, stop_on_fail, max_concepts):
    """Explore each root child's subtree in parallel with no shared mutable state."""
    n_tasks = child_s.shape[0]
    task_counts = np.zeros(n_tasks, dtype=np.int64)
    for idx in prange(n_tasks):
        sub = _gtce_dfs_count_s(
            child_s[idx], child_X[idx], child_Y[idx], R_T, M_size, N,
            skip_levels, stop_on_fail, max_concepts, 1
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
    """Derivation (Lemma 3): form D_j = {g : x_g > R[g, j]}, count layers containing D_j."""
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
    """ExtentUpdate (Lemma 2): X_new^(k) = X_prev^(k) AND B_m^(min(k, lvl))."""
    X_new = np.empty_like(X_prev)
    for k in range(N):
        b = min(k + 1, lvl) - 1
        for w in range(X_prev.shape[1]):
            X_new[k, w] = X_prev[k, w] & B[m, b, w]
    return X_new


@njit
def gtce_step_closure_b(X, B, M_size, N, Y_curr, m_idx, lvl, skip_levels):
    """Bit-sliced equivalent of gtce_step_closure_s."""
    Y_star = np.empty(M_size, dtype=np.int64)

    for j in range(m_idx):
        v = gtce_intent_coord_b(X, B, j, N)
        if v != Y_curr[j]:
            return STATUS_PREFIX_FAIL, Y_star, N + 1
        Y_star[j] = v

    v_m = gtce_intent_coord_b(X, B, m_idx, N)
    Y_star[m_idx] = v_m

    if not skip_levels and v_m != lvl:
        return STATUS_PIVOT_FAIL, Y_star, lvl + 1

    for j in range(m_idx + 1, M_size):
        Y_star[j] = gtce_intent_coord_b(X, B, j, N)

    return STATUS_ACCEPT, Y_star, v_m + 1


@njit(nogil=True)
def _gtce_dfs_count_b(k, X_curr, Y_curr, B, M_size, N,
                      skip_levels, stop_on_fail, max_concepts, curr_total):
    count = 0
    for m in range(k, M_size):
        lvl = Y_curr[m] + 1
        while lvl <= N:
            if curr_total + count >= max_concepts:
                return count
            X_cand = gtce_extent_from_prev_b(X_curr, m, lvl, B, N)
            status, Y_star, next_lvl = gtce_step_closure_b(
                X_cand, B, M_size, N, Y_curr, m, lvl, skip_levels
            )
            if status == STATUS_ACCEPT:
                count += 1
                count += _gtce_dfs_count_b(
                    m + 1, X_cand, Y_star, B, M_size, N,
                    skip_levels, stop_on_fail, max_concepts, curr_total + count
                )
                lvl = next_lvl
            elif status == STATUS_PREFIX_FAIL and stop_on_fail:
                break
            elif skip_levels:
                # Lemma 4 holds after a failed prefix test too
                lvl = gtce_intent_coord_b(X_cand, B, m, N) + 1
            else:
                lvl += 1
    return count


@njit
def _gtce_root_children_b(X_0, Y_0, B, M_size, N, skip_levels, stop_on_fail):
    """Generate accepted children of the root sequentially (Section 5)."""
    max_children = M_size * N
    child_X = np.empty((max_children, N, X_0.shape[1]), dtype=np.uint64)
    child_Y = np.empty((max_children, M_size), dtype=np.int64)
    child_s = np.empty(max_children, dtype=np.int64)
    n_children = 0

    for m in range(M_size):
        lvl = Y_0[m] + 1
        while lvl <= N:
            X_cand = gtce_extent_from_prev_b(X_0, m, lvl, B, N)
            status, Y_star, next_lvl = gtce_step_closure_b(
                X_cand, B, M_size, N, Y_0, m, lvl, skip_levels
            )
            if status == STATUS_ACCEPT:
                child_X[n_children] = X_cand
                child_Y[n_children] = Y_star
                child_s[n_children] = m + 1
                n_children += 1
                lvl = next_lvl
            elif status == STATUS_PREFIX_FAIL and stop_on_fail:
                break
            elif skip_levels:
                # Lemma 4 holds after a failed prefix test too
                lvl = gtce_intent_coord_b(X_cand, B, m, N) + 1
            else:
                lvl += 1

    return child_X[:n_children], child_Y[:n_children], child_s[:n_children]


@njit(parallel=True, nogil=True)
def gtce_parallel_subtree_counts_b(child_X, child_Y, child_s, B, M_size, N,
                                     skip_levels, stop_on_fail, max_concepts):
    n_tasks = child_s.shape[0]
    task_counts = np.zeros(n_tasks, dtype=np.int64)
    for idx in prange(n_tasks):
        sub = _gtce_dfs_count_b(
            child_s[idx], child_X[idx], child_Y[idx], B, M_size, N,
            skip_levels, stop_on_fail, max_concepts, 1
        )
        task_counts[idx] = 1 + sub
    return task_counts


# ----------------------------------------------------------------------------
# Driver
# ----------------------------------------------------------------------------
class FuzzyDALE:
    """
    Counts the Goedel fuzzy concepts of a context.

    realisation  : "S" (scalar ranks) or "B" (bit-sliced)
    skip_levels  : enable Lemma 4 (jump to y'(m_j) + 1)
    stop_on_fail : enable Lemma 5 (break out of m_j when prefix test fails)
    max_concepts : limits the returned count. Each parallel task applies the
                   limit separately, so it does not bound the total work.

    Levels are compared exactly: two input values that differ in any floating-
    point digit are distinct levels.
    """

    def __init__(self, context: Context, realisation: str = "S",
                 skip_levels: bool = True, stop_on_fail: bool = True,
                 max_concepts: int = 1000000):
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
        self.stop_on_fail = bool(stop_on_fail)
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
        """Return min(number of concepts, max_concepts)."""
        N, M = self.N, self.M_size

        # x_0 = (N, ..., N), which is the closure of the zero intent
        x0 = gtce_extent_closure_full(
            np.zeros(M, dtype=np.int64), self.R, self.G_size, M, N
        )
        if self.realisation == "S":
            X_0 = x0
            Y_0 = gtce_intent_closure_full_s(X_0, self.data, M, N)
            child_X, child_Y, child_s = _gtce_root_children_s(
                X_0, Y_0, self.data, M, N, self.skip_levels, self.stop_on_fail
            )
            kernel = gtce_parallel_subtree_counts_s
        else:
            full = self._pack(np.ones(self.G_size, dtype=bool))
            X_0 = np.ascontiguousarray(np.tile(full, (N, 1)))
            Y_0 = gtce_intent_closure_full_b(X_0, self.data, M, N)
            child_X, child_Y, child_s = _gtce_root_children_b(
                X_0, Y_0, self.data, M, N, self.skip_levels, self.stop_on_fail
            )
            kernel = gtce_parallel_subtree_counts_b

        if child_s.shape[0] == 0:
            return 1

        # Numba's default scheduling is static. Request chunks of one task so
        # that uneven subtrees are balanced dynamically.
        old_chunk = set_parallel_chunksize(1)
        try:
            task_counts = kernel(
                child_X, child_Y, child_s, self.data, M, N,
                self.skip_levels, self.stop_on_fail, self.max_concepts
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

    configs = [
        (False, False),  # naive level-by-level
        (True, False),   # skipping only (Lemma 4)
        (True, True),    # skipping + stopping (Algorithm 1)
    ]
    for realisation in ("S", "B"):
        for skip, stop in configs:
            algo = FuzzyDALE(
                c, realisation=realisation, skip_levels=skip, stop_on_fail=stop
            )
            algo.execute()                       # JIT warm-up, not timed
            start = time.perf_counter()
            count = algo.execute()
            elapsed = time.perf_counter() - start
            print(f"Realisation {realisation}, skip={skip}, stop={stop}: "
                  f"{count} concepts in {elapsed:.6f} s (N={algo.N})")
