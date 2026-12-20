from util.concept import Concept
from util.element import Element


class Util(object):
    """Derivation operators and lattice boundary helpers for one-sided fuzzy FCA."""

    def __init__(self, context):
        self.values = context.values
        self.obj = context.obj
        self.__obj_index = {name: i for i, name in enumerate(self.obj)}
        self.__num_attribs = len(context.attrib)

    def index_of_object(self, name):
        idx = self.__obj_index.get(name, -1)
        if idx == -1:
            print(f"<{name}>")
        return idx

    def up_arrow(self, extent):
        """
        Compute the crisp intent B = A^↑ for a sparse fuzzy extent A:
            B = { y in Y | I(x, y) >= A(x) for all x in X }
        Objects omitted from the sparse extent carry implicit membership 0,
        imposing no lower bound on I(x, y).
        """
        if not extent:
            return list(range(self.__num_attribs))

        first_idx = self.index_of_object(extent[0].name)
        intent = [
            j for j, val in enumerate(self.values[first_idx])
            if val >= extent[0].mu
        ]

        for elem in extent[1:]:
            row_idx = self.index_of_object(elem.name)
            row = self.values[row_idx]
            intent = [j for j in intent if row[j] >= elem.mu]

        return intent

    def down_arrow_singleton(self, j):
        """Compute {j}^↓ for a single attribute index j (used in CbO initialisation)."""
        return [
            Element(self.obj[i], self.values[i][j])
            for i in range(len(self.values))
            if self.values[i][j] != 0.0
        ]

    def extent_of_top(self):
        """Return ∅^↓, where every object holds full membership (1.0)."""
        return [Element(name, 1.0) for name in self.obj]

    def top(self):
        """Construct the supremum concept (∅^↓, ∅^↓↑) of the lattice."""
        extent = self.extent_of_top()
        intent = self.up_arrow(extent)
        return Concept(extent, intent)

    def down_arrow(self, intent):
        """
        Compute the sparse fuzzy extent A = B^↓ for a crisp attribute set B:
            A(x) = min_{y in B} I(x, y)
        Entries evaluating to 0 are omitted to preserve sparsity.
        """
        if not intent:
            return self.extent_of_top()

        extent = []
        for i, row in enumerate(self.values):
            min_val = float('inf')
            for j in intent:
                val = row[j]
                if val == 0.0:
                    min_val = 0.0
                    break
                if val < min_val:
                    min_val = val
            if min_val > 0.0:
                extent.append(Element(self.obj[i], min_val))

        return extent

    def bottom(self):
        """Construct the infimum concept (Y^↓, Y) of the lattice."""
        intent = self.up_arrow([])
        return Concept(self.down_arrow(intent), intent)

    def canonicity(self, b, j):
        """
        Test canonical extension B ∪ {j} for Close-by-One (CbO).
        Returns newly closed attributes preceding index j; an empty list
        confirms that the closure is canonical.
        """
        candidate = b if j in b else b + [j]
        closure = self.up_arrow(self.down_arrow(candidate))
        new_attribs = [n for n in closure if n not in candidate]
        return [i for i in range(j) if i in new_attribs]
