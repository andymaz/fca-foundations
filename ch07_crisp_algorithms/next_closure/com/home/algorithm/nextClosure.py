from context.table import Context
from util.util import Util
from util.concept import Concept


class NextClosure:

    def __init__(self, util: Util, g, m):
        self.util = util
        self.context = util.context
        self.__g = g
        self.__m = m
        self.n = len(m)
        self.count = 1

    def closure(self, intent: set) -> set:
        r"""Computes intent'' = (extent(intent))'."""
        extent = self.util.down_arrow(list(intent)) if intent else list(range(len(self.__g)))
        return set(self.util.up_arrow(extent))

    def oplus(self, A: set, i: int) -> set:
        r"""Computes A [+] i = ((A \cap {0..i-1}) \cup {i})''."""
        prefix = {m for m in A if m < i}
        prefix.add(i)
        return self.closure(prefix)

    @staticmethod
    def lectic_less(A: set, B: set, i: int) -> bool:
        r"""Checks if A <_i B (i is the smallest element in B \ A)."""
        if i not in (B - A):
            return False
        return {m for m in A if m < i} == {m for m in B if m < i}

    def generate_all(self):
        """Generates all formal concepts using Next-Closure in lectic order."""
        # Initial closure: empty set closure
        A = self.closure(set())

        M = set(range(self.n))

        # Output first concept
        extent = self.util.down_arrow(list(A)) if A else list(range(len(self.__g)))
        print(f'{self.count:2}) {Concept(extent, sorted(list(A)), self.__g, self.__m)}')
        self.count += 1

        # Ganter's Next-Closure main loop
        while A != M:
            for i in range(self.n - 1, -1, -1):  # From n-1 down to 0 (0-indexed)
                B = self.oplus(A, i)
                if self.lectic_less(A, B, i):
                    A = B
                    extent = self.util.down_arrow(list(A)) if A else list(range(len(self.__g)))
                    print(f'{self.count:2}) {Concept(extent, sorted(list(A)), self.__g, self.__m)}')
                    self.count += 1
                    break


if __name__ == '__main__':
    fileName = "../data/sample.csv"
    ctx = Context(fileName)
    util = Util(ctx)

    next_closure = NextClosure(util, ctx.obj, ctx.attrib)
    next_closure.generate_all()