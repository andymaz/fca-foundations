
from context.table import Context
from util.util import Util
from util.concept import Concept
from util.crispOps import equal_set as equals



class CCA:
    def __init__(self, context, u):
        self.util = u
        obj, att, val = context
        self.object = obj
        self.attrib = att
        self.value = val
        self.count = 0
        self.done = {}

    def get_count(self):
        return self.count

    @staticmethod
    def print_bi(xs):
        for e in xs:
            print(e)
        print('-'*50)

    @staticmethod
    def conjunction(a, b):
        return ''.join([str(int(a[i]) & int(b[i])) for i in range(len(a))])

    @staticmethod
    def disjunction(a, b):
        return ''.join([str(int(a[i]) | int(b[i])) for i in range(len(a))])

    def core(self):
        exd = set()
        for r in self.value:
            b = ''.join([str(i) for i in r])
            exd.add(b)
        return exd

    def rest(self, cr, rt):
        subs = set()
        for x in cr:
            for y in rt:
                # self.count += 1
                if x != y:
                    if (x, y) in self.done:
                        m, n = self.done[(x, y)]
                    else:
                        m = self.conjunction(x, y)
                        n = self.disjunction(x, y)
                        self.done[(x, y)] = (m, n)
                    subs.add(m)
                    subs.add(n)
        return subs

    def cca(self):
        """
        cca = core concepts algorithm
        """
        cr = self.core()
        exd = cr.copy()
        ln = len(exd)
        while True:
            ed = self.rest(cr, exd)
            if ln == len(ed):
                break
            exd.update(ed)
            ln = len(exd)

        j = 1
        diff = None
        for r in cr:
            rs = ([i for i in range(len(r)) if r[i] == '1'])
            xs = self.util.down_arrow(list(rs))
            print(f'{j:5})', Concept(xs, rs).str(self.object, self.attrib))
            j += 1
            diff = exd - cr
        for r in diff:
            rs = ([i for i in range(len(r)) if r[i] == '1'])
            xs = self.util.down_arrow(list(rs))
            ys = self.util.up_arrow(xs)
            if equals(rs, ys):
                print(f'{j:5})', Concept(xs, rs).str(self.object, self.attrib))
                j += 1

def main():
    dr = '../../io/'
    name = 'Xg.csv'

    c = Context(dr + name)
    print(c)
    u = Util(c)
    print('\ncalculated using cca algoprint(c)rithm\n')
    cca = CCA(c.context, u)
    cca.cca()

if __name__ == '__main__':
    main()

