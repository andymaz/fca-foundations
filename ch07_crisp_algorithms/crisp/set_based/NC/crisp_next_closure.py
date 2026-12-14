from context.table import Context
from util.util import Util
from util.concept import Concept


class NextClosure:
    """
        Crisp NextClosure algorithm using integer indexing (Ganter, 1987; Ganter & Wille, 1999).
        Enumerates all formal concepts in lectic order.
    """

    def __init__(self, util: Util):
        self.util = util
        self.context = util.context  # Binary incidence matrix
        self.obj = list(range(len(util.obj)))
        self.attrib = list(range(len(util.attrib)))
        self.concepts = []

    def get_concepts(self):
        return self.concepts

    def closure(self, attributes):
        r"""Return (X↓, X↓↑) for a set of attributes X."""
        extent = self.obj
        for j in attributes:
            down_j = self.util.down_arrow_singleton(j)
            extent = [g for g in extent if g in down_j]
        return extent, self.util.up_arrow(extent)

    @staticmethod
    def lectically_smaller(a, b, i):
        """A <_i B: m_i is in B but not in A, and both agree before m_i."""
        return (i in b and i not in a
                and all((k in a) == (k in b) for k in range(i)))

    def next_closure(self, intent):
        """Return the concept whose intent follows the given one, or None."""
        a = set(intent)

        # Try i = n, n-1, ..., 1 and stop at the first success
        for i in reversed(self.attrib):
            if i in a:
                continue

            # B = A ⊕ m_i
            x = [k for k in range(i) if k in a] + [i]
            extent, new_intent = self.closure(x)

            if self.lectically_smaller(a, set(new_intent), i):
                return Concept(extent, new_intent)

        return None  # A = M

    def generate(self):
        # The lectically smallest intent is ∅'' = G↑
        concept = Concept(self.obj, self.util.up_arrow(self.obj))
        self.concepts = []

        while concept is not None:
            self.concepts.append(concept)
            concept = self.next_closure(concept.intent)

        return self.concepts

    def print_concepts(self):
        for i, c in enumerate(self.concepts, start=1):
            print(f'{i:2} {c.str(self.util.obj_names, self.util.attrib_names)}')


if __name__ == "__main__":
    # Initialise formal context and derivation operators
    ctx = Context("../../io/dav_11.csv")
    util = Util(ctx)

    next_closure = NextClosure(util)
    next_closure.generate()
    next_closure.print_concepts()
