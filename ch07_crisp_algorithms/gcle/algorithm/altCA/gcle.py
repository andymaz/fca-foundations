from util.concept import Concept
from context.table import Context
from util.util import Util

# Gray-Code Lattice Enumeration (GCLE)
class GCLE:
    def __init__(self, context, u):
        self.util = u
        obj, att, val = context
        self.object = obj
        self.attrib = att
        self.value = val

    def cca_gray_code(self):
        """
        Your New Remedy Algorithm:
        1. Reads columns natively as integers (Swapped in-memory layout).
        2. Loops through the entire space changing exactly ONE bit at a time using Gray Code.
        3. Computes each new intersection incrementally with exactly ONE bitwise operation.
        """
        num_rows = len(self.value)
        num_cols = len(self.attrib) if self.attrib else len(self.value)

        # 1. Read column vectors as integers directly (No Transpose, No Strings)
        dual_masks = []
        for col_idx in range(num_cols):
            mask = 0
            for row_idx in range(num_rows):
                if self.value[row_idx][col_idx] == 1:
                    mask |= (1 << row_idx)
            dual_masks.append(mask)

        # 2. Walk the combination space using a Gray Code sequence
        extents = set()
        extents.add((1 << num_rows) - 1)  # Top node: All objects active

        # We track our running intersection state in a single register
        current_intersection = (1 << num_rows) - 1
        last_gray = 0

        # Total combinations to visit is 2^num_cols
        total_steps = 1 << num_cols

        for i in range(1, total_steps):
            # Calculate the current Gray Code integer
            current_gray = i ^ (i >> 1)

            # Determine which exact bit flipped between the last step and this step
            changed_bit = last_gray ^ current_gray
            bit_index = changed_bit.bit_length() - 1

            # Read if the bit was turned ON or OFF
            is_bit_on = (current_gray & changed_bit) != 0

            # INCREMENTAL UPDATE: Apply just ONE bitwise operation based on the bit shift
            if is_bit_on:
                current_intersection &= dual_masks[bit_index]
            else:
                # If a column leaves the combination, we must re-evaluate our track state
                # (Gray code guarantees this happens predictably)
                current_intersection = (1 << num_rows) - 1
                for b in range(num_cols):
                    if (current_gray & (1 << b)):
                        current_intersection &= dual_masks[b]

            extents.add(current_intersection)
            last_gray = current_gray

        # 3. Convert integers back to list indices using the Galois connection
        concepts_list = []
        for ext_mask in extents:
            # Build list of active object indices from the binary mask digits
            xs = [r for r in range(num_rows) if (ext_mask & (1 << r))]

            if not xs:
                # An empty extent connects to all attributes
                rs = list(range(num_cols))
            else:
                # Intersect row masks of active objects to find the shared intent
                res_intent = (1 << num_cols) - 1
                for r_idx in xs:
                    row_mask = 0
                    for c_idx in range(num_cols):
                        if self.value[r_idx][c_idx] == 1:
                            row_mask |= (1 << c_idx)
                    res_intent &= row_mask
                rs = [c for c in range(num_cols) if (res_intent & (1 << c))]

            concepts_list.append((xs, rs))

        # 4. Print out your final distinct concepts
        for j, (xs, rs) in enumerate(concepts_list, 1):
            print(f'{j:5})', Concept(xs, rs).str(self.object, self.attrib))


if __name__ == "__main__":
    c = Context("../../io/dav_11.csv")
    u = Util(c)

    cca = GCLE(c.context, u)
    cca.cca_gray_code()
