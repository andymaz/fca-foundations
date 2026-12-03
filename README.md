# Foundations of Formal Concept Analysis: Crisp and Fuzzy Frameworks & Algorithms

<img src="img/cover.png" align="right" width="220" alt="Book Cover"/>

This repository contains the companion Python code, Jupyter notebooks, lattice visualisations, and empirical examples for the book ***Foundations of Formal Concept Analysis: Crisp and Fuzzy Frameworks & Algorithms*** by Andrei Majidian.

It is designed to help graduate students, researchers, and practitioners move seamlessly from the mathematical foundations of order theory and residuated lattices to practical, bit-parallel concept generation and data fuzzification.

<br clear="right"/>

---

## Repository Contents

| Book Chapter / Appendix | Folder | Contents & Key Algorithms |
| :--- | :--- | :--- |
| **Chapter 5: Fuzzy Logic** | [`ch05_fuzzy_logic/`](ch05_fuzzy_logic/) | Interactive notebooks and visualisations for fuzzy sets, complements, unions/intersections, and $t$-norms (Łukasiewicz, Gödel, Product). |
| **Chapter 7: FCA Algorithms** | [`ch07_crisp_algorithms/`](ch07_crisp_algorithms/) | Reference implementations of **NextClosure** (including bit-parallel encoding), **Close-by-One (CbO)**, **Lindig's algorithm**, and interactive concept lattice rendering (`pyvis`). |
| **Chapter 8: Fuzzy FCA Algorithms** | [`ch08_fuzzy_algorithms/`](ch08_fuzzy_algorithms/) | Graded concept-generation implementations (**Fuzzy NextClosure**, **Fuzzy CbO**, **Fuzzy Lindig**, and bit-parallel lookup tables). |
| **Chapter 10: Wine Case Study** | [`ch10_wine_case_study/`](ch10_wine_case_study/) | End-to-end case study from raw chemical measurements to interpretation (`wine_case_study.py`). |
| **Appendix B: Attribute Fuzzification** | [`appB_iris_fuzzification/`](appB_iris_fuzzification/) | End-to-end empirical walkthrough on the Iris dataset: membership function design, graded taxonomy generation, and lattice compression. |

---

## Quick Start

### 1. Run Notebooks Online (No Installation Required)
🚧 Interactive cloud notebooks in **Google Colab** are currently under construction and will be available soon:

* **Chapter 5 (`lukasiewicz_tnorm.ipynb`):** 🚧 ![Under Construction](https://shields.io)
* **Appendix B (`iris.ipynb`):** 🚧 ![Under Construction](https://shields.io)


### 2. Install Locally
Clone the repository and set up a lightweight Python virtual environment (Python 3.10+ recommended):


git clone https://github.com
cd fca-foundations
python -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt


---

## FAQ

**Which Python version should I use?**  
Python 3.10, 3.11, or 3.12 is recommended. All core crisp algorithms (`NextClosure`, `CbO`, `Lindig`) use clean, standard Python data structures with minimal external dependencies.

**How do I visualise generated concept lattices?**  
Scripts in `ch07_crisp_algorithms/draw_crisp_lattice/` export interactive HTML Hasse diagrams using `pyvis` alongside static image exports.

**Can I cite this repository?**  
If you use these implementations in your research, please cite the accompanying book:


@book{majidian_fca_foundations,
  author    = {Majidian, Andrei},
  title     = {Foundations of Formal Concept Analysis: Crisp and Fuzzy Frameworks \& Algorithms},
  publisher = {},
  year      = {}
}

*(Note: Update the publisher and year details as needed.)*

---

## License

This codebase is released under the **MIT License** — see [`LICENSE`](LICENSE) for details.
