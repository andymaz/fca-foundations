from element import Element
from context.table import Context
from concept import Concept
from typing import List

class Util:
    """Fuzzy FCA Utility methods supporting up/down arrow operations"""
    def __init__(self, context: Context):
        self.context = context
        self.values = context.values
        self.obj = context.obj
        self.attrib = context.attrib
        self._Y = len(context.attrib)

    r"""Compute the fuzzy intent $e^{\uparrow}$ under the Łukasiewicz residuum $a \to b = \min(1, 1 - a + b)$."""
    def up_arrow(self, e: List[Element]) -> List[Element]:
        if not e:
            return [Element(name, 1.0) for name in self.attrib]

        e_dict = {el.name: el.mu for el in e}
        intent_elements = []

        for j, attr_name in enumerate(self.attrib):
            min_degree = 1.0
            for i, obj_name in enumerate(self.obj):
                e_mu = e_dict.get(obj_name, 0.0)
                if e_mu > 0.0:
                    r_val = float(self.values[i][j])
                    imp = min(1.0, 1.0 - e_mu + r_val)
                    if imp < min_degree:
                        min_degree = imp

            if min_degree > 0.0:
                intent_elements.append(Element(attr_name, round(min_degree, 4)))

        return intent_elements

    r"""Compute the fuzzy extent $ls^{\downarrow}$ under the Łukasiewicz residuum $a \to b = \min(1, 1 - a + b)$."""
    def down_arrow(self, ls: List[Element]) -> List[Element]:
        if not ls:
            return [Element(name, 1.0) for name in self.obj]

        intent_dict = {el.name: el.mu for el in ls}
        extent_elements = []

        for i, obj_name in enumerate(self.obj):
            min_degree = 1.0
            for j, attr_name in enumerate(self.attrib):
                i_mu = intent_dict.get(attr_name, 0.0)
                if i_mu > 0.0:
                    r_val = float(self.values[i][j])
                    imp = min(1.0, 1.0 - i_mu + r_val)
                    if imp < min_degree:
                        min_degree = imp

            if min_degree > 0.0:
                extent_elements.append(Element(obj_name, round(min_degree, 4)))

        return extent_elements

    def top(self) -> Concept:
        e = [Element(name, 1.0) for name in self.obj]
        i = self.up_arrow(e)
        return Concept(e, i)

    def down_arrow_singleton(self, j: int, level: float = 1.0) -> List[Element]:
        extent_elements = []
        for i, obj_name in enumerate(self.obj):
            r_val = float(self.values[i][j])
            imp = min(1.0, 1.0 - level + r_val)
            if imp > 0.0:
                extent_elements.append(Element(obj_name, round(imp, 4)))
        return extent_elements