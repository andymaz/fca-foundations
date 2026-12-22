# Foundations of Formal Concept Analysis

### Crisp and Fuzzy Frameworks & Algorithms

![Status](https://badgen.net/badge/Status/Work%20in%20Progress/yellow)
![Python](https://badgen.net/badge/Python/3.10+/blue)
![License](https://badgen.net/badge/License/MIT/green)

> **Status: work in progress.** This repository accompanies a book that is still being written. Code, folder names and results may change.
> *Last updated: December 2026.*

This is the companion repository for the book ***Foundations of Formal Concept Analysis: Crisp and Fuzzy Frameworks & Algorithms*** by Andrei Majidian. It contains Python code, Jupyter notebooks, lattice visualisations and empirical examples.

It is designed to help graduate students, researchers and practitioners move from the mathematical foundations of order theory and residuated lattices to practical, bit-parallel concept generation and data fuzzification.

<p align="center">
  <img src="img/cover.png" width="420" alt="Book cover"/>
</p>

---

## Contents

- [Repository Structure](#repository-structure)
- [Quick Start](#quick-start)
- [FAQ](#faq)
- [Citation](#citation)
- [License](#license)

---

## Repository Structure

| Chapter / Appendix | Folder | Contents and Key Algorithms |
| :--- | :--- | :--- |
| **Chapter 5**<br>Fuzzy Logic | [`ch05_fuzzy_logic/`](ch05_fuzzy_logic/) | Interactive notebooks and visualisations for fuzzy sets, complements, unions and intersections, and t-norms (Łukasiewicz, Gödel, product). |
| **Chapter 7**<br>FCA Algorithms | [`ch07_crisp_algorithms/`](ch07_crisp_algorithms/) | Reference implementations of **NextClosure** (set-based and bit-parallel), **Close-by-One (CbO)** and **Lindig's algorithm**, with interactive concept lattice visualisations (`pyvis`). |
| **Chapter 8**<br>Fuzzy FCA Algorithms | [`ch08_fuzzy_algorithms/`](ch08_fuzzy_algorithms/) | Set-based and bit-parallel implementations of **Fuzzy NextClosure**, **Fuzzy Close-by-One (CbO)** and **Fuzzy Lindig's algorithm** over finite chains of residuated lattices (Łukasiewicz and Gödel), using $k$-bit unary (thermometer) degree encoding and precomputed derivation lookup tables. |
| **Chapter 10**<br>A Case Study: From Measurements to Interpretation | [`ch10_wine_case_study/`](ch10_wine_case_study/) | Reproducible end-to-end case study from raw chemical measurements to interpretation (`wine_case_study.py`). |
| **Chapter 11**<br>Level-Wise and Parallel Enumeration | [`ch11_crisp_dale/`](ch11_crisp_dale/) | Self-contained, bit-parallel implementations of **DALE**, a level-wise form of Close-by-One, and of its parallel form **Parallel DALE** (`dale.py`), with a runnable example (`run_dale.py`) on the book's running context. |
| **Chapter 12**<br>Fuzzy DALE | [`ch12_fuzzy_dale/`](ch12_fuzzy_dale/) | Parallel enumeration of Gödel fuzzy concepts in rank space using scalar ranks and thermometer bit slices, with Numba (`f_Dale_numba.py`) and C++17/OpenMP (`f_Dale_cpp.py`, `fuzzy_dale_cpp.cpp`) implementations. |
| **Appendix B**<br>Attribute Fuzzification and Lattice Reduction | [`appB_iris_fuzzification/`](appB_iris_fuzzification/) | Walkthrough on the Iris dataset: membership function design, graded taxonomy generation and prototype lattice reduction. |

---

## Quick Start

### Local Installation

Clone the repository and set up a lightweight Python virtual environment (Python 3.10+ recommended):

```bash
git clone https://github.com
cd fca-foundations
python -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Reproducing the Case Study

To reproduce the Chapter 10 wine case study (with a fixed random seed):

```bash
python ch10_wine_case_study/wine_case_study.py
```

### Online Notebooks

Interactive notebooks for **Google Colab** are being prepared:

| Section | Notebook | Status |
| :--- | :--- | :--- |
| Chapter 5 | `lukasiewicz_tnorm.ipynb` | In preparation |
| Appendix B | `iris.ipynb` | In preparation |

---

## FAQ

**Which Python version should I use?**
Python 3.10, 3.11 or 3.12 is recommended. The core crisp and fuzzy algorithms (`NextClosure`, `CbO`, `Lindig`) use standard Python data structures with minimal external dependencies.

**How do I visualise generated concept lattices?**
Scripts in `ch07_crisp_algorithms/drawing/` export interactive HTML Hasse diagrams using `pyvis`, alongside static image exports.

**Can I cite this repository?**
Yes. Please see [Citation](#citation).

---

## Citation

If you use these implementations in your research or teaching, please cite the accompanying book:

```bibtex
@unpublished{majidian_fca_foundations,
  author = {Majidian, Andrei},
  title  = {Foundations of Formal Concept Analysis: Crisp and Fuzzy Frameworks \& Algorithms},
  year   = {2026},
  note   = {Manuscript. Companion code: https://github.com}
}
```

---

## License

This codebase is released under the **MIT License**. See [`LICENSE`](LICENSE) for details.
