from util.set_op.fuzzyOps import FuzzyOp
from util.concept import Concept
from util.set_op.crispOps import equal_set as equals
from util.util import Util
from context.table import Context


class CBO(object):
    """
    Close-by-One (CbO) concept enumerator for one-sided fuzzy FCA
    (sparse fuzzy extents paired with crisp intents).
    """

    def __init__(self, context):
        self.obj = context.obj
        self.attrib = context.attrib
        self.__num_attribs = len(context.attrib)
        self._count = 0
        self.fs = FuzzyOp(context)
        self.u = Util(context)

    @property
    def count(self):
        return self._count

    @staticmethod
    def less_than(intent, j):
        """Return the prefix B ∩ {0, ..., j - 1} of a crisp intent B."""
        return [attr for attr in intent if attr < j]

    def generate_from(self, concept, start_j):
        r"""
        Recursively enumerate canonical descendants of 'concept' from attribute index start_j.
        Because (B ∪ {j})^↓ = B^↓ ∩ {j}^↓ under pointwise minimum, the new extent is obtained
        incrementally via Zadeh intersection before closing to i1 = e1^↑.
        """
        self._count += 1
        print(f"{self._count:>5}) {concept.str(self.attrib):>15}")

        if len(concept.intent) == self.__num_attribs or start_j >= self.__num_attribs:
            return

        for j in range(start_j, self.__num_attribs):
            if j not in concept.intent:
                singleton_ext = self.u.down_arrow_singleton(j)
                new_extent = self.fs.intersection(concept.extent, singleton_ext)
                new_intent = self.u.up_arrow(new_extent)

                r""" Kuznetsov canonicity check: B ∩ {0..j-1} == (B ∪ {j})^↓↑ ∩ {0..j-1} """
                if equals(self.less_than(concept.intent, j), self.less_than(new_intent, j)):
                    self.generate_from(Concept(new_extent, new_intent), j + 1)


def calculate_concepts_cbo(context, util):
    """Compute and print the full one-sided fuzzy concept lattice starting from supremum."""
    top_concept = util.top()
    cbo = CBO(context)
    cbo.generate_from(top_concept, 0)
    return cbo


if __name__ == '__main__':
    ctx = Context('../io/bel.csv')
    util = Util(ctx)
    calculate_concepts_cbo(ctx, util)
