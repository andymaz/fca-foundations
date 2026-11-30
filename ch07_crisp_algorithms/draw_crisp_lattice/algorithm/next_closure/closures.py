from typing import List, Tuple, Set
from context.table import Context

class Closure:
    def __init__(self, ctx):
        # ctx is your Context object
        self.values = ctx.values  # List[List[int]]
        self.object_names = ctx.obj
        self.attr_names = ctx.attrib
        self.num_objects = len(self.values)
        self.num_attributes = len(self.attr_names)

    def uparrow(self, A: Set[int]) -> Set[int]:
        """Returns attributes common to all objects in set A."""
        if not A:
            return set(range(self.num_attributes))

        common_attrs = []
        for j in range(self.num_attributes):
            # Check if every object index i in A has a 1 at attribute index j
            if all(self.values[i][j] == 1 for i in A):
                common_attrs.append(j)
        return set(common_attrs)

    def downarrow(self, B: Set[int]) -> Set[int]:
        """Returns objects that have all attributes in set B."""
        if not B:
            return set(range(self.num_objects))

        common_objs = []
        for i in range(self.num_objects):
            # Check if object i has a 1 for every attribute index j in B
            if all(self.values[i][j] == 1 for j in B):
                common_objs.append(i)
        return set(common_objs)

    def next_closure(self) -> List[Tuple[frozenset, frozenset]]:
        if not self.values:
            return []

        all_attributes = frozenset(range(self.num_attributes))

        def get_closure(attributes: frozenset) -> Tuple[frozenset, frozenset]:
            extent = frozenset(self.downarrow(set(attributes)))
            intent = frozenset(self.uparrow(set(extent)))
            return extent, intent

        def get_next_closure(intent: frozenset) -> Tuple[frozenset, frozenset]:
            # Ganter's algorithm logic: check attributes in reverse order
            for m in range(self.num_attributes - 1, -1, -1):
                if m in intent:
                    continue

                # Attributes in intent smaller than m
                smaller_attrs = frozenset(a for a in intent if a < m)
                candidate_set = smaller_attrs.union({m})

                extent, closure_intent = get_closure(candidate_set)

                # Check if the closure is 'm-acceptable'
                smaller_closure_attrs = frozenset(a for a in closure_intent if a < m)
                if smaller_attrs == smaller_closure_attrs:
                    return extent, closure_intent

            return frozenset(range(self.num_objects)), all_attributes

        concepts = []
        # Find the first concept (closure of the empty set)
        extent, intent = get_closure(frozenset())
        concepts.append((extent, intent))

        # Iteratively find the next concept in lexicographic order
        while intent != all_attributes:
            extent, intent = get_next_closure(intent)
            concepts.append((extent, intent))

        return concepts



if __name__ == "__main__":
    ctx = Context("../../io/dav_11.csv")
    c = Closure(ctx)
    cncpts = c.next_closure()

    for ext, intnt in cncpts:
        print(f"Extent: {list(ext)}, Intent: {list(intnt)}")
