from util.fuzzyOps import FuzzyOp
from context.table import Context

from util.concept import Concept
#from util.godel import Util # Use this for the Godel implementation
from util.lukasiewicz import Lukasiewicz  # Use this for the Lukasiewicz implementation

class CBO_BK(object):
    def __init__(self, context, L):
        self.obj = context.obj
        self.attrib = context.attrib
        self.__Y = len(context.attrib)
        self._count = 1
        self.fs = FuzzyOp(context)
        self.u = Lukasiewicz(context)
        # Store non-zero scale values of your lattice L sorted (e.g., [0.5, 1.0])
        self.L_elements = sorted([v for v in L if v > 0])

    @property
    def count(self):
        return self._count

    def generate_from(self, c, y):
        """
        c: Concept where both c.extent and c.intent are lists of Element objects.
        y: The current crisp attribute column index boundary.
        """
        print('{0:>5}) {1}'.format(self._count, c.str(self.attrib)))
        self._count += 1

        if y >= self.__Y:
            return

        for j in range(y, self.__Y):
            # Iterate through all non-zero truth degrees in the lattice L
            for v in self.L_elements:

                # Check if the parent intent already meets or exceeds membership degree v at attribute j
                current_mu = self.fs.find_mu(self.attrib[j], c.intent)
                if current_mu >= v:
                    continue

                # 1. Compute the down-arrow for the fuzzy singleton attribute set {v / j}
                da = self.u.down_arrow_fuzzy_singleton(j, v)

                # 2. Complete the fuzzy intersection with the parent extent
                e1 = self.fs.intersection(c.extent, da)

                # 3. Compute the full closed fuzzy intent using the up-arrow operator
                i1 = self.u.up_arrow(e1)

                # 4. Bělohlávek's 2-sided Canonicity Test:
                # The membership values for all attributes strictly BEFORE index 'j' must remain identical.
                is_canonical = True
                for k in range(j):
                    parent_mu = self.fs.find_mu(self.attrib[k], c.intent)
                    new_mu = self.fs.find_mu(self.attrib[k], i1)
                    if parent_mu != new_mu:
                        is_canonical = False
                        break

                # If it passes the test, recursively branch into the child concept
                if is_canonical:
                    self.generate_from(Concept(e1, i1), (j + 1))


def run_cbo_bk():
    c = Context('../data/bel.csv')
    u = Lukasiewicz(c)

    # Define your residuated lattice elements from your dataset [0, 0.5, 1]
    L = [0.0, 0.5, 1.0]

    # Pass context and lattice elements to the 2-sided algorithm
    cbo = CBO_BK(c, L)

    # Calculate the top concept closure properly using 2-sided properties
    t = u.top()
    cbo.generate_from(t, 0)


if __name__ == '__main__':
    run_cbo_bk()

