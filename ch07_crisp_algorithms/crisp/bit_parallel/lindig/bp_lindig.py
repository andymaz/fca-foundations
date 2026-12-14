from collections import deque
from pathlib import Path

from context.table import Context
from util.util import Util
from util.concept import Concept


class BPLindig:
    """
        Bit-parallel Lindig algorithm (top-down variant) (Lindig, 2000).
        Computes all formal concepts together with the covering links between neighbours.
        Extents and intents are held as Python integers: bit i set means
        that object (or attribute) i belongs to the set.
    """

    def __init__(self, util: Util):
        self.util = util
        self.context = util.context  # Binary incidence matrix
        self.num_obj = len(util.obj)
        self.num_attrib = len(util.attrib)
        self.concepts = []  # F, in order of discovery
        self.links = []     # L, as (lower, upper) positions in self.concepts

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

    def get_links(self):
        return self.links

    def lower_neighbours(self, extent, intent):
        """LowerNeighbours(A, B), with A and B as bit masks."""
        r = self.all_attrib & ~intent  # R, initially M \ B
        neighbours = []

        for m in range(self.num_attrib):
            bit = 1 << m
            if intent & bit:
                continue

            # C = A ∩ {m}↓, D = C↑
            new_extent = extent & self.cols[m]
            new_intent = self.up_arrow(new_extent)

            # Accept if (D \ (B ∪ {m})) ∩ R is empty (R never meets B)
            if new_intent & r & ~bit:
                r &= ~bit
            else:
                neighbours.append((new_extent, new_intent))

        return neighbours

    def build_lattice(self):
        # Start from the top concept (G, G↑)
        extent = self.all_obj
        intent = self.up_arrow(extent)

        self.concepts = [Concept(self.to_indices(extent), self.to_indices(intent))]
        self.links = []
        found = {intent: 0}  # intent -> position in self.concepts
        queue = deque([(extent, intent)])

        while queue:
            extent, intent = queue.popleft()
            upper = found[intent]
            for new_extent, new_intent in self.lower_neighbours(extent, intent):
                if new_intent not in found:
                    found[new_intent] = len(self.concepts)
                    self.concepts.append(Concept(self.to_indices(new_extent),
                                                 self.to_indices(new_intent)))
                    queue.append((new_extent, new_intent))
                self.links.append((found[new_intent], upper))

        return self.concepts, self.links

    def print_lattice(self):
        print(f'Concepts: {len(self.concepts)}')
        for i, c in enumerate(self.concepts, start=1):
            print(f'{i:2} {c.str(self.util.obj_names, self.util.attrib_names)}')

        print(f'\nLinks (lower -> upper): {len(self.links)}')
        for lower, upper in self.links:
            print(f'{lower + 1:2} -> {upper + 1}')


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    ctx = Context(str(root / "io" / "dav_11.csv"))
    util = Util(ctx)

    lindig = BPLindig(util)
    lindig.build_lattice()
    lindig.print_lattice()
