
from util.element import Element


class FuzzyOp(object):
    def __init__(self, c):
        self.values = c.values
        self.obj = c.obj
        self.attrib = c.attrib

    def intersection(self, s1, s2):
        """ Fuzzy intersection """
        r = []
        for e in self.obj:
            g1 = self.find_mu(e, s1)
            g2 = self.find_mu(e, s2)
            mu = min(g1, g2)
            if not mu == 0:
                r.append(Element(e, mu))
        return r

    def intersection1(self, s1, s2):
        """ An alternative of writing fuzzy intersection, alas 2 iteration """
        return [Element(e, mu)
                for (e, mu) in ((e, min(self.find_mu(e, s1), self.find_mu(e, s2))) for e in self.obj) if mu > 0]

    def intersection2(self, s1, s2):
        """ Another alternative of writing fuzzy intersection, alas 2 iteration """
        return list(filter(lambda x: x.mu > 0,
                    (Element(e, min(self.find_mu(e, s1), self.find_mu(e, s2))) for e in self.obj)))

    @staticmethod
    def find_mu(n, s):
        for e in s:
            if n == e.name:
                return e.mu
        return 0.0

    def union(self, s1, s2):
        """ Fuzz union """
        r = []
        for e in self.obj:
            g1 = self.find_mu(e, s1)
            g2 = self.find_mu(e, s2)
            mv = max(g1, g2)
            if mv != 0:
                r.append(Element(e, mv))
        return r
