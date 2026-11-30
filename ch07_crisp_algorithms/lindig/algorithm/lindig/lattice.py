from algorithm.lindig.lindig import Lindig as Lindig
from util.set_op.crispOps import equal_set as equals
from util.util import Util
import util.context.table


class Lattice(object):
    def __init__(self, context):
        self.values = context.values
        self.obj = context.obj
        self.attrib = context.attrib
        self.__count = 1
        self.__lattice_count = 1
        self.concepts = []
        self.lg = Lindig(context)
        self.lattice = {}

    @property
    def count(self):
        return self.__count

    def found(self, c):
        for n in self.concepts:
            if equals(c.intent, n.intent):
                return True
        return False

    def all_concepts(self, c):
        """ calculates the all concepts using, fuzzified, Lindig's neighbors algorithm """
        # print('{0:>5}) {1:>15}'.format(self.__count, c.str(self.attrib)))
        self.concepts.append(c)
        ns = self.lg.neighbors(c)
        self.__count += 1
        for n in ns:
            if not self.found(n):
                self.all_concepts(n)

    @staticmethod
    def encode(a):
        return ','.join([str(c) for c in a])

    def build_lattice(self, c):
        """ calculates the concept lattice using, fuzzified, Lindig's algorithm """
        ns = self.lg.neighbors(c)
        d1 = self.encode(c.intent)
        if d1 in self.lattice:
            v = self.lattice.get(d1)
            v.extend(ns)
            self.lattice[d1] = v
        else:
            self.lattice[d1] = ns
        for n in ns:
            d2 = self.encode(n.intent)
            if d2 in self.lattice:
                w = self.lattice[d2]
                w.append(c)
                self.lattice[d2] = w
            else:
                temp = list()
                temp.append(c)
                self.lattice[d2] = temp
                self.build_lattice(n)

    def print_lattice(self):
        """ prints the concept lattice """
        for i in self.lattice:
            y = ', '.join([str(self.attrib[int(x)]) for x in i.split(',') if x != ''])
            print('{0}) [{1}] --> '.format(self.__lattice_count, y))
            self.__lattice_count += 1
            v = self.lattice[i]
            for w in v:
                print('{0:>5}{1}'.format('\t', w.str(self.attrib)))
            print()


def calculate_concepts_lindig(cs, us):
    b = us.bottom()
    lc = Lattice(cs)
    lc.all_concepts(b)

    lc.build_lattice(b)
    lc.print_lattice()
    # print('\n count = ', lc.count-1)

if __name__ == '__main__':
    name = '../../data/bel01.csv'
    c = util.context.table.Context(name)
    u = Util(c)

    calculate_concepts_lindig(c, u)