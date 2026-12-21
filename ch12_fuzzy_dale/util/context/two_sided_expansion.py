from table import Context


class TwoSidedExpand:
    """Two-sided α-cut expansion of a fuzzy context."""

    def __init__(self, context: Context):
        self.context = context
        self.obj_levels, self.attrib_levels = self._collect_levels()
        self.obj, self.attrib, self.val = self.expand()

    def _collect_levels(self):
        """Collect distinct non-zero levels for objects and attributes."""
        obj_levels = []
        for r, row in enumerate(self.context.values):
            levels = sorted(set(v for v in row if v > 0))
            obj_levels.append(levels)

        attrib_levels = []
        for c in range(len(self.context.attrib)):
            levels = sorted(set(self.context.values[r][c]
                                for r in range(len(self.context.obj)) if self.context.values[r][c] > 0))
            attrib_levels.append(levels)
        return obj_levels, attrib_levels

    def expand(self):
        """Perform two-sided expansion."""
        expanded_objects = []
        expanded_attributes = []
        expanded_values = []

        # Create expanded attributes
        for c, a in enumerate(self.context.attrib):
            for beta in self.attrib_levels[c]:
                expanded_attributes.append(f"{a}/{beta}")

        # Create expanded objects
        for r, g in enumerate(self.context.obj):
            for alpha in self.obj_levels[r]:
                new_obj = f"{g}/{alpha}"
                row = []
                # Fill binary row for all expanded attributes
                for c, a in enumerate(self.context.attrib):
                    for beta in self.attrib_levels[c]:
                        row.append(1 if self.context.values[r][c] >= max(alpha, beta) else 0)
                expanded_objects.append(new_obj)
                expanded_values.append(row)

        return expanded_objects, expanded_attributes, expanded_values

    def __str__(self):
        temp = f'{" ":>8}'
        for a in self.attrib:
            temp += f"{a:>7}"
        temp += "\n"
        for i, row in enumerate(self.val):
            temp += f"{self.obj[i]:>8}"
            for v in row:
                temp += f"{v:>7}"
            temp += "\n"
        return temp

    def to_file(self, filename):
        with open(filename, "w") as f:
            f.write("," + ",".join(self.attrib) + "\n")
            for i, row in enumerate(self.val):
                f.write(self.obj[i] + "," + ",".join(str(v) for v in row) + "\n")


def main():
    context = Context("../../data/bel.csv")
    exp = TwoSidedExpand(context)
    exp.to_file("../../data/bel_expanded.csv")
    print(exp)


if __name__ == "__main__":
    main()