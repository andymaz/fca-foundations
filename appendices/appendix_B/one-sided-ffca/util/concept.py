class Concept(object):
    """Formal concept <A, B> pairing a sparse fuzzy extent A with a crisp intent B."""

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
        return [str(e) for e in self.extent]

    def to_str_intent(self, attrib):
        return [str(attrib[e]) for e in self.intent]

    def str(self, attrib):
        """Format as <{x1/mu1, ...}, {y1, ...}> using attribute labels from attrib."""
        ext_str = ', '.join(self.to_str_ext())
        int_str = ', '.join(self.to_str_intent(attrib))
        return f"<{{{ext_str}}}, {{{int_str}}}>"

    def __eq__(self, other):
        """Order-independent equality over fuzzy extent and crisp intent."""
        if not isinstance(other, Concept):
            return NotImplemented
        return (
            len(self.extent) == len(other.extent)
            and set(self.intent) == set(other.intent)
            and all(elem in other.extent for elem in self.extent)
        )

    def __repr__(self):
        return f"Concept(extent={self.__extent!r}, intent={self.__intent!r})"
