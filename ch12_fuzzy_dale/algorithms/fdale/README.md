# Fuzzy DALE ($P^G$-DALE) Implementations

This directory contains two implementations of the Parallel Gödel DALE algorithm:
* **`f_Dale_numba.py`**: Pure-Python + Numba JIT implementation (zero manual compilation required).
* **`f_Dale_cpp.py` + `fuzzy_dale_cpp.cpp`**: Native C++17 + OpenMP extension for maximum multi-threaded performance.

---

## 1. Prerequisites (C++ Extension)

To compile the C++ extension, you need:
* A C++17-compatible compiler (`g++` or `clang++`) with OpenMP support (`-fopenmp`)
* Python development headers (e.g., `python3-dev` on Ubuntu/Debian)
* `pybind11` installed in your active Python virtual environment:

```bash
pip install pybind11 numpy
```

---

## 2. Compiling `fuzzy_dale_cpp.cpp`

From the **`algorithms/fdale/`** directory (with your virtual environment activated), compile the shared library (`.so`):

```bash
cd algorithms/fdale

g++ -O3 -march=native -fopenmp -Wall -shared -std=c++17 -fPIC \
  \$(python -m pybind11 --includes) \
  fuzzy_dale_cpp.cpp \
  -o fuzzy_dale_cpp\$(python -c "import sysconfig; print(sysconfig.get_config_var('EXT_SUFFIX'))")
```

*(Note: Because the compiled `.so` filename includes your specific Python version—such as `cpython-315-x86_64-linux-gnu.so`—you must re-run this command if you switch Python versions or virtual environments).*

---

## 3. Running `f_Dale_cpp.py`

### From the Terminal (Project Root)
Run from the `ch12_fuzzy_dale` root directory with `util` and `algorithms/fdale` on `PYTHONPATH`:

```bash
cd /path/to/ch12_fuzzy_dale
PYTHONPATH=util:algorithms/fdale python algorithms/fdale/f_Dale_cpp.py
```

### From PyCharm
1. Right-click the **`util`** folder in the Project sidebar -> **Mark Directory as** -> **Sources Root**.
2. Right-click **`algorithms/fdale`** -> **Mark Directory as** -> **Sources Root** (needed if importing `f_Dale_cpp` from `main.py`).
3. Ensure `data/test.csv` exists, then right-click **`f_Dale_cpp.py`** -> **Run 'f_Dale_cpp'**.
