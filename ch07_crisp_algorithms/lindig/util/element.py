class Element(object):
    def __init__(self, name, mu):
        self.__name = name
        self.__mu = mu

    def __str__(self):
        if self.__mu == 1.0:
            return '{}'.format(self.__name)
        else:
            return '{}/{}'.format(self.__name, self.__mu)

    def equals(self, e):
        return e.name.equals(self.__name) and e.mu == self.__mu

    @property
    def name(self):
        return self.__name

    @property
    def mu(self):
        return self.__mu

