import math
from pathlib import Path

from context.table import Context
from util.concept import Concept
from util.element import Element
from util.fuzzyOps import FuzzyOp
from util.lukasiewicz import Lukasiewicz
# from util.godel import Util as Godel  # Alternative residuated logic


class BitParallelFuzzyNextClosure:
    r"""
    Bit-parallel Fuzzy NextClosure algorithm over a finite chain L.
    Enumerates all fuzzy formal concepts in graded lectic order using
    k-bit unary (thermometer) blocks per element.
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

        self.count = 1
        self.concepts = []

        self._init_masks()
        self._build_lookup_tables()

    def _init_masks(self):
        """Initialise block, unit, and prefix bitmasks for MSB-first indexing."""
        block_ones = (1 << self.k) - 1
        self.F = [0] * self.n_attr  # Block mask for attribute j
        self.U = [0] * self.n_attr  # LSB mask within block j
        self.P = [0] * self.n_attr  # Prefix mask for attributes 0 .. j-1

        prefix_acc = 0
        for j in range(self.n_attr):
            shift = (self.n_attr - 1 - j) * self.k
            self.F[j] = block_ones << shift
            self.U[j] = 1 << shift
            self.P[j] = prefix_acc
            prefix_acc |= self.F[j]

        self.full_obj_mask = (1 << (self.n_obj * self.k)) - 1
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

    def _down_arrow_bits(self, intent_bits):
        """Compute B^downarrow via bitwise intersection of precomputed column masks."""
        if self.n_attr == 0:
            return self.full_obj_mask
        res = self.full_obj_mask
        block_ones = (1 << self.k) - 1
        for j in range(self.n_attr):
            shift = (self.n_attr - 1 - j) * self.k
            r = ((intent_bits >> shift) & block_ones).bit_count()
            res &= self.col[j][r]
        return res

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

    def _closure_bits(self, intent_bits):
        """Compute the Galois closure (rho(B), B^downarrow) in bit-parallel form."""
        extent_bits = self._down_arrow_bits(intent_bits)
        closed_intent_bits = self._up_arrow_bits(extent_bits)
        return closed_intent_bits, extent_bits

    def _form_zj(self, intent_bits, j):
        """
        Construct Z_j: keep prefix degrees of B before j, raise B(y_j) by one
        step, and zero all attributes after j.
        """
        prefix = intent_bits & self.P[j]
        raised_j = (((intent_bits & self.F[j]) << 1) | self.U[j]) & self.F[j]
        return prefix | raised_j

    def _next_intent_bits(self, intent_bits):
        """Find the lectically next closed fuzzy intent after intent_bits."""
        for j in range(self.n_attr - 1, -1, -1):
            if self._get_degree_idx(intent_bits, j) < self.k:
                z_j = self._form_zj(intent_bits, j)
                candidate_bits, extent_bits = self._closure_bits(z_j)

                # NextClosure test: D & ~B & P_j == 0 (since D >= Z_j, no prefix bit can drop)
                if (candidate_bits & ~intent_bits & self.P[j]) == 0:
                    return candidate_bits, extent_bits

        return None, None

    def get_concepts(self):
        return self.concepts

    def generate(self):
        """Generate all fuzzy concepts starting from rho(0_Y) in lectic order."""
        self.concepts = []
        self.count = 1

        intent_bits, extent_bits = self._closure_bits(0)

        while intent_bits is not None:
            concept = Concept(
                self._decode(extent_bits, self.obj),
                self._decode(intent_bits, self.attrib),
            )
            self.concepts.append(concept)
            print(f"{self.count:2}) {concept.str()}")
            self.count += 1

            if intent_bits == self.full_attr_mask:
                break

            intent_bits, extent_bits = self._next_intent_bits(intent_bits)

        return self.concepts


if __name__ == "__main__":
    csv_path = Path(__file__).resolve().parents[2] / "io" / "bel.csv"
    ctx = Context(csv_path)
    logic = Lukasiewicz(ctx)
    L = [0.0, 0.5, 1.0]

    next_closure = BitParallelFuzzyNextClosure(logic, L)
    next_closure.generate()
