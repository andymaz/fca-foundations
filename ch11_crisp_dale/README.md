# Level-Wise and Parallel Enumeration (DALE and P^{DALE})


Companion code for the chapter on level-wise and parallel concept enumeration in *Foundations of Formal Concept Analysis*.

## Repository Layout

* `dale.py` — Self-contained `DALE` and `P^DALE` (standard library only)
* `run_dale.py` — CLI runner for CSV contexts
* `dale_self_contained/dale.py` — Standalone bit-vector implementation
* `dale/` — Structured package with I/O and concept utilities
  * `crisp_dale/dale.py` — Bit-vector `DALE` and `P^DALE`
  * `context/table.py` — CSV context loader
  * `util/concept.py` — Concept representation and formatting
  * `util/util.py` — Fuzzy Galois operators (Łukasiewicz residuum)
  * `io/dav_11.csv` — Sample binary context
  * `main.py` — Package entry point

## Requirements

* Python 3.10+ (standard library only; no third-party dependencies are required for crisp enumeration).

## Usage

### 1. Direct Bit-Vector Interface (`dale.py`)

Import `dale` and `parallel_dale` directly without any external modules. Each object row is encoded as an integer whose most significant bit corresponds to `m_1`:

    from dale import dale, parallel_dale

    # Running example from the chapter (4 objects, 4 attributes)
    rows = [0b1010, 0b1001, 0b0110, 0b0101]

    seq = dale(rows, n=4)
    par = parallel_dale(rows, n=4, workers=4)
    assert set(seq) == set(par) and len(par) == 10

### 2. Running on a CSV Context

To enumerate and print decoded concepts from a binary CSV table:

    python run_dale.py dale/io/dav_11.csv

## Implementation Notes

* **Seed ordering:** Seeds are stored in increasing order of attribute index so that queue positions remain aligned with the prefix masks `P_j`.
* **Root-child canonicity:** In `parallel_dale`, each seed is tested against the top intent before exploring its subtree, preventing duplicate enumeration across workers.
* **Reproducibility:** Keep language, bit-vector representation, and timing methodology identical when benchmarking sequential and parallel runs.
