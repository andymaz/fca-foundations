from context.table import Context
from util.util import Util
from util.concept import Concept

class CBO:
    """
    Crisp CBO algorithm (canonical) using indices for speed.
    Faithful translation of fuzzy CBO to crisp contexts.
    """

    def __init__(self, util: Util):
        self.util = util
        self.context = util.context  # 0/1 crisp values
        self.obj = list(range(len(util.obj)))
        self.attrib = list(range(len(util.attrib)))
        self.count = 1
        self.concepts = []

    @staticmethod
    def canonical_prefix(old_intent, new_intent, j):
        """
        Check NextClosure canonical condition for attribute index j.
        Return True if new_intent is canonical w.r.t old_intent.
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
        # Print concept
        # print(self.str_concept(extent, intent))
        self.concepts.append(Concept(extent, intent))
        #self.concepts.append(Concept(extent, intent, self.util.obj_names, self.util.attrib_names))

        print(f'{self.count:2} {self.str_concept(extent, intent)}')
        self.count += 1

        for j in range(y, len(self.attrib)):
            if j in intent:
                continue

            down_j = self.util.down_arrow_singleton(j)
            new_extent = [g for g in extent if g in down_j]
            new_intent = self.util.up_arrow(new_extent)

            # Use the correct canonical check
            if self.canonical_prefix(intent, new_intent, j):
                self.generate_from(new_extent, new_intent, j + 1)

if __name__ == "__main__":
    # Load crisp context from CSV
    ctx = Context("../io/dav_11.csv")
    util = Util(ctx)

    # Initialize CBO
    cbo = CBO(util)

    # Initial concept: all objects
    extent = cbo.obj
    intent = util.up_arrow(extent)

    # Generate all formal concepts
    cbo.generate_from(extent, intent, 0)