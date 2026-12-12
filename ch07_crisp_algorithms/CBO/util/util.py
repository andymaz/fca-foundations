from util.concept import Concept

class Util:

    def __init__(self, table):
        self.obj_names = table.obj
        self.attrib_names = table.attrib
        self.context = table.values
        self.obj = list(range(len(table.obj)))
        self.attrib = list(range(len(table.attrib)))

    def up_arrow(self, objects):
        if not objects:
            return self.attrib.copy()
        return [
            m for m in self.attrib
            if all(self.context[g][m] == 1 for g in objects)
        ]

    def down_arrow(self, attributes):
        if not attributes:
            return self.obj.copy()
        return [
            g for g in self.obj
            if all(self.context[g][m] == 1 for m in attributes)
        ]

    def down_arrow_singleton(self, j):
        return [g for g in self.obj if self.context[g][j] == 1]

    def top(self):
        """Compute the top concept of the lattice."""
        e = self.obj.copy()
        i = self.up_arrow(e)
        return Concept(e, i)