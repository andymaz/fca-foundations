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
        """Convert extent elements to strings."""
        return [str(e) for e in self.extent]

    def to_str_intent(self, attrib):
        """Convert intent indices to attribute names."""
        return [str(attrib[e]) for e in self.intent]

    def to_str_extent(self, objects):
        """Convert extent elements to their string representations."""
        return [str(e) for e in self.extent]

    def str(self, objects, attrib):
        """Return the concept as a formatted string."""
        extent_str = ', '.join(self.to_str_extent(objects))
        intent_str = ', '.join(self.to_str_intent(attrib))

        return '<{' + extent_str + '}, {' + intent_str + '}>'