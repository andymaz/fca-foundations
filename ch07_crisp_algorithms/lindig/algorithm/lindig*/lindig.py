import math

from util.concept import Concept
from util.element import Element
from util.set_op.crispOps import equal_set as equals
from util.set_op.crispOps import intersect as intersect
from util.set_op.fuzzyOps import FuzzyOp
from util.util import Util


class Lindig(object):

    def __init__(self, context):
        self.values = context.values
        self.obj = context.obj
        self.__util = Util(context)
        self.fs = FuzzyOp(context)
        self.__mv = sorted({
            self.values[r][c]
            for r in range(len(self.values))
            for c in range(len(self.values[r]))
        })
        self.__top_intent = self.__util.top().intent

    @staticmethod
    def mem_val(x, a):
        for y in a:
            if x == y.name:
                return y.mu
        return 0.0

    def next(self, v):
        for i in range(len(self.__mv) - 1):
            if v == self.__mv[i]:
                return self.__mv[i + 1]
        return float('nan')

    def generator(self, x, a):
        v = self.mem_val(x, a)
        nxt = self.next(v)
        if math.isnan(nxt):
            return []
        g = self.fs.union(a, [Element(x, nxt)])
        gu = self.__util.up_arrow(g)
        return self.__util.down_arrow(gu)

    def neighbors(self, c):
        ns = []
        if equals(self.__top_intent, c.intent):
            return ns
        m = [y for y in self.obj if self.mem_val(y, c.extent) < 1.0]

        for y in self.obj:
            if self.mem_val(y, c.extent) < 1.0:
                d = self.generator(y, c.extent)
                increase = [
                    z for z in self.obj
                    if z != y and self.mem_val(z, c.extent) < self.mem_val(z, d)
                ]

                if not intersect(m, increase):
                    ns.append(Concept(d, self.__util.up_arrow(d)))
                else:
                    m.remove(y)
        return ns
