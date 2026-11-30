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
        # Filters out objects with 0 membership degree to keep prints clean
        return [str(e) for e in self.extent if e.mu > 0]

    def to_str_intent(self):
        # Filters out attributes with 0 membership degree to keep prints clean
        return [str(e) for e in self.intent if e.mu > 0]

    def str(self, attrib=None):
        # attrib is kept as an optional argument so your main script doesn't crash,
        # but it is no longer required to look up names.
        return '<{' + ', '.join(self.to_str_ext()) + '}, {' + ', '.join(self.to_str_intent()) + '}>'
