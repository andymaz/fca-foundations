import math
from pathlib import Path
from context.table import Context
from util.concept import Concept
from util.fuzzyOps import FuzzyOp
from util.lukasiewicz import Lukasiewicz
from util.element import Element
# from util.godel import Util as Godel  # Alternative residuated logic


class BitParallelFuzzyCBO:
    """
    Bit-parallel Fuzzy Close-by-One (CbO) over a finite chain L = {l_0 < ... < l_k}.
    Uses k-bit unary (thermometer) blocks per element with MSB-first attribute layout.
    """

    def __init__(self, logic_util, L):
        self.u = logic_util
        self.fs = FuzzyOp(logic_util)
        self.obj = logic_util.obj
        self.attrib = logic_util.attrib
        self.L = sorted(L)
        self.k = len(self.L) - 1
        self.n_obj = len(self.obj)
        self.n_attr = len(self.attrib)

        self.concepts = []
        self.count = 1

        self._init_masks()
        self._build_lookup_tables()

    def _init_masks(self):
        """Initialise block, unit, and prefix bitmasks for attribute indexing."""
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
            if math.isclose(val, deg, abs_tol=1e-9):
                return r
        raise ValueError(f"Degree {val} not found in chain L.")

    def _encode(self, fuzzy_dict, names):
        """Encode a fuzzy set mapping into a unary bit-vector."""
        bits = 0
        for name in names:
            r = self._degree_to_idx(self.fs.find_mu(name, fuzzy_dict))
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

    def get_concepts(self):
        return self.concepts

    def generate_from(self, extent_bits, intent_bits, p):
        """Depth-first recursive generation of canonical fuzzy formal concepts."""
        concept = Concept(
            self._decode(extent_bits, self.obj),
            self._decode(intent_bits, self.attrib),
        )
        self.concepts.append(concept)
        print(f"{self.count:2}) {concept.str()}")
        self.count += 1

        for j in range(p, self.n_attr):
            if self._get_degree_idx(intent_bits, j) < self.k:
                E = self._raise_degree(intent_bits, j)
                r_new = self._get_degree_idx(E, j)

                # Incremental extent: C = A & col[j, b]
                C = extent_bits & self.col[j][r_new]
                D = self._up_arrow_bits(C)

                # Canonical test: verify no attribute prior to j increased
                if (D & ~intent_bits & self.P[j]) == 0:
                    self.generate_from(C, D, j)

    def run(self):
        """Initialise from the top concept and generate the full lattice."""
        top = self.u.top()
        top_extent_bits = self._encode(top.extent, self.obj)
        top_intent_bits = self._encode(top.intent, self.attrib)
        self.generate_from(top_extent_bits, top_intent_bits, 0)


if __name__ == "__main__":
    csv_path = Path(__file__).resolve().parents[2] / "io" / "bel.csv"
    ctx = Context(csv_path)
    logic = Lukasiewicz(ctx)
    L = [0.0, 0.5, 1.0]

    bp_cbo = BitParallelFuzzyCBO(logic, L)
    bp_cbo.run()
