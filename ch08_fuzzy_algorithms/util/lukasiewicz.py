from util.concept import Concept
from util.element import Element


class Lukasiewicz(object):
    def __init__(self, context):
        self.values = context.values  # 2D list of float values from the CSV
        self.obj = context.obj  # List of object string names
        self.attrib = context.attrib  # List of attribute string names
        self.__X = len(context.obj)
        self.__Y = len(context.attrib)

    @staticmethod
    def residuum(a, b):
        """
        Łukasiewicz residuum operator (a -> b)
        Formula: min(1.0, 1.0 - a + b)
        """
        return min(1.0, 1.0 - a + b)

    def index_of_object(self, name):
        for i in range(self.__X):
            if name == self.obj[i]:
                return i
        return -1

    def up_arrow(self, e):
        r"""
        Calculates the fuzzy intent from a fuzzy extent using Łukasiewicz logic.
        Formula: A^\uparrow(y) = \bigwedge_{x \in X} (A(x) \rightarrow I(x, y))
        e: List of Element objects (fuzzy extent)
        Returns: List of Element objects (fuzzy intent)
        """
        fuzzy_intent = []
        for j in range(self.__Y):
            min_val = 1.0
            for element in e:
                row_idx = self.index_of_object(element.name)
                if row_idx != -1:
                    context_val = self.values[row_idx][j]
                    res = self.residuum(element.mu, context_val)
                    if res < min_val:
                        min_val = res
            fuzzy_intent.append(Element(self.attrib[j], min_val))
        return fuzzy_intent

    def down_arrow(self, fuzzy_intent):
        r"""
        Calculates the fuzzy extent from a fuzzy intent using Łukasiewicz logic.
        Formula: B^\downarrow(x) = \bigwedge_{y \in Y} (B(y) \rightarrow I(x, y))
        fuzzy_intent: List of Element objects (fuzzy intent)
        Returns: List of Element objects (fuzzy extent)
        """
        fuzzy_extent = []
        for i in range(self.__X):
            min_val = 1.0
            for element in fuzzy_intent:
                # Find column index of the attribute
                col_idx = -1
                for j in range(self.__Y):
                    if self.attrib[j] == element.name:
                        col_idx = j
                        break

                if col_idx != -1:
                    context_val = self.values[i][col_idx]
                    res = self.residuum(element.mu, context_val)
                    if res < min_val:
                        min_val = res
            fuzzy_extent.append(Element(self.obj[i], min_val))
        return fuzzy_extent

    def down_arrow_fuzzy_singleton(self, j, v):
        r"""
        Calculates down-arrow for a fuzzy singleton attribute set where B(j) = v.
        Formula: B^\downarrow(x) = v \rightarrow I(x, j)
        """
        fuzzy_extent = []
        for i in range(self.__X):
            context_val = self.values[i][j]
            res = self.residuum(v, context_val)
            fuzzy_extent.append(Element(self.obj[i], res))
        return fuzzy_extent

    def top(self):
        """ Calculates the top concept of the 2-sided fuzzy lattice """
        # Start with all objects having full 1.0 membership
        full_extent = [Element(self.obj[i], 1.0) for i in range(self.__X)]
        intent = self.up_arrow(full_extent)
        extent = self.down_arrow(intent)
        return Concept(extent, intent)

    def bottom(self):
        """ Calculates the bottom concept of the 2-sided fuzzy lattice """
        # Start with all attributes having full 1.0 membership
        full_intent = [Element(self.attrib[j], 1.0) for j in range(self.__Y)]
        extent = self.down_arrow(full_intent)
        intent = self.up_arrow(extent)
        return Concept(extent, intent)
