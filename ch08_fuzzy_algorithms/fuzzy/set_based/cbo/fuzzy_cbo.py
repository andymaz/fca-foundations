import math
from context.table import Context
from util.concept import Concept
from util.fuzzyOps import FuzzyOp
from util.lukasiewicz import Lukasiewicz
# from util.godel import Util as Godel  # Alternative residuated logic


class FuzzyCBO:
    r"""
    Two-sided Fuzzy Close-by-One (FCbO) algorithm over a complete residuated lattice L.
    Traverses attribute-degree pairs (j, v) \in M \times (L \setminus \{0\}) in lectic order.
    """

    def __init__(self, logic_util, L):
        self.u = logic_util
        self.fs = FuzzyOp(logic_util)
        self.obj = logic_util.obj
        self.attrib = logic_util.attrib
        self.L_elements = sorted(v for v in L if v > 0)
        # Flattened linear sequence of (attribute_index, truth_degree) pairs
        self.pairs = [
            (j, v)
            for j in range(len(self.attrib))
            for v in self.L_elements
        ]
        self.count = 1
        self.concepts = []
        # Canonical concept signatures prevent the same closed pair from
        # being printed/generated through different attribute-degree paths.
        self._seen_concepts = set()

    @staticmethod
    def canonical_prefix(old_intent, new_intent, j, v, attrib_names, fs):
        r"""
        Canonicity test: verifies that no pair (k, w) strictly preceding (j, v)
        in lectic order has gained membership in new_intent compared to old_intent.
        """
        for k in range(j + 1):
            old_mu = fs.find_mu(attrib_names[k], old_intent)
            new_mu = fs.find_mu(attrib_names[k], new_intent)

            if k < j:
                # All attributes strictly before index j must remain unchanged
                if not math.isclose(old_mu, new_mu, abs_tol=1e-9):
                    return False
            else:
                # At attribute j, new_mu must not jump beyond target degree v
                if new_mu > v and not math.isclose(new_mu, v, abs_tol=1e-9):
                    return False
        return True

    @staticmethod
    def _signature(extent, intent, obj_names, attrib_names):
        # Use fixed name order and rounded degrees to avoid float-noise duplicates.
        return (
            tuple(round(FuzzyOp.find_mu(name, extent), 10) for name in obj_names),
            tuple(round(FuzzyOp.find_mu(name, intent), 10) for name in attrib_names),
        )

    def get_concepts(self):
        return self.concepts

    def generate_from(self, extent, intent, pair_idx):
        r"""Depth-first recursive generation of canonical fuzzy formal concepts."""
        signature = self._signature(extent, intent, self.obj, self.attrib)
        if signature in self._seen_concepts:
            return
        self._seen_concepts.add(signature)

        concept = Concept(extent, intent)
        self.concepts.append(concept)
        print(f'{self.count:2}) {concept.str()}')
        self.count += 1

        for idx in range(pair_idx, len(self.pairs)):
            j, v = self.pairs[idx]

            # Skip if parent intent already satisfies attribute j to at least degree v
            current_mu = self.fs.find_mu(self.attrib[j], intent)
            if current_mu >= v or math.isclose(current_mu, v, abs_tol=1e-9):
                continue

            # Compute closure: A_new = A \cap \{v / m_j\}^\downarrow, B_new = (A_new)^\uparrow
            down_jv = self.u.down_arrow_fuzzy_singleton(j, v)
            new_extent = self.fs.intersection(extent, down_jv)
            new_intent = self.u.up_arrow(new_extent)

            # Recurse only if the prefix preceding (j, v) remains canonical
            if self.canonical_prefix(intent, new_intent, j, v, self.attrib, self.fs):
                self.generate_from(new_extent, new_intent, idx + 1)


if __name__ == "__main__":
    from pathlib import Path

    # Resolve path relative to this script so it works from any working directory
    csv_path = Path(__file__).resolve().parents[2] / "io" / "bel.csv"
    ctx = Context(csv_path)
    logic = Lukasiewicz(ctx)
    L = [0.0, 0.5, 1.0]

    fcbo = FuzzyCBO(logic, L)
    top = logic.top()
    fcbo.generate_from(top.extent, top.intent, 0)
