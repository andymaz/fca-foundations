class Element(object):
    """Sparse representation of a fuzzy set entry x/mu, where mu in (0, 1]."""

    def __init__(self, name, mu):
        self.__name = name
        self.__mu = float(mu)

    def __str__(self):
        if self.__mu == 1.0:
            return f"{self.__name}"
        return f"{self.__name}/{self.__mu}"

    def __repr__(self):
        return f"Element({self.__name!r}, {self.__mu!r})"

    def __eq__(self, other):
        if not isinstance(other, Element):
            return NotImplemented
        return self.__name == other.name and self.__mu == other.mu

    def equals(self, e):
        """Retained for backwards compatibility; prefer standard '==' comparisons."""
        return isinstance(e, Element) and self.__name == e.name and self.__mu == e.mu

    @property
    def name(self):
        return self.__name

    @property
    def mu(self):
        return self.__mu
