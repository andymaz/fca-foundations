import csv
from typing import List, Tuple, Dict, Union

__author__ = 'Andrei'


class Context:
    """
    Represents a context model based on data read from a CSV file.

    This class is used to manage a context, which consists of a collection of objects, attributes,
    and their associated values. The context can be read from a CSV file, manipulated programmatically,
    and outputted in various formats.

    :ivar obj: List of object names extracted from the CSV file.
    :type obj: List[str]
    :ivar attrib: List of attribute names extracted from the CSV file.
    :type attrib: List[str]
    :ivar values: 2-D array containing the values corresponding to objects and attributes.
    :type values: List[List[float]]
    """

    def __init__(self, infile: str):
        """Initialize the context from a CSV file."""
        self.obj, self.__attrib, self.__values = self.read(infile)

    @property
    def values(self) -> List[List[float]]:
        return self.__values

    @values.setter
    def values(self, values: List[List[float]]):
        self.__values = values

    @property
    def attrib(self) -> List[str]:
        return self.__attrib

    @staticmethod
    def read(infile: str) -> Tuple[List[str], List[str], List[List[float]]]:
        """
        Reads a CSV context file and returns a tuple:
        (objects, attributes, values).
        First row is assumed to contain attribute names (first column is object header).
        """
        with open(infile, 'r', newline='') as f:
            reader = csv.reader(f)
            attrib = next(reader)[1:]  # skip first column header
            obj, values = [], []

            for row in reader:
                if not row:
                    continue  # skip empty lines
                obj.append(row[0])
                values.append([float(v) for v in row[1:]])

        return obj, attrib, values

    @staticmethod
    def print_list(ls: List[Union[str, int, float]]):
        """Print a list in a single row with fixed width formatting."""
        print(''.join(f'{l:>5}' for l in ls))

    @staticmethod
    def print_matrix(m: List[List[float]]):
        """Print a 2-D list (matrix) nicely formatted."""
        for row in m:
            for c in row:
                if c in (0, 1):
                    print(f'{c:>5.0f}', end='')
                else:
                    print(f'{c:>5.1f}', end='')
            print()

    def __str__(self) -> str:
        """Return a nicely formatted string representation of the context."""
        lines = ['{:>5}'.format('') + ''.join(f'{a:>5}' for a in self.attrib)]
        for o, row in zip(self.obj, self.values):
            line = f'{o:>5}' + ''.join(f'{c:>5.0f}' if c in (0, 1) else f'{c:>5.1f}' for c in row)
            lines.append(line)
        return '\n'.join(lines)

    def to_dic(self) -> Dict[Tuple[str, str], float]:
        """
        Return the context as a dictionary mapping:
        (object, attribute) -> value
        """
        return {
            (o, a): self.__values[i][j]
            for i, o in enumerate(self.obj)
            for j, a in enumerate(self.attrib)
        }


def main():
    c = Context('../../data/bel.csv')
    print(c)

if __name__ == '__main__':
    main()