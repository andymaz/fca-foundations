from collections import deque
import math
from pathlib import Path

from context.table import Context
from util.concept import Concept
from util.element import Element
from util.fuzzyOps import FuzzyOp
from util.lukasiewicz import Lukasiewicz
# from util.godel import Util as Godel  # Alternative residuated logic


class BitParallelFuzzyLindig:
    """
    Bit-parallel Fuzzy Lindig algorithm for a finite chain of truth degrees.

    Uses k-bit unary (thermometer) blocks per element with MSB-first attribute
    layout. Discovers lower neighbours from the top concept by raising one
    intent degree by a single bit shift and taking the lookup-table closure.
    """

    EPSILON = 1e-9

    def __init__(self, logic_util, L):
        self.u = logic_util
        self.fs = FuzzyOp(logic_util)
        self.obj = logic_util.obj
        self.attrib = logic_util.attrib
        self.L = sorted(set(float(v) for v in L))

        if not self.L:
            raise ValueError("The truth-degree lattice L cannot be empty.")
        if not math.isclose(self.L[0], 0.0, abs_tol=self.EPSILON) or not math.isclose(
            self.L[-1], 1.0, abs_tol=self.EPSILON
        ):
            raise ValueError("L should contain both 0 and 1.")

        self.k = len(self.L) - 1
        self.n_obj = len(self.obj)
        self.n_attr = len(self.attrib)

        self.concepts = []
        self.edges = []

        self._init_masks()
        self._build_lookup_tables()

    def _init_masks(self):
        """Initialise block and unit bitmasks for MSB-first indexing."""
        block_ones = (1 << self.k) - 1
        self.F = [0] * self.n_attr  # Block mask for attribute j
        self.U = [0] * self.n_attr  # LSB mask within block j

        for j in range(self.n_attr):
            shift = (self.n_attr - 1 - j) * self.k
            self.F[j] = block_ones << shift
            self.U[j] = 1 << shift

        self.full_attr_mask = (1 << (self.n_attr * self.k)) - 1

    def _degree_to_idx(self, val):
        for r, deg in enumerate(self.L):
            if math.isclose(val, deg, rel_tol=0.0, abs_tol=self.EPSILON):
                return r
        raise ValueError(f"Degree {val} not found in chain L.")

    def _encode(self, fuzzy_set, names):
        """Encode a collection of Element objects into a unary bit-vector."""
        bits = 0
        for name in names:
            r = self._degree_to_idx(self.fs.find_mu(name, fuzzy_set))
            bits = (bits << self.k) | ((1 << r) - 1)
        return bits

    def _decode(self, bits, names):
        """Decode a unary bit-vector back into a list of Element objects."""
        res = []
        block_ones = (1 << self.k) - 1
        n = len(names)
        for i, name in enumerate(names):
            shift = (n - 1 - i) * self.k
            r = ((bits >> shift) & block_ones).bit_count()
            res.append(Element(name, self.L[r]))
        return res

    def _get_degree_idx(self, bits, j):
        """Extract degree index r in {0, ..., k} for attribute j."""
        shift = (self.n_attr - 1 - j) * self.k
        block_ones = (1 << self.k) - 1
        return ((bits >> shift) & block_ones).bit_count()

    def _build_lookup_tables(self):
        """Precompute col[j][r] and row[i][r] bitmasks for fast derivations."""
        self.col = [[0] * (self.k + 1) for _ in range(self.n_attr)]
        for j in range(self.n_attr):
            for r, deg in enumerate(self.L):
                down_set = self.u.down_arrow_fuzzy_singleton(j, deg)
                self.col[j][r] = self._encode(down_set, self.obj)

        self.row = [[0] * (self.k + 1) for _ in range(self.n_obj)]
        for i, obj_name in enumerate(self.obj):
            for r, deg in enumerate(self.L):
                singleton = [Element(obj_name, deg)] if deg > 0 else []
                up_set = self.u.up_arrow(singleton)
                self.row[i][r] = self._encode(up_set, self.attrib)

    def _up_arrow_bits(self, extent_bits):
        """Compute A^uparrow via bitwise intersection of precomputed row masks."""
        if self.n_obj == 0:
            return self.full_attr_mask
        res = self.full_attr_mask
        block_ones = (1 << self.k) - 1
        for i in range(self.n_obj):
            shift = (self.n_obj - 1 - i) * self.k
            r = ((extent_bits >> shift) & block_ones).bit_count()
            res &= self.row[i][r]
        return res

    def _raise_degree(self, intent_bits, j):
        """Compute B^{+j} by shifting the unary block for attribute j left by one."""
        raised = (((intent_bits & self.F[j]) << 1) | self.U[j]) & self.F[j]
        return intent_bits | raised

    def gen(self, extent_bits, intent_bits, j):
        """
        Gen(B, j): raise B(y_j) by one unary bit and close via lookup tables.
        Returns the closed bit-vector pair (extent_bits, intent_bits).
        """
        E = self._raise_degree(intent_bits, j)
        r_new = self._get_degree_idx(E, j)
        C = extent_bits & self.col[j][r_new]
        D = self._up_arrow_bits(C)
        return C, D

    def lower_neighbours(self, extent_bits, intent_bits):
        """
        Return lower-neighbour bit-vector pairs (C, D) using the R-set
        duplicate-prevention test from the fuzzy Lindig algorithm.
        """
        neighbours = []
        R = {
            j for j in range(self.n_attr)
            if self._get_degree_idx(intent_bits, j) < self.k
        }

        for j in range(self.n_attr):
            if self._get_degree_idx(intent_bits, j) >= self.k:
                continue

            C, D = self.gen(extent_bits, intent_bits, j)

            # Bits flipped from 0 to 1 identify all attributes whose degree rose.
            diff = D & ~intent_bits
            other_increased = any(
                h != j and (diff & self.F[h]) != 0 for h in R
            )

            if other_increased:
                R.discard(j)
            else:
                if all(existing_D != D for _, existing_D in neighbours):
                    neighbours.append((C, D))

        return neighbours

    def _bits_to_concept(self, extent_bits, intent_bits):
        return Concept(
            self._decode(extent_bits, self.obj),
            self._decode(intent_bits, self.attrib),
        )

    def generate(self):
        """Generate all concepts and cover links from the top concept."""
        self.concepts = []
        self.edges = []

        top = self.u.top()
        top_ext = self._encode(top.extent, self.obj)
        top_int = self._encode(top.intent, self.attrib)

        top_concept = self._bits_to_concept(top_ext, top_int)
        queue = deque([(top_ext, top_int, top_concept)])
        seen = {top_int}
        seen_edges = set()
        self.concepts.append(top_concept)

        while queue:
            upper_ext, upper_int, upper_concept = queue.popleft()

            for lower_ext, lower_int in self.lower_neighbours(upper_ext, upper_int):
                if lower_int not in seen:
                    seen.add(lower_int)
                    lower_concept = self._bits_to_concept(lower_ext, lower_int)
                    self.concepts.append(lower_concept)
                    queue.append((lower_ext, lower_int, lower_concept))
                else:
                    # Reuse already decoded Concept instance for consistent edge objects
                    lower_concept = next(
                        c for c in self.concepts
                        if self._encode(c.intent, self.attrib) == lower_int
                    )

                edge_key = (lower_int, upper_int)
                if edge_key not in seen_edges:
                    seen_edges.add(edge_key)
                    self.edges.append((lower_concept, upper_concept))

        return self.concepts, self.edges

    def get_concepts(self):
        return self.concepts

    def get_edges(self):
        return self.edges


if __name__ == "__main__":
    project_csv = Path(__file__).resolve().parents[2] / "io" / "bel.csv"
    local_csv = Path(__file__).resolve().parent / "bel.csv"
    csv_path = project_csv if project_csv.exists() else local_csv

    ctx = Context(csv_path)
    logic = Lukasiewicz(ctx)
    L = [0.0, 0.5, 1.0]

    lindig = BitParallelFuzzyLindig(logic, L)
    concepts, edges = lindig.generate()

    print("Concepts:")
    for i, concept in enumerate(concepts):
        print(f"{i:2}) {concept.str()}")

    print(f"\nTotal concepts: {len(concepts)}")
    print(f"Total cover links: {len(edges)}")
    print("\nLinks (lower -> upper):")
    for lower, upper in edges:
        print(f"{lower.str()} -> {upper.str()}")
