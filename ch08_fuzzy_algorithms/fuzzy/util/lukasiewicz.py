from util.concept import Concept
from util.element import Element


class Lukasiewicz(object):
    def __init__(self, context):
        self.values = context.values
        self.obj = context.obj
        self.attrib = context.attrib
        self.__X = len(context.obj)
        self.__Y = len(context.attrib)

    @staticmethod
    def residuum(a, b, precision=10):
        r"""Łukasiewicz residuum (a → b) rounded to prevent IEEE 754 drift."""
        return round(min(1.0, 1.0 - a + b), precision)

    def up_arrow(self, e):
        r"""Intent-forming operator: A^\uparrow(y) = \bigwedge_{x \in X} (A(x) \rightarrow I(x, y))."""
        e_lookup = {element.name: element.mu for element in e}
        fuzzy_intent = []

        for j in range(self.__Y):
            min_val = 1.0
            for i in range(self.__X):
                a_x = e_lookup.get(self.obj[i], 0.0)
                res = self.residuum(a_x, self.values[i][j])
                if res < min_val:
                    min_val = res
            fuzzy_intent.append(Element(self.attrib[j], min_val))

        return fuzzy_intent

    def down_arrow(self, fuzzy_intent):
        r"""Extent-forming operator: B^\downarrow(x) = \bigwedge_{y \in Y} (B(y) \rightarrow I(x, y))."""
        intent_lookup = {element.name: element.mu for element in fuzzy_intent}
        fuzzy_extent = []

        for i in range(self.__X):
            min_val = 1.0
            for j in range(self.__Y):
                b_y = intent_lookup.get(self.attrib[j], 0.0)
                res = self.residuum(b_y, self.values[i][j])
                if res < min_val:
                    min_val = res
            fuzzy_extent.append(Element(self.obj[i], min_val))

        return fuzzy_extent

    def down_arrow_fuzzy_singleton(self, j, v):
        r"""Singleton extent-forming operator: B^\downarrow(x) = v \rightarrow I(x, j)."""
        return [
            Element(self.obj[i], self.residuum(v, self.values[i][j]))
            for i in range(self.__X)
        ]

    def top(self):
        r"""Supremum concept (\top) of the two-sided fuzzy concept lattice."""
        full_extent = [Element(name, 1.0) for name in self.obj]
        intent = self.up_arrow(full_extent)
        extent = self.down_arrow(intent)
        return Concept(extent, intent)

    def bottom(self):
        r"""Infimum concept (\bot) of the two-sided fuzzy concept lattice."""
        full_intent = [Element(name, 1.0) for name in self.attrib]
        extent = self.down_arrow(full_intent)
        intent = self.up_arrow(extent)
        return Concept(extent, intent)
