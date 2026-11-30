class Concept(object):
    def __init__(self, extent, intent):
        self.__extent = extent
        self.__intent = intent

    @property
    def extent(self):
        return self.__extent

    @property
    def intent(self):
        return self.__intent

    def to_str_ext(self):
        return [e.__str__() for e in self.extent]

    def to_str_intent(self, attrib):
        return [str(attrib[e]) for e in self.intent]

    def to_str_extent(self, objects):
        return [str(objects[e]) for e in self.extent]

    def str(self, objects, attrib):
        return '<{' + ', '.join(self.to_str_extent(objects)) + '}, ' \
                                                               '{' + ', '.join(self.to_str_intent(attrib)) + '}>'
