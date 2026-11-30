class Concept(object):

    def __init__(self, extent, intent, g, m):
        self.__extent = extent
        self.__intent = intent
        self.__g = g
        self.__m = m

    def __str__(self):
        # Map indices in __extent and __intent to actual names in __g and __m
        extent = ','.join(str(self.__g[i]) for i in self.__extent)
        intent = ','.join(str(self.__m[j]) for j in self.__intent)
        return f"<{{{extent}}}, {{{intent}}}>"