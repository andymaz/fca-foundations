from util.concept import Concept
from util.element import Element


class Util(object):
    def __init__(self, context):
        self.values = context.values
        self.obj = context.obj
        self.__Y = len(context.attrib)

    def up_arrow(self, e):
        if not e:
            return [i for i in range(self.__Y)]
        else:
            n = self. index_of_object(e[0].name)
            temp = [j for j in range(len(self.values[n])) if self.values[n][j] >= e[0].mu]

            for i in range(1, len(e)):
                n = self. index_of_object(e[i].name)
                temp = [x for x in temp if self.values[n][x] >= e[i].mu]
        return temp

    def index_of_object(self, name):
        for i in range(len(self.obj)):
            if name == self.obj[i]:
                return i
        print("<" + name + ">")
        return -1

    def down_arrow_singleton(self, j):
        """ downArrow for a single attribute (as used in cbo algorithm) """
        return [Element(self.obj[i], self.values[i][j]) for i in range(len(self.values))
                if not self.values[i][j] == 0]

    def extent_of_top(self):
        r = []
        for i in range(len(self.values)):
            largest = self.values[i][0]
            for j in range(len(self.values[i])):
                if largest < self.values[i][j]:
                    largest = self.values[i][j]
            if largest == 0.0:
                largest = 1.0
            r.append(Element(self.obj[i], largest))
        return r

    def top(self):
        """ calculates the top concept of the lattice """
        e = self.extent_of_top()
        i = self.up_arrow(e)
        return Concept(e, i)

    def down_arrow(self, ls):
        """ downArrow for a set """
        if not ls:
            return self.top().extent
        temp = []
        for i in range(len(self.values)):
            m = float('inf')  # some number > 1.0
            for j in range(len(ls)):
                if self.values[i][ls[j]] == 0: 
                    m = float('inf')
                    break
                if self.values[i][ls[j]] < m:
                    m = self.values[i][ls[j]]
            if m != float('inf'):
                temp.append(Element(self.obj[i], m))

        return temp

    def bottom(self):
        """ calculates the bottom concept of the lattice """
        temp = []
        intent = self.up_arrow(temp)
        return Concept(self.down_arrow(intent), intent)

    def canonicity(self, b, j):
        a = b if j in b else b.append(j)
        c = [n for n in self.up_arrow(self.down_arrow(a)) if n not in b]
        return [i for i in range(j) if i in c]