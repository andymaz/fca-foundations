from util.element import Element


class FuzzyOp(object):
    def __init__(self, c):
        self.values = c.values
        self.obj = c.obj
        self.attrib = c.attrib

    def intersection(self, s1, s2):
        """
        Fuzzy intersection (element-wise minimum).
        Complies with Bělohlávek's 2-sided framework by retaining all elements,
        including those with a membership degree of 0.0, to preserve lattice vector structure.
        """
        r = []
        for e in self.obj:
            g1 = self.find_mu(e, s1)
            g2 = self.find_mu(e, s2)
            mu = min(g1, g2)
            r.append(Element(e, mu))
        return r

    def intersection1(self, s1, s2):
        """ An alternative single-line format for 2-sided fuzzy intersection """
        return [Element(e, min(self.find_mu(e, s1), self.find_mu(e, s2))) for e in self.obj]

    def intersection2(self, s1, s2):
        """ Another alternative format for 2-sided fuzzy intersection using map """
        return list(map(lambda e: Element(e, min(self.find_mu(e, s1), self.find_mu(e, s2))), self.obj))

    @staticmethod
    def find_mu(n, s):
        """
        Finds the membership degree (mu) of an item by its string name.
        Returns 0.0 as the baseline if the item is not explicitly found.
        """
        for e in s:
            if n == e.name:
                return e.mu
        return 0.0

    def union(self, s1, s2):
        """
        Fuzzy union (element-wise maximum).
        Complies with Bělohlávek's 2-sided framework by retaining all elements,
        ensuring matching list dimensions during calculations.
        """
        r = []
        for e in self.obj:
            g1 = self.find_mu(e, s1)
            g2 = self.find_mu(e, s2)
            mv = max(g1, g2)
            r.append(Element(e, mv))
        return r
