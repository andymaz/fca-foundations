"""
Decoupled Algebraic Level Enumeration (DALE) and Parallel DALE (P^DALE).

Accompanies the chapter on level-wise and parallel enumeration in
"Foundations of Formal Concept Analysis". Extents and intents are bit vectors.
"""

import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor

from context.table import Context
from util.concept import Concept


def build_bit_context(matrix):
    """Encode a binary incidence matrix as row and column bit vectors.

    With n attributes, m_j (counting from 1) occupies bit n - j, so m_1 is the
    most significant bit. Object g_k occupies bit k - 1.
    """
    num_objects = len(matrix)
    num_attributes = len(matrix[0]) if num_objects else 0

    rows = [0] * num_objects
    cols = [0] * num_attributes

    for r, row in enumerate(matrix):
        obj_bit = 1 << r
        for c, val in enumerate(row):
            if val not in (0, 1):
                raise ValueError(
                    f"crisp context expected: entry {val!r} at row {r}, column {c}"
                )
            if val:
                rows[r] |= 1 << (num_attributes - 1 - c)
                cols[c] |= obj_bit

    return num_objects, num_attributes, rows, cols


def build_seeds(cols):
    """Return unique (column_extent, attribute_index) pairs in index order."""
    seen = set()
    seeds = []
    for idx, col_mask in enumerate(cols, start=1):
        if col_mask not in seen:
            seen.add(col_mask)
            seeds.append((col_mask, idx))
    return seeds


def prefix_mask(j, num_attributes):
    """Bitmask P_j selecting attributes m_1, ..., m_{j-1}."""
    return ((1 << (j - 1)) - 1) << (num_attributes - j + 1)


def intent_of(extent, rows, full_intent):
    """Compute the derivation A' via bitwise intersection of active rows."""
    intent = full_intent
    active = extent
    while active:
        low = active & -active
        intent &= rows[low.bit_length() - 1]
        active ^= low
    return intent


def dale_explore(extent_0, intent_0, start_seed, seeds, rows, num_attributes):
    """Explore level by level from (extent_0, intent_0), using seeds[start_seed:]."""
    full_intent = (1 << num_attributes) - 1
    num_seeds = len(seeds)
    concepts = []

    queue = deque([(extent_0, intent_0, start_seed)])
    while queue:
        extent, intent, t = queue.popleft()
        concepts.append((extent, intent))

        for i in range(t, num_seeds):
            seed_ext, attr_idx = seeds[i]
            cand_ext = extent & seed_ext
            if cand_ext != extent:
                cand_int = intent_of(cand_ext, rows, full_intent)
                p_mask = prefix_mask(attr_idx, num_attributes)
                if (cand_int & ~intent & p_mask) == 0:
                    queue.append((cand_ext, cand_int, i + 1))

    return concepts


def dale(matrix):
    """Sequential DALE: all formal concepts, one level of the search tree at a time."""
    num_objects, num_attributes, rows, cols = build_bit_context(matrix)
    seeds = build_seeds(cols)

    full_extent = (1 << num_objects) - 1
    full_intent = (1 << num_attributes) - 1
    top_intent = intent_of(full_extent, rows, full_intent)

    return dale_explore(full_extent, top_intent, 0, seeds, rows, num_attributes)


_SHARED = {}


def _init_worker(full_extent, top_intent, seeds, rows, num_attributes):
    """Give each worker one read-only copy of the context and seed list."""
    _SHARED.update(full_extent=full_extent, top_intent=top_intent,
                   seeds=seeds, rows=rows, num_attributes=num_attributes)


def _pdale_branch(i):
    """Worker task Branch(i) of P^DALE.

    Seed i is only a candidate child of the root, so it must pass the
    canonicity test; otherwise another branch's concepts are reported twice.
    """
    full_extent = _SHARED["full_extent"]
    top_intent = _SHARED["top_intent"]
    seeds = _SHARED["seeds"]
    rows = _SHARED["rows"]
    num_attributes = _SHARED["num_attributes"]
    seed_ext, attr_idx = seeds[i]

    if seed_ext == full_extent:
        return []

    full_intent = (1 << num_attributes) - 1
    cand_int = intent_of(seed_ext, rows, full_intent)
    p_mask = prefix_mask(attr_idx, num_attributes)

    if (cand_int & ~top_intent & p_mask) != 0:
        return []

    return dale_explore(seed_ext, cand_int, i + 1, seeds, rows, num_attributes)


def pdale(matrix, workers=4):
    """P^DALE: one task per seed, shared among the workers."""
    num_objects, num_attributes, rows, cols = build_bit_context(matrix)
    seeds = build_seeds(cols)

    full_extent = (1 << num_objects) - 1
    full_intent = (1 << num_attributes) - 1
    top_intent = intent_of(full_extent, rows, full_intent)

    concepts = [(full_extent, top_intent)]

    with ProcessPoolExecutor(
        max_workers=workers,
        initializer=_init_worker,
        initargs=(full_extent, top_intent, seeds, rows, num_attributes),
    ) as pool:
        for branch_concepts in pool.map(_pdale_branch, range(len(seeds))):
            concepts.extend(branch_concepts)

    return concepts


def decode_concepts(raw_concepts, objects, attributes):
    """Convert bit-vector pairs into Concept objects.

    The extent holds object names; the intent holds attribute indices,
    which Concept.str maps back to names.
    """
    num_objects = len(objects)
    num_attributes = len(attributes)
    decoded = []

    for ext_mask, int_mask in raw_concepts:
        extent = [objects[r] for r in range(num_objects) if (ext_mask >> r) & 1]
        intent = [
            c for c in range(num_attributes)
            if (int_mask >> (num_attributes - 1 - c)) & 1
        ]
        decoded.append(Concept(extent, intent))

    return decoded


if __name__ == "__main__":
    ctx = Context(sys.argv[1] if len(sys.argv) > 1 else "../io/dav_11.csv")

    objects, attributes, matrix = ctx.obj, ctx.attrib, ctx.values

    seq_raw = dale(matrix)
    par_raw = pdale(matrix, workers=2)
    # Exactly once: no duplicates, and the same concepts as the sequential run.
    assert len(par_raw) == len(set(par_raw)) and set(seq_raw) == set(par_raw)

    concepts = decode_concepts(seq_raw, objects, attributes)
    print(f"Total concepts: {len(concepts)}\n")
    for idx, concept in enumerate(concepts, start=1):
        print(f"{idx}: {concept.str(objects, attributes)}")
