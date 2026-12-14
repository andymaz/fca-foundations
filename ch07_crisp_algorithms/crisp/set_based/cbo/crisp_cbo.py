from context.table import Context
from util.util import Util
from util.concept import Concept

class CBO:
    """
        Crisp Close-by-One (CbO) algorithm using integer indexing (Kuznetsov, 1993).
        Generates all formal concepts depth-first by means of a canonicity test.
    """

    def __init__(self, util: Util):
        self.util = util
        self.context = util.context  # Binary incidence matrix
        self.obj = list(range(len(util.obj)))
        self.attrib = list(range(len(util.attrib)))
        self.count = 1
        self.concepts = []

    @staticmethod
    def canonical_prefix(old_intent, new_intent, j):
        r"""
        Canonicity test: checks whether (new_intent \ old_intent) contains
        any attribute index k < j to prevent duplicate concept generation.
        """
        for k in range(j):
            if (k in new_intent) and (k not in old_intent):
                return False
        return True

    def str_concept(self, extent, intent):
        extnt = ','.join(self.util.obj_names[i] for i in extent)
        intnt = ','.join(self.util.attrib_names[i] for i in intent)
        return f"<{{{extnt}}}, {{{intnt}}}>"

    def get_concepts(self):
        return self.concepts

    def generate_from(self, extent, intent, y):
        # Record the current closed formal concept
        self.concepts.append(Concept(extent, intent))
        print(f'{self.count:2} {self.str_concept(extent, intent)}')
        self.count += 1

        # Iterate through candidate attributes from index y onwards
        for j in range(y, len(self.attrib)):
            if j in intent:
                continue

            # Compute closure: A_new = A ∩ {j}↓, B_new = (A_new)↑
            down_j = self.util.down_arrow_singleton(j)
            new_extent = [g for g in extent if g in down_j]
            new_intent = self.util.up_arrow(new_extent)

            # Recurse only if the new intent satisfies the canonical order
            if self.canonical_prefix(intent, new_intent, j):
                self.generate_from(new_extent, new_intent, j + 1)

if __name__ == "__main__":
    # Initialise formal context and derivation operators
    ctx = Context("../../io/dav_11.csv")
    util = Util(ctx)
    cbo = CBO(util)

    # Start recursion from the supremum (top concept): (G, G↑)
    extent = cbo.obj
    intent = util.up_arrow(extent)
    cbo.generate_from(extent, intent, 0)
