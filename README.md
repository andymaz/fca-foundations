<div>
  <strong><big><big><big><big><big>Foundations of Formal Concept Analysis</big></big></big></big></strong><br>
  <sub><big><big><big>Crisp and Fuzzy Frameworks & Algorithms</big></big></big></sub>
</div>



> **Status: work in progress.** This repository accompanies a book that
> is still being written. Code, folder names and results may change.
> *Last updated: December 2026.*

<img src="img/cover.png" align="right" width="220" alt="Book Cover"/>



This repository contains the companion Python code, Jupyter notebooks, lattice visualisations, and empirical examples for the book ***Foundations of Formal Concept Analysis: Crisp and Fuzzy Frameworks & Algorithms*** by Andrei Majidian.

It is designed to help graduate students, researchers, and practitioners move from the mathematical foundations of order theory and residuated lattices to practical, bit-parallel concept generation and data fuzzification.

<br clear="right"/>

---

## Repository Contents

| Book Chapter / Appendix | Folder | Contents & Key Algorithms |
| :--- | :--- | :--- |
| **Chapter 5: Fuzzy Logic** | [`ch05_fuzzy_logic/`](ch05_fuzzy_logic/) | Interactive notebooks and visualisations for fuzzy sets, complements, unions/intersections, and t-norms (Łukasiewicz, Gödel, product). |
| **Chapter 7: FCA Algorithms** | [`ch07_crisp_algorithms/`](ch07_crisp_algorithms/) | Reference implementations of **NextClosure** (including bit-parallel encoding), **Close-by-One (CbO)**, **Lindig's algorithm**, and interactive concept lattice rendering (`pyvis`). |
| **Chapter 8: Fuzzy FCA Algorithms** | [`ch08_fuzzy_algorithms/`](ch08_fuzzy_algorithms/) | Graded concept-generation implementations (**Fuzzy NextClosure**, **Fuzzy CbO**, **Fuzzy Lindig**, and bit-parallel lookup tables). |
| **Chapter 10: A Case Study: From Measurements to Interpretation** | [`ch10_wine_case_study/`](ch10_wine_case_study/) | Reproducible end-to-end case study from raw chemical measurements to interpretation (`wine_case_study.py`). |
| **Appendix B: Attribute Fuzzification and Lattice Reduction** | [`appB_iris_fuzzification/`](appB_iris_fuzzification/) | Walkthrough on the Iris dataset: membership function design, graded taxonomy generation, and prototype lattice reduction. |

---

## Quick Start

### 1. Install Locally

Clone the repository and set up a lightweight Python virtual environment (Python 3.10+ recommended):

```bash
git clone https://github.com/andymaz/fca-foundations.git
cd fca-foundations
python -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

To reproduce the Chapter 10 wine case study (with a fixed random seed):

```bash
python ch10_wine_case_study/wine_case_study.py
```

### 2. Run Notebooks Online

Interactive notebooks for **Google Colab** are being prepared:

* **Chapter 5** (`lukasiewicz_tnorm.ipynb`): in preparation
* **Appendix B** (`iris.ipynb`): in preparation

---

## FAQ

**Which Python version should I use?**  
Python 3.10, 3.11, or 3.12 is recommended. The core crisp algorithms (`NextClosure`, `CbO`, `Lindig`) use standard Python data structures with minimal external dependencies.

**How do I visualise generated concept lattices?**  
Scripts in `ch07_crisp_algorithms/draw_crisp_lattice/` export interactive HTML Hasse diagrams using `pyvis` alongside static image exports.

**Can I cite this repository?**  
If you use these implementations in your research or teaching, please cite the accompanying book:

```bibtex
@unpublished{majidian_fca_foundations,
  author = {Majidian, Andrei},
  title  = {Foundations of Formal Concept Analysis: Crisp and Fuzzy Frameworks \& Algorithms},
  year   = {2026},
  note   = {Manuscript. Companion code: https://github.com/andymaz/fca-foundations}
}
```

---

## License

This codebase is released under the **MIT License**. See [`LICENSE`](LICENSE) for details.
