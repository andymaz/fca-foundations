from util.element import Element


class FuzzyOp(object):
    """Standard Zadeh (min/max) set operations over sparse fuzzy object sets."""

    def __init__(self, context):
        self.values = context.values
        self.obj = context.obj
        self.attrib = context.attrib

    @staticmethod
    def find_mu(name, fuzzy_set):
        """Return membership degree of 'name' in a sparse fuzzy set (0.0 if absent)."""
        for elem in fuzzy_set:
            if name == elem.name:
                return elem.mu
        return 0.0

    @staticmethod
    def _to_map(fuzzy_set):
        """Index a sparse Element list by object name for O(1) membership lookups."""
        return {elem.name: elem.mu for elem in fuzzy_set}

    def intersection(self, s1, s2):
        """Compute fuzzy intersection (s1 ∩ s2)(x) = min(s1(x), s2(x)) in O(|X|) time."""
        map1 = self._to_map(s1)
        map2 = self._to_map(s2)
        result = []
        for name in self.obj:
            mu = min(map1.get(name, 0.0), map2.get(name, 0.0))
            if mu > 0.0:
                result.append(Element(name, mu))
        return result

    def intersection1(self, s1, s2):
        """Comprehension variant of fuzzy intersection retained for comparison."""
        return [
            Element(name, mu)
            for name, mu in (
                (e, min(self.find_mu(e, s1), self.find_mu(e, s2)))
                for e in self.obj
            )
            if mu > 0.0
        ]

    def intersection2(self, s1, s2):
        """Functional filter variant of fuzzy intersection retained for comparison."""
        return list(
            filter(
                lambda x: x.mu > 0.0,
                (
                    Element(e, min(self.find_mu(e, s1), self.find_mu(e, s2)))
                    for e in self.obj
                ),
            )
        )

    def union(self, s1, s2):
        """Compute fuzzy union (s1 ∪ s2)(x) = max(s1(x), s2(x)) in O(|X|) time."""
        map1 = self._to_map(s1)
        map2 = self._to_map(s2)
        result = []
        for name in self.obj:
            mu = max(map1.get(name, 0.0), map2.get(name, 0.0))
            if mu > 0.0:
                result.append(Element(name, mu))
        return result
