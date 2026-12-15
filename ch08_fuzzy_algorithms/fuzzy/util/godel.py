from util.concept import Concept
from util.element import Element


class Util(object):
    def __init__(self, context):
        self.values = context.values
        self.obj = context.obj
        self.attrib = context.attrib
        self.__X = len(context.obj)
        self.__Y = len(context.attrib)

    @staticmethod
    def residuum(a, b):
        """Gödel residuum operator (a -> b)"""
        return 1.0 if a <= b else b

    def index_of_object(self, name):
        try:
            return self.obj.index(name)
        except ValueError:
            return -1

    def up_arrow(self, e):
        fuzzy_intent = []
        e_lookup = {element.name: element.mu for element in e}

        for j in range(self.__Y):
            min_val = 1.0

            for i in range(self.__X):
                A_x = e_lookup.get(self.obj[i], 0.0)
                context_val = self.values[i][j]
                res = self.residuum(A_x, context_val)

                if res < min_val:
                    min_val = res

            fuzzy_intent.append(Element(self.attrib[j], min_val))

        return fuzzy_intent

    def down_arrow(self, fuzzy_intent):
        fuzzy_extent = []
        intent_lookup = {element.name: element.mu for element in fuzzy_intent}

        for i in range(self.__X):
            min_val = 1.0

            for j in range(self.__Y):
                B_y = intent_lookup.get(self.attrib[j], 0.0)
                context_val = self.values[i][j]
                res = self.residuum(B_y, context_val)

                if res < min_val:
                    min_val = res

            fuzzy_extent.append(Element(self.obj[i], min_val))

        return fuzzy_extent

    def down_arrow_fuzzy_singleton(self, j, v):
        fuzzy_extent = []

        for i in range(self.__X):
            context_val = self.values[i][j]
            res = self.residuum(v, context_val)
            fuzzy_extent.append(Element(self.obj[i], res))

        return fuzzy_extent

    def top(self):
        full_extent = [Element(name, 1.0) for name in self.obj]
        intent = self.up_arrow(full_extent)
        extent = self.down_arrow(intent)
        return Concept(extent, intent)

    def bottom(self):
        full_intent = [Element(name, 1.0) for name in self.attrib]
        extent = self.down_arrow(full_intent)
        intent = self.up_arrow(extent)
        return Concept(extent, intent)

