import math


class Element(object):
    r"""Fuzzy set element pairing an identifier with membership degree \mu \in [0, 1]."""

    def __init__(self, name, mu):
        self.__name = name
        self.__mu = float(mu)

    def __str__(self):
        if math.isclose(self.__mu, 1.0, abs_tol=1e-9):
            return f'{self.__name}'
        return f'{self.__name}/{self.__mu}'

    def equals(self, e):
        r"""Tolerance-based equality check to prevent IEEE 754 float mismatch."""
        return (
            isinstance(e, Element)
            and e.name == self.__name
            and math.isclose(e.mu, self.__mu, abs_tol=1e-9)
        )

    def __eq__(self, other):
        return self.equals(other)

    def __hash__(self):
        return hash((self.__name, round(self.__mu, 9)))

    @property
    def name(self):
        return self.__name

    @property
    def mu(self):
        return self.__mu
