from collections import deque

from context.table import Context
from util.util import Util
from util.concept import Concept


class Lindig:
    """
        Crisp Lindig algorithm (top-down variant) using integer indexing (Lindig, 2000).
        Computes all formal concepts together with the covering links between neighbours.
    """

    def __init__(self, util: Util):
        self.util = util
        self.context = util.context  # Binary incidence matrix
        self.obj = list(range(len(util.obj)))
        self.attrib = list(range(len(util.attrib)))
        self.concepts = []  # F, in order of discovery
        self.links = []     # L, as (lower, upper) positions in self.concepts

    def get_concepts(self):
        return self.concepts

    def get_links(self):
        return self.links

    def lower_neighbours(self, concept):
        """LowerNeighbours(A, B)."""
        extent, intent = concept.extent, concept.intent
        b = set(intent)
        candidates = [m for m in self.attrib if m not in b]  # M \ B, in order
        r = set(candidates)                                  # R
        neighbours = []

        for m in candidates:
            # C = A ∩ {m}↓, D = C↑
            down_m = self.util.down_arrow_singleton(m)
            new_extent = [g for g in extent if g in down_m]
            new_intent = self.util.up_arrow(new_extent)

            # Accept if (D \ (B ∪ {m})) ∩ R is empty
            if any(x in r and x != m and x not in b for x in new_intent):
                r.remove(m)
            else:
                neighbours.append(Concept(new_extent, new_intent))

        return neighbours

    def build_lattice(self):
        # Start from the top concept (G, G↑)
        extent = self.obj
        intent = self.util.up_arrow(extent)

        self.concepts = [Concept(extent, intent)]
        self.links = []
        found = {frozenset(intent): 0}  # intent -> position in self.concepts
        queue = deque([0])

        while queue:
            upper = queue.popleft()
            for neighbour in self.lower_neighbours(self.concepts[upper]):
                key = frozenset(neighbour.intent)
                if key not in found:
                    found[key] = len(self.concepts)
                    self.concepts.append(neighbour)
                    queue.append(found[key])
                self.links.append((found[key], upper))

        return self.concepts, self.links

    def print_lattice(self):
        print(f'Concepts: {len(self.concepts)}')
        for i, c in enumerate(self.concepts, start=1):
            print(f'{i:2} {c.str(self.util.obj_names, self.util.attrib_names)}')

        print(f'\nLinks (lower -> upper): {len(self.links)}')
        for lower, upper in self.links:
            print(f'{lower + 1:2} -> {upper + 1}')


if __name__ == "__main__":
    # Initialise formal context and derivation operators
    ctx = Context("../../io/dav_11.csv")
    util = Util(ctx)

    lindig = Lindig(util)
    lindig.build_lattice()
    lindig.print_lattice()
