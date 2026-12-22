# Fuzzy DALE: parallel enumeration of Gödel fuzzy concepts

Two implementations of the chapter's algorithm, both counting the fuzzy concepts of a context:

* **`f_Dale_numba.py`**: Python with Numba (no manual compilation).
* **`f_Dale_cpp.py` + `fuzzy_dale_cpp.cpp`**: a C++17/OpenMP extension with a thin Python driver.

All commands below are run from the `ch12_fuzzy_dale` project root, with your virtual environment activated.

---

## 1. Prerequisites

```bash
pip install numpy numba pybind11
```

`numba` is needed only for the Numba version and `pybind11` only for the C++ version. The latter also needs:

* a C++17 compiler with OpenMP support (the command below was tested with `g++` on Linux; Apple's `clang++` needs different OpenMP options);
* the Python development headers (e.g. `python3-dev` on Ubuntu/Debian).

---

## 2. Compiling the C++ extension

```bash
g++ -O3 -march=native -fopenmp -Wall -shared -std=c++17 -fPIC \
  $(python -m pybind11 --includes) \
  algorithms/fdale/fuzzy_dale_cpp.cpp \
  -o algorithms/fdale/fuzzy_dale_cpp$(python -c "import sysconfig; print(sysconfig.get_config_var('EXT_SUFFIX'))")
```

The name of the compiled file records the Python version (e.g. `cpython-312-x86_64-linux-gnu`), so recompile after changing Python version, and after editing the `.cpp` file.

---

## 3. Running

### From the terminal

Both scripts read `data/test.csv`.

```bash
PYTHONPATH=util python algorithms/fdale/f_Dale_numba.py
PYTHONPATH=util python algorithms/fdale/f_Dale_cpp.py
```

### From PyCharm

1. Right-click **`util`** in the Project sidebar, then **Mark Directory as** → **Sources Root**.
2. Do the same for **`algorithms/fdale`** (needed only to import these modules from elsewhere, such as `main.py`).
3. Check that `data/test.csv` exists, then right-click either script and choose **Run**.
