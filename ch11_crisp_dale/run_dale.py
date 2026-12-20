"""Run DALE and P^DALE on a crisp context stored as a CSV file."""
import sys
from pathlib import Path

from context.table import Context
from util.concept import Concept
from dale import dale, parallel_dale


def to_rows(values):
    """Turn a 0/1 table into one integer per object, with m_1 as the top bit."""
    n = len(values[0])
    rows = []
    for r, row in enumerate(values):
        for c, v in enumerate(row):
            if v not in (0, 1):
                raise ValueError(f"crisp context expected: entry {v!r} at row {r}, column {c}")
        rows.append(sum(1 << (n - 1 - c) for c, v in enumerate(row) if v))
    return rows, n


def decode(pairs, objects, attributes):
    """Concept objects with object names as extent and attribute indices as intent."""
    n = len(attributes)
    return [
        Concept(
            [g for k, g in enumerate(objects) if (a >> k) & 1],
            [c for c in range(n) if (b >> (n - 1 - c)) & 1],
        )
        for a, b in pairs
    ]


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "io" / "dav_11.csv"
    ctx = Context(str(path))
    objects, attributes = ctx.obj, ctx.attrib
    rows, n = to_rows(ctx.values)

    sequential = dale(rows, n)
    parallel = parallel_dale(rows, n, workers=2)
    # Each concept exactly once, and the same concepts as the sequential run.
    assert len(parallel) == len(set(parallel)) and set(parallel) == set(sequential)

    concepts = decode(sequential, objects, attributes)
    print(f"Total concepts: {len(concepts)}\n")
    for idx, concept in enumerate(concepts, start=1):
        print(f"{idx}: {concept.str(objects, attributes)}")
