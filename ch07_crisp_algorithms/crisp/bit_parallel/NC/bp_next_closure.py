from pathlib import Path

from context.table import Context
from util.util import Util
from util.concept import Concept


class BPNextClosure:
    """
        Bit-parallel NextClosure algorithm (Ganter, 1987; Ganter & Wille, 1999).
        Enumerates all formal concepts in lectic order.
        Extents and intents are held as Python integers: bit i set means
        that object (or attribute) i belongs to the set.
    """

    def __init__(self, util: Util):
        self.util = util
        self.context = util.context  # Binary incidence matrix
        self.num_obj = len(util.obj)
        self.num_attrib = len(util.attrib)
        self.concepts = []

        self.all_obj = (1 << self.num_obj) - 1
        self.all_attrib = (1 << self.num_attrib) - 1

        # cols[m] encodes {m}↓; rows[g] encodes {g}↑
        self.cols = [self.to_bits(util.down_arrow_singleton(m))
                     for m in range(self.num_attrib)]
        self.rows = [0] * self.num_obj
        for m, col in enumerate(self.cols):
            for g in self.to_indices(col):
                self.rows[g] |= 1 << m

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

    def get_concepts(self):
        return self.concepts

    def closure(self, attributes):
        r"""Return (X↓, X↓↑) for a set of attributes X, given as a bit mask."""
        extent = self.all_obj
        while attributes and extent:
            low = attributes & -attributes
            extent &= self.cols[low.bit_length() - 1]
            attributes ^= low
        return extent, self.up_arrow(extent)

    @staticmethod
    def lectically_smaller(a, b, i):
        """A <_i B: m_i is in B but not in A, and both agree before m_i."""
        bit = 1 << i
        return bool(b & ~a & bit) and (a ^ b) & (bit - 1) == 0

    def next_closure(self, intent):
        """Return (extent, intent) of the concept following the given intent, or None."""
        # Try i = n, n-1, ..., 1 and stop at the first success
        for i in reversed(range(self.num_attrib)):
            bit = 1 << i
            if intent & bit:
                continue

            # B = A ⊕ m_i
            extent, new_intent = self.closure(intent & (bit - 1) | bit)

            if self.lectically_smaller(intent, new_intent, i):
                return extent, new_intent

        return None  # A = M

    def generate(self):
        # The lectically smallest intent is ∅'' = G↑
        concept = self.all_obj, self.up_arrow(self.all_obj)
        self.concepts = []

        while concept is not None:
            extent, intent = concept
            self.concepts.append(Concept(self.to_indices(extent),
                                         self.to_indices(intent)))
            concept = self.next_closure(intent)

        return self.concepts

    def print_concepts(self):
        for i, c in enumerate(self.concepts, start=1):
            print(f'{i:2} {c.str(self.util.obj_names, self.util.attrib_names)}')


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    ctx = Context(str(root / "io" / "dav_11.csv"))
    util = Util(ctx)

    next_closure = BPNextClosure(util)
    next_closure.generate()
    next_closure.print_concepts()
