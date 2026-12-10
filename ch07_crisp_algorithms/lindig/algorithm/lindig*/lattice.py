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
        self.__visited = set()

    @property
    def count(self):
        return self.__count

    def found(self, c):
        for n in self.concepts:
            if equals(c.intent, n.intent):
                return True
        return False

    def all_concepts(self, c):
        self.concepts.append(c)
        ns = self.lg.neighbors(c)
        self.__count += 1
        for n in ns:
            if not self.found(n):
                self.all_concepts(n)

    @staticmethod
    def encode(a):
        return ','.join([str(c) for c in a])

    def _add_edge(self, key, concept):
        if key not in self.lattice:
            self.lattice[key] = []
        if not any(equals(existing.intent, concept.intent) for existing in self.lattice[key]):
            self.lattice[key].append(concept)

    def build_lattice(self, c):
        d1 = self.encode(c.intent)
        if d1 in self.__visited:
            return
        self.__visited.add(d1)
        self.concepts.append(c)
        self.__count += 1

        if d1 not in self.lattice:
            self.lattice[d1] = []

        ns = self.lg.neighbors(c)
        for n in ns:
            d2 = self.encode(n.intent)
            self._add_edge(d1, n)
            self._add_edge(d2, c)
            if d2 not in self.__visited:
                self.build_lattice(n)

    def print_lattice(self):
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
    lc.build_lattice(b)
    lc.print_lattice()


if __name__ == '__main__':
    name = '../../data/bel01.csv'
    c = util.context.table.Context(name)
    u = Util(c)

    calculate_concepts_lindig(c, u)
