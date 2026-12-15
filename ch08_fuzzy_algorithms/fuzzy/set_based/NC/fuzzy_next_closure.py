import math
from pathlib import Path

from context.table import Context
from util.concept import Concept
from util.element import Element
from util.fuzzyOps import FuzzyOp
from util.lukasiewicz import Lukasiewicz
# from util.godel import Util as Godel  # Alternative residuated logic


class FuzzyNextClosure:
    r"""
    Fuzzy NextClosure algorithm over a finite chain L.
    Enumerates all fuzzy formal concepts in graded lectic order.
    """

    EPSILON = 1e-9

    def __init__(self, logic_util, L):
        self.u = logic_util
        self.fs = FuzzyOp(logic_util)
        self.obj = logic_util.obj
        self.attrib = logic_util.attrib
        self.L_elements = sorted(float(v) for v in L)
        self.count = 1
        self.concepts = []

    def _degrees(self, intent):
        return tuple(self.fs.find_mu(name, intent) for name in self.attrib)

    def _closure(self, fuzzy_intent):
        r"""Computes the Galois closure (B^\downarrow, B^{\downarrow\uparrow})."""
        extent = self.u.down_arrow(fuzzy_intent)
        return self.u.up_arrow(extent), extent

    def _next_intent(self, intent):
        r"""Finds the lectically next closed fuzzy intent after intent."""
        degrees = self._degrees(intent)

        for j in range(len(self.attrib) - 1, -1, -1):
            current = degrees[j]
            higher = [
                v for v in self.L_elements
                if v > current and not math.isclose(v, current, abs_tol=self.EPSILON)
            ]
            if not higher:
                continue

            v_next = higher[0]
            z = [
                Element(
                    name,
                    degrees[i] if i < j else (v_next if i == j else 0.0)
                )
                for i, name in enumerate(self.attrib)
            ]
            candidate, extent = self._closure(z)
            candidate_degrees = self._degrees(candidate)

            if (
                all(
                    math.isclose(candidate_degrees[i], degrees[i], abs_tol=self.EPSILON)
                    for i in range(j)
                )
                and candidate_degrees[j] > degrees[j] + self.EPSILON
            ):
                return candidate, extent

        return None, None

    def get_concepts(self):
        return self.concepts

    def generate(self):
        r"""Generates all fuzzy concepts starting from the empty intent closure (\top)."""
        empty_intent = [Element(name, 0.0) for name in self.attrib]
        intent, extent = self._closure(empty_intent)

        while intent is not None:
            concept = Concept(extent, intent)
            self.concepts.append(concept)
            print(f'{self.count:2}) {concept.str()}')
            self.count += 1

            if all(math.isclose(v, 1.0, abs_tol=self.EPSILON) for v in self._degrees(intent)):
                break

            intent, extent = self._next_intent(intent)

        return self.concepts


if __name__ == "__main__":
    csv_path = Path(__file__).resolve().parents[2] / "io" / "bel.csv"
    ctx = Context(csv_path)
    logic = Lukasiewicz(ctx)
    L = [0.0, 0.5, 1.0]

    next_closure = FuzzyNextClosure(logic, L)
    next_closure.generate()
