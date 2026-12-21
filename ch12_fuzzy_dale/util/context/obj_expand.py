from table import Context


class Expand:
    """
    Expands a fuzzy context into a binary context.
    Each membership level generates a new object representation.
    """
    def __init__(self, context: Context):
        self.context = context
        objects, values = self.expand()
        self.obj = objects
        self.attrib = context.attrib
        self.val = values

    def value(self, row_index, threshold):
        """Convert a fuzzy row into a binary row using a threshold."""
        row_values = self.context.values[row_index]
        return [0 if threshold > row_values[col] else 1 for col in range(len(self.context.attrib))]

    def row(self, row_index, existing_objects):
        """Generate expanded objects and rows for a single context row."""
        obj_result = []
        val_result = []
        base_object = self.context.obj[row_index]
        row_values = self.context.values[row_index]

        for col in range(len(row_values)):
            membership = row_values[col]
            if membership == 0:
                continue

            new_object = base_object if membership == 1.0 else f"{base_object}/{membership}"

            if new_object not in existing_objects + obj_result:
                obj_result.append(new_object)
                val_result.append(self.value(row_index, membership))

        return obj_result, val_result

    def expand(self):
        """Expand the full context."""
        objects = []
        values = []
        for row_index in range(len(self.context.obj)):
            new_objects, new_values = self.row(row_index, objects)
            objects.extend(new_objects)
            values.extend(new_values)
        return objects, values

    def __str__(self):
        """Pretty-print the expanded context."""
        output = f'{" ":>6}'
        for attr in self.attrib:
            output += f"{attr:>5}"
        output += "\n"

        for i, row in enumerate(self.val):
            output += f"{self.obj[i]:>6}"
            for value in row:
                output += f"{value:>5}"
            output += "\n"
        return output

    def to_file(self, filename):
        """Export expanded context to CSV."""
        with open(filename, "w") as out_file:
            out_file.write("")
            for attr in self.attrib:
                out_file.write("," + attr)
            out_file.write("\n")

            for i, row in enumerate(self.val):
                out_file.write(str(self.obj[i]))
                for value in row:
                    out_file.write("," + str(value))
                out_file.write("\n")


def main():
    context = Context('../../data/bel.csv')
    xd = Expand(context)
    print(xd)

if __name__ == "__main__":
    main()
