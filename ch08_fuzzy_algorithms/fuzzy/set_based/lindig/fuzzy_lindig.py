from collections import deque
import math
from pathlib import Path

from context.table import Context
from util.concept import Concept
from util.fuzzyOps import FuzzyOp
from util.lukasiewicz import Lukasiewicz
# from util.godel import Util as Godel  # Alternative residuated logic


class FuzzyLindig:
    """
    Fuzzy Lindig algorithm for a finite chain of truth degrees.

    Starts at the top concept and discovers lower neighbours by raising
    one intent degree to its next value in the lattice, then taking the
    intent/extent closure. Concepts are visited once; neighbour links are
    stored as (lower concept, upper concept).
    """

    EPSILON = 1e-9

    def __init__(self, logic_util, L):
        self.u = logic_util
        self.fs = FuzzyOp(logic_util)
        self.obj = logic_util.obj
        self.attrib = logic_util.attrib
        self.L = sorted(set(float(v) for v in L))

        if not self.L:
            raise ValueError("The truth-degree lattice L cannot be empty.")
        if self.L[0] != 0.0 or self.L[-1] != 1.0:
            raise ValueError("L should contain both 0 and 1.")

        self.concepts = []
        self.edges = []

    def _degree(self, name, intent):
        return self.fs.find_mu(name, intent)

    def _next_degree(self, value):
        """Return the next lattice degree strictly above value, or None."""
        for degree in self.L:
            if degree > value and not math.isclose(
                degree, value, rel_tol=0.0, abs_tol=self.EPSILON
            ):
                return degree
        return None

    def _intent_signature(self, intent):
        """Stable key for comparing closed intents, independent of list order."""
        return tuple(
            round(self._degree(name, intent), 10)
            for name in self.attrib
        )

    def _concept_from_intent(self, intent):
        extent = self.u.down_arrow(intent)
        closed_intent = self.u.up_arrow(extent)
        return Concept(extent, closed_intent)

    def gen(self, intent, j):
        """
        Gen(B,j): raise B(y_j) to its next truth degree and close it.
        Returns the closed concept (extent, intent).
        """
        raised = []
        for name in self.attrib:
            mu = self._degree(name, intent)
            if name == self.attrib[j]:
                next_mu = self._next_degree(mu)
                if next_mu is None:
                    next_mu = mu
                mu = next_mu
            raised.append(self._make_element(name, mu))

        return self._concept_from_intent(raised)

    @staticmethod
    def _make_element(name, mu):
        # Keep Element imported through the same project module as the
        # existing operators; this avoids assuming Concept's internals.
        from util.element import Element
        return Element(name, mu)

    def lower_neighbours(self, concept):
        """
        Return lower-neighbour concepts using the R-set duplicate-prevention
        test described in the fuzzy Lindig algorithm.
        """
        intent = concept.intent
        neighbours = []
        R = {
            name for name in self.attrib
            if self._degree(name, intent) < 1.0
            and not math.isclose(
                self._degree(name, intent), 1.0,
                rel_tol=0.0, abs_tol=self.EPSILON
            )
        }

        for j, name_j in enumerate(self.attrib):
            current = self._degree(name_j, intent)
            if current >= 1.0 or math.isclose(
                current, 1.0, rel_tol=0.0, abs_tol=self.EPSILON
            ):
                continue

            candidate = self.gen(intent, j)
            new_intent = candidate.intent

            # U contains attributes other than j whose intent degree rose.
            U = {
                name_h for name_h in self.attrib
                if name_h != name_j
                and self._degree(name_h, new_intent)
                    > self._degree(name_h, intent)
                and not math.isclose(
                    self._degree(name_h, new_intent),
                    self._degree(name_h, intent),
                    rel_tol=0.0, abs_tol=self.EPSILON
                )
            }

            if U.intersection(R):
                # Another still-available attribute also generates this
                # closure, so reject this candidate and mark j as tested.
                R.discard(name_j)
            else:
                # Avoid numerical/list-representation duplicates locally.
                sig = self._intent_signature(new_intent)
                if all(self._intent_signature(n.intent) != sig
                       for n in neighbours):
                    neighbours.append(candidate)

        return neighbours

    def generate(self):
        """Generate all concepts and cover links from the top concept."""
        self.concepts = []
        self.edges = []

        top = self.u.top()
        queue = deque([top])
        seen = {self._intent_signature(top.intent)}
        self.concepts.append(top)

        while queue:
            upper = queue.popleft()

            for lower in self.lower_neighbours(upper):
                lower_sig = self._intent_signature(lower.intent)

                # Store cover relation (lower, upper), even if concept
                # has already been discovered from another upper node.
                edge_sig = (
                    lower_sig,
                    self._intent_signature(upper.intent)
                )
                if not any(
                    (self._intent_signature(a.intent),
                     self._intent_signature(b.intent)) == edge_sig
                    for a, b in self.edges
                ):
                    self.edges.append((lower, upper))

                if lower_sig not in seen:
                    seen.add(lower_sig)
                    self.concepts.append(lower)
                    queue.append(lower)

        return self.concepts, self.edges

    def get_concepts(self):
        return self.concepts

    def get_edges(self):
        return self.edges


if __name__ == "__main__":
    # Resolve the project input path first; fall back to bel.csv next to
    # this script for convenient standalone use.
    project_csv = Path(__file__).resolve().parents[2] / "io" / "bel.csv"
    local_csv = Path(__file__).resolve().parent / "bel.csv"
    csv_path = project_csv if project_csv.exists() else local_csv

    ctx = Context(csv_path)
    logic = Lukasiewicz(ctx)
    L = [0.0, 0.5, 1.0]

    lindig = FuzzyLindig(logic, L)
    concepts, edges = lindig.generate()

    print("Concepts:")
    for i, concept in enumerate(concepts):
        print(f"{i:2}) {concept.str()}")

    print(f"\nTotal concepts: {len(concepts)}")
    print(f"Total cover links: {len(edges)}")
    print("\nLinks (lower -> upper):")
    for lower, upper in edges:
        print(f"{lower.str()} -> {upper.str()}")
