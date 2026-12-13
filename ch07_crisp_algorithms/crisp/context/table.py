import csv

__author__ = 'Andrei'


class Context(object):

    def __init__(self, infile):
        self.__context = (self.obj, self.attrib, self.values) = self.read(infile)
        # self.obj  = obj
        # self.__attrib= attrib
        # self.__values = matrix

    @property
    def context(self):
        return self.__context

    @staticmethod
    def read(infile):
        """ This Method reads context from
        a file and returns objects,
        attributes values tuple """
        with open(infile, 'r') as f:
            line = csv.reader(f)

            attrib = next(line)[1:]
            values = []
            obj = []
            for r in line:
                if line:
                    obj.append(r[0])
                    row = [int(c) for c in r[1:]]
                    values.append(row)

        return obj, attrib, values

    @staticmethod
    def print_list(ls):
        """ This method prints a list """
        for l in ls:
            print('%5s' % l, end='')
        print()

    @staticmethod
    def print_matrix(m):
        """ This method prints a matrix """
        for r in m:
            for c in r:
                print(f'c:>5', end='')
            print()

    def __str__(self):
        temp = f'{" ":>5}'
        for a in self.attrib:
            temp += f'{a:>5}'
        temp += '\n'
        i = 0
        for r in self.values:
            temp += f'{self.obj[i]:>5}'
            i += 1
            for c in r:
                if c == 0 or c == 1:
                    temp += f'{c:>5.0f}'
                else:
                    temp += f'{c:>5.1f}'
            temp += '\n'
        return temp

    def to_dic(self):
        table = {}
        for c, i in enumerate(self.obj):
            for r, j in enumerate(self.attrib):
                table[(i, j)] = self.values[c][r]
        return table

