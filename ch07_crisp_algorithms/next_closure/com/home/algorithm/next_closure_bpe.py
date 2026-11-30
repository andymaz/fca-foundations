from context.table import Context
from util.util import Util
from util.concept import Concept


class NextClosureBPE:

    def __init__(self, util: Util, g, m):
        self.util = util
        self.context = util.context
        self.__g = g
        self.__m = m
        self.n = len(m)
        self.count = 1

        # Precompute prefix masks. self.masks[i] has 1s for bits 0 to i-1.
        # mask for i=0 is 0.
        self.masks = [0] * (self.n + 1)
        for i in range(1, self.n + 1):
            self.masks[i] = self.masks[i - 1] | (1 << (i - 1))

    def bit_to_set(self, bitmask: int) -> set:
        """Helper to convert an integer bitmask back to a standard index set."""
        return {j for j in range(self.n) if (bitmask & (1 << j))}

    def closure(self, intent_mask: int) -> int:
        r"""Computes intent'' = (extent(intent))' using bitwise operations."""
        # Convert the active bits to a list of index positions to reuse your down_arrow
        intent_list = [j for j in range(self.n) if (intent_mask & (1 << j))]

        extent = self.util.down_arrow(intent_list) if intent_list else list(range(len(self.__g)))

        # Convert up_arrow's returned attributes back into a consolidated bitmask integer
        result_mask = 0
        for attr_idx in self.util.up_arrow(extent):
            result_mask |= (1 << attr_idx)
        return result_mask

    def oplus(self, A_mask: int, i: int) -> int:
        r"""Computes A [+] i = ((A \cap M_{i-1}) \cup e_i)'' using fast bitwise logic."""
        # Isolate prefix bits using our precomputed mask and inject the i-th bit
        prefix_mask = (A_mask & self.masks[i]) | (1 << i)
        return self.closure(prefix_mask)

    def lectic_less(self, A_mask: int, B_mask: int, i: int) -> bool:
        r"""Checks if A <_i B using direct bitwise mask comparisons."""
        # Check if the i-th bit is 0 in A and 1 in B
        if not ((A_mask & (1 << i)) == 0 and (B_mask & (1 << i)) != 0):
            return False

        # Verify the prefix bits match exactly up to index i-1
        return (A_mask & self.masks[i]) == (B_mask & self.masks[i])

    def generate_all(self):
        """Generates all formal concepts using Bit-Parallel Next-Closure in lectic order."""
        # Initial closure: closure of empty set (0 mask)
        A_mask = self.closure(0)

        # M represents the complete set of attributes (all n bits set to 1)
        M_mask = (1 << self.n) - 1

        # Output the very first concept
        intent_set = self.bit_to_set(A_mask)
        extent = self.util.down_arrow(list(intent_set)) if intent_set else list(range(len(self.__g)))
        print(f'{self.count:2}) {Concept(extent, sorted(list(intent_set)), self.__g, self.__m)}')
        self.count += 1

        # Bit-Parallel Ganter's Next-Closure main loop
        while A_mask != M_mask:
            for i in range(self.n - 1, -1, -1):  # From n-1 down to 0
                B_mask = self.oplus(A_mask, i)
                if self.lectic_less(A_mask, B_mask, i):
                    A_mask = B_mask

                    # Convert the target bitmask back to a list structure to print via Concept
                    intent_set = self.bit_to_set(A_mask)
                    extent = self.util.down_arrow(list(intent_set)) if intent_set else list(range(len(self.__g)))
                    print(f'{self.count:2}) {Concept(extent, sorted(list(intent_set)), self.__g, self.__m)}')
                    self.count += 1
                    break


if __name__ == '__main__':
    fileName = "../data/sample.csv"
    ctx = Context(fileName)
    util = Util(ctx)

    next_closure = NextClosureBPE(util, ctx.obj, ctx.attrib)
    next_closure.generate_all()
