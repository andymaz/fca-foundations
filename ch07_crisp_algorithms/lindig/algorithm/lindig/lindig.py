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

    @staticmethod
    def mem_val(x, a):
        for y in a:
            if x == y.name:
                return y.mu
        return 0.0

    @staticmethod
    def next(v, mv):
        for i in range(len(mv) - 1):
            if v == mv[i]:
                return mv[i + 1]
        return float('nan')

    def membership_values(self):
        return sorted({self.values[r][c] for r in range(len(self.values)) for c in range(len(self.values[r]))})

    def generator(self, x, a):
        mv = self.membership_values()
        v = self.mem_val(x, a)
        nxt = self.next(v, mv)
        if math.isnan(nxt):
            return []
            # return None
        temp = list()
        temp.append(Element(x, nxt))
        g = self.fs.union(a, temp)
        gu = self.__util.up_arrow(g)
        # print('-->', gu)
        gud = self.__util.down_arrow(gu)
        return gud

    def neighbors(self, c):
        ns = []
        if equals(self.__util.top().intent, c.intent):
            return ns
        m = [y for y in self.obj if self.mem_val(y, c.extent) < 1.0]

        for y in self.obj:
            if self.mem_val(y, c.extent) < 1.0:
                d = self.generator(y, c.extent)
                increase = []
                for z in self.obj:
                    if z != y and self.mem_val(z, c.extent) < self.mem_val(z, d):
                        increase.append(z)

                if not intersect(m, increase):
                    ns.append(Concept(d, self.__util.up_arrow(d)))
                else:
                    # m = [x for x in m if not x == y]
                    m.remove(y)
        return ns
