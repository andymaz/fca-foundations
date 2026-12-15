import csv

__author__ = 'Andrei'


class Context:

    def __init__(self, infile):
        # Use single underscore for protected attributes
        self.obj, self._attrib, self._values = self.read(infile)

    @property
    def values(self):
        return self._values

    @values.setter
    def values(self, values):
        self._values = values

    @property
    def attrib(self):
        return self._attrib

    @staticmethod
    def read(infile):
        r"""Reads context from a file and returns objects, attributes, and values."""
        with open(infile, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)

            try:
                attrib = next(reader)[1:]
            except StopIteration:
                return [], [], []

            values = []
            obj = []

            for row in reader:
                if not row:  # Safely skip empty rows
                    continue
                obj.append(row[0])
                # Convert safely, defaulting to 0.0 if parsing fails
                parsed_row = []
                for cell in row[1:]:
                    try:
                        parsed_row.append(float(cell))
                    except ValueError:
                        parsed_row.append(0.0)
                values.append(parsed_row)

        return obj, attrib, values

    def __str__(self):
        # Build headers
        lines = [f'{" ":>5}' + ''.join(f'{a:>5}' for a in self.attrib)]

        # Build rows using zip for clean iteration
        for name, row in zip(self.obj, self.values):
            row_str = f'{name:>5}'
            for val in row:
                fmt = '>5.0f' if val in (0, 1) else '>5.1f'
                row_str += f'{val:{fmt}}'
            lines.append(row_str)

        return '\n'.join(lines) + '\n'

    def to_dic(self):
        """Converts matrix into a coordinate-mapped dictionary."""
        return {
            (obj_name, attr_name): self._values[r_idx][c_idx]
            for r_idx, obj_name in enumerate(self.obj)
            for c_idx, attr_name in enumerate(self.attrib)
        }
