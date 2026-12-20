import csv

__author__ = 'Andrei'


class Context(object):
    """Fuzzy formal context K = (X, Y, I) loaded from a CSV incidence table."""

    def __init__(self, infile):
        self.obj, self.__attrib, self.__values = self.read(infile)

    @property
    def values(self):
        return self.__values

    @values.setter
    def values(self, values):
        self.__values = values

    @property
    def attrib(self):
        return self.__attrib

    @staticmethod
    def read(infile):
        """
        Parse a CSV fuzzy context table where row 0 lists attributes (first cell blank)
        and each subsequent row begins with an object identifier followed by degrees in.
        """
        with open(infile, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader, None)
            if header is None:
                raise ValueError(f"Context file '{infile}' is empty.")

            attrib = [a.strip() for a in header[1:]]
            obj = []
            values = []

            for row_idx, row in enumerate(reader, start=2):
                if not row or all(cell.strip() == '' for cell in row):
                    continue
                if len(row) - 1 != len(attrib):
                    raise ValueError(
                        f"Row {row_idx} in '{infile}' has {len(row) - 1} entries; "
                        f"expected {len(attrib)}."
                    )

                obj.append(row[0].strip())
                parsed_row = []
                for cell in row[1:]:
                    val = float(cell)
                    if not (0.0 <= val <= 1.0):
                        raise ValueError(
                            f"Incidence degree {val} on row {row_idx} lies outside [0, 1]."
                        )
                    parsed_row.append(val)
                values.append(parsed_row)

        return obj, attrib, values

    @staticmethod
    def _format_degree(val):
        """Render boundary degrees 0 and 1 as integers and intermediate values to 1 d.p."""
        if val == 0.0 or val == 1.0:
            return f"{val:>5.0f}"
        return f"{val:>5.1f}"

    @staticmethod
    def print_list(ls):
        """Print a sequence of labels or values in fixed-width columns."""
        print(''.join(f"{item:>5}" for item in ls))

    @staticmethod
    def print_matrix(matrix):
        """Print a 2D incidence matrix using standard fuzzy context formatting."""
        for row in matrix:
            print(''.join(Context._format_degree(val) for val in row))

    def __str__(self):
        header = f"{' ':>5}" + ''.join(f"{a:>5}" for a in self.attrib) + '\n'
        body = []
        for obj_name, row in zip(self.obj, self.values):
            formatted_cells = ''.join(self._format_degree(val) for val in row)
            body.append(f"{obj_name:>5}{formatted_cells}\n")
        return header + ''.join(body)

    def to_dic(self):
        """Return the incidence relation I as a dictionary keyed by (object, attribute)."""
        return {
            (obj_name, attr_name): self.__values[i][j]
            for i, obj_name in enumerate(self.obj)
            for j, attr_name in enumerate(self.attrib)
        }
