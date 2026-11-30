import itertools
from util.concept import Concept
from context.table import Context
from util.util import Util


class Alt_CC:
    def __init__(self, context, u):
        self.util = u
        obj, att, val = context
        self.object = obj
        self.attrib = att
        self.value = val

    def core(self):
        exd = set()
        for r in self.value:
            b = ''.join([str(i) for i in r])
            exd.add(b)
        return exd

    def core_dual_swapped(self):
        extd = set()
        num_rows = len(self.value)
        num_cols = len(self.attrib) if self.attrib else len(self.value[0])

        # Swap loop indexes directly in memory: columns first, then rows
        for col_idx in range(num_cols):
            b_list = [str(self.value[row_idx][col_idx]) for row_idx in range(num_rows)]
            b = ''.join(b_list)
            extd.add(b)
        return extd

    def cca_optimized(self):
        """
        Calculates all formal concepts using strictly 'core' and 'core_dual_swapped'.
        Bypasses the iterative 'rest' loop completely.
        """
        num_rows = len(self.value)
        num_cols = len(self.attrib) if self.attrib else len(self.value[0])

        # 1. Read your column signatures as dual extent keys
        cd = self.core_dual_swapped()
        dual_masks = [int(col_str, 2) for col_str in cd]

        # 2. Derive all valid structural extents by intersecting column bitmasks
        extents = set()
        extents.add('1' * num_rows)  # The global top extent (all objects)

        for r in range(1, len(dual_masks) + 1):
            for combo in itertools.combinations(dual_masks, r):
                res = combo[0]
                for m in combo[1:]:
                    res &= m
                extents.add(f"{res:0{num_rows}b}")

        # 3. Use the Galois connection to find the closed intent matching each extent
        concepts_list = []
        for ext_str in extents:
            # Locate active objects (rows) in this extent
            active_rows = [i for i, bit in enumerate(ext_str) if bit == '1']

            if not active_rows:
                # Empty extent maps to all attributes
                intent_str = '1' * num_cols
            else:
                # Intersect active object rows to lock down the intent bitstring
                res_intent = None
                for r_idx in active_rows:
                    row_mask = int(''.join(map(str, self.value[r_idx])), 2)
                    if res_intent is None:
                        res_intent = row_mask
                    else:
                        res_intent &= row_mask
                intent_str = f"{res_intent:0{num_cols}b}"

            # Reconstruct the formal Concept maps using indices
            xs = [i for i, bit in enumerate(ext_str) if bit == '1']
            rs = [i for i, bit in enumerate(intent_str) if bit == '1']
            concepts_list.append((xs, rs))

        # 4. Standard print output loop mapping to your helper utilities
        for j, (xs, rs) in enumerate(concepts_list, 1):
            print(f'{j:5})', Concept(xs, rs).str(self.object, self.attrib))


if __name__ == "__main__":
    c = Context("../../io/dav_11.csv")
    u = Util(c)

    cca = Alt_CC(c.context, u)
    cca.cca_optimized()