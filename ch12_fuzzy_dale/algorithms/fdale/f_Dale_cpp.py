"""
Parallel enumeration (counting) of Goedel fuzzy concepts: C++/OpenMP kernels.

Degrees are replaced by ranks 0..N. The search itself is in fuzzy_dale_cpp.cpp:
the children of the root are generated first, then each subtree is one task.
"""

import time
from pathlib import Path

import numpy as np

from context.table import Context

import fuzzy_dale_cpp  # noqa: F401  # type: ignore


WORD = 64


class FuzzyDALE:
    """
    Counts the Goedel fuzzy concepts of a context.

    realisation  : "S" (scalar ranks) or "B" (bit-sliced)
    skip_levels  : resume at level y'(m_j) + 1
    stop_on_fail : abandon m_j once the prefix test fails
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

        # Root: the extent is constantly N, so the intent is the column minima
        Y_0 = self.R.min(axis=0)
        if self.realisation == "S":
            X_0 = np.full(self.G_size, N, dtype=np.int64)
            kernel = fuzzy_dale_cpp.parallel_counts_s
        else:
            X_0 = np.tile(self._pack(np.ones(self.G_size, dtype=bool)), (N, 1))
            kernel = fuzzy_dale_cpp.parallel_counts_b

        task_counts = kernel(
            X_0, Y_0, self.data, M, N,
            self.skip_levels, self.stop_on_fail, self.max_concepts
        )
        return min(1 + int(task_counts.sum()), self.max_concepts)


if __name__ == "__main__":
    # Path relative to this file, independent of the working directory
    data_file = Path(__file__).resolve().parents[2] / "data" / "test.csv"
    if not data_file.is_file():
        raise FileNotFoundError(f"Data file not found: {data_file}")
    c = Context(str(data_file))

    configs = [
        (False, False),  # every level
        (True, False),   # skipping only
        (True, True),    # skipping and stopping
    ]
    for realisation in ("S", "B"):
        for skip, stop in configs:
            algo = FuzzyDALE(
                c, realisation=realisation, skip_levels=skip, stop_on_fail=stop
            )
            algo.execute()                       # warm-up, not timed
            start = time.perf_counter()
            count = algo.execute()
            elapsed = time.perf_counter() - start
            print(f"Realisation {realisation}, skip={skip}, stop={stop}: "
                  f"{count} concepts in {elapsed:.6f} s (N={algo.N})")
