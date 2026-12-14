from pathlib import Path

from context.table import Context
from util.util import Util
from util.concept import Concept


class BPCBO:
    """
        Bit-parallel Close-by-One (CbO) algorithm (Kuznetsov, 1993).
        Extents and intents are held as Python integers: bit i set means
        that object (or attribute) i belongs to the set.
    """

    def __init__(self, util: Util):
        self.util = util
        self.context = util.context  # Binary incidence matrix
        self.num_obj = len(util.obj)
        self.num_attrib = len(util.attrib)
        self.count = 1
        self.concepts = []

        self.all_obj = (1 << self.num_obj) - 1
        self.all_attrib = (1 << self.num_attrib) - 1

        # cols[j] encodes {j}↓; rows[g] encodes {g}↑
        self.cols = [self.to_bits(util.down_arrow_singleton(j))
                     for j in range(self.num_attrib)]
        self.rows = [0] * self.num_obj
        for j, col in enumerate(self.cols):
            for g in self.to_indices(col):
                self.rows[g] |= 1 << j

    @staticmethod
    def to_bits(indices):
        bits = 0
        for i in indices:
            bits |= 1 << i
        return bits

    @staticmethod
    def to_indices(bits):
        """Indices of the set bits, in ascending order."""
        indices = []
        while bits:
            low = bits & -bits
            indices.append(low.bit_length() - 1)
            bits ^= low
        return indices

    def up_arrow(self, extent):
        """A↑: the AND of the rows of the objects in A."""
        intent = self.all_attrib
        while extent and intent:
            low = extent & -extent
            intent &= self.rows[low.bit_length() - 1]
            extent ^= low
        return intent

    @staticmethod
    def canonical_prefix(old_intent, new_intent, j):
        r"""
        Canonicity test: (new_intent \ old_intent) must contain
        no attribute index k < j.
        """
        return new_intent & ~old_intent & ((1 << j) - 1) == 0

    def str_concept(self, extent, intent):
        extnt = ','.join(self.util.obj_names[i] for i in extent)
        intnt = ','.join(self.util.attrib_names[i] for i in intent)
        return f"<{{{extnt}}}, {{{intnt}}}>"

    def get_concepts(self):
        return self.concepts

    def generate_from(self, extent, intent, y):
        # Record the current closed formal concept
        ext, itn = self.to_indices(extent), self.to_indices(intent)
        self.concepts.append(Concept(ext, itn))
        print(f'{self.count:2} {self.str_concept(ext, itn)}')
        self.count += 1

        # Iterate through candidate attributes from index y onwards
        for j in range(y, self.num_attrib):
            if intent >> j & 1:
                continue

            # Compute closure: A_new = A ∩ {j}↓, B_new = (A_new)↑
            new_extent = extent & self.cols[j]
            new_intent = self.up_arrow(new_extent)

            # Recurse only if the new intent satisfies the canonical order
            if self.canonical_prefix(intent, new_intent, j):
                self.generate_from(new_extent, new_intent, j + 1)

    def run(self):
        # Reset, so that repeated calls do not accumulate duplicates
        self.count = 1
        self.concepts = []

        # Start recursion from the supremum (top concept): (G, G↑)
        self.generate_from(self.all_obj, self.up_arrow(self.all_obj), 0)
        return self.concepts


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    ctx = Context(str(root / "io" / "dav_11.csv"))
    util = Util(ctx)
    BPCBO(util).run()