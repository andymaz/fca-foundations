from typing import List
from element import Element


class FuzzyOp:
    """Provides universal mathematical operations (Intersection/Union/Equality) for Fuzzy FCA elements."""

    def __init__(self, context=None):
        # Kept optional to maintain dependency injection compatibility
        self.context = context

    @staticmethod
    def _to_dict(elements: List[Element]) -> dict:
        """Helper to convert an Element sequence into a lookup map for speed."""
        return {el.name: el.mu for el in elements}

    @staticmethod
    def fuzzy_equal(s1: List[Element], s2: List[Element]) -> bool:
        """Compares two fuzzy sets (lists of Elements) for equality."""
        d1 = {el.name: el.mu for el in s1}
        d2 = {el.name: el.mu for el in s2}

        all_names = set(d1.keys()).union(set(d2.keys()))
        for name in all_names:
            if d1.get(name, 0.0) != d2.get(name, 0.0):
                return False
        return True

    def intersection(self, s1: List[Element], s2: List[Element]) -> List[Element]:
        """Computes the t-norm (minimum) fuzzy intersection for extents or intents."""
        d1 = self._to_dict(s1)
        d2 = self._to_dict(s2)

        all_names = set(d1.keys()).intersection(set(d2.keys()))
        res = []

        for name in all_names:
            m = min(d1[name], d2[name])
            if m > 0.0:
                res.append(Element(name, round(m, 4)))
        return res

    def union(self, s1: List[Element], s2: List[Element]) -> List[Element]:
        """Computes the s-norm (maximum) fuzzy union for extents or intents."""
        d1 = self._to_dict(s1)
        d2 = self._to_dict(s2)
        all_names = set(d1.keys()).union(set(d2.keys()))
        res = []

        for name in all_names:
            m = max(d1.get(name, 0.0), d2.get(name, 0.0))
            if m > 0.0:
                res.append(Element(name, round(m, 4)))
        return res