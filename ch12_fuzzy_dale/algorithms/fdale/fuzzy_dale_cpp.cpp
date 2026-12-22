// Parallel enumeration (counting) of Goedel fuzzy concepts in rank space.
// Degrees are ranks 0..N; attributes are numbered from 0.
#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <algorithm>
#include <cstdint>
#include <vector>
#include <omp.h>

namespace py = pybind11;

namespace {

// Scalar ranks: an extent is a vector over G, R_T is the |M| x |G| rank matrix.
struct Scalar {
    using Word = int64_t;
    const int64_t* R_T;
    int64_t G, M, N;

    int64_t size() const { return G; }                  // words per extent

    // y(j): least R[g, j] over the objects with x(g) > R[g, j], else N.
    int64_t coord(const Word* X, int64_t j) {
        const int64_t* row = R_T + j * G;
        int64_t v = N;
        for (int64_t g = 0; g < G; ++g)
            if (X[g] > row[g]) v = std::min(v, row[g]);
        return v;
    }

    // x'(g) = min(x(g), lvl -> R[g, m])
    void extent(const Word* X, Word* X_new, int64_t m, int64_t lvl) const {
        const int64_t* row = R_T + m * G;
        for (int64_t g = 0; g < G; ++g)
            X_new[g] = std::min(X[g], lvl <= row[g] ? N : row[g]);
    }
};

// Bit slices: B[j, k] = {g : R[g, j] > k}, X[k] = {g : x(g) > k}.
struct Sliced {
    using Word = uint64_t;
    const uint64_t* B;
    int64_t W, M, N;                                    // W words per layer
    std::vector<uint64_t> D;                            // scratch, one per thread

    int64_t size() const { return N * W; }

    // D = {g : x(g) > R[g, j]}; y(j) counts the layers which contain D.
    int64_t coord(const Word* X, int64_t j) {
        const uint64_t* Bj = B + j * N * W;
        std::fill(D.begin(), D.end(), 0);
        for (int64_t k = 0; k < N; ++k)
            for (int64_t w = 0; w < W; ++w)
                D[w] |= X[k * W + w] & ~Bj[k * W + w];
        for (int64_t k = 0; k < N; ++k)
            for (int64_t w = 0; w < W; ++w)
                if (D[w] & ~Bj[k * W + w]) return k;    // the cuts are nested
        return N;
    }

    // X'^(k) = X^(k) AND B_m^(min(k, lvl))
    void extent(const Word* X, Word* X_new, int64_t m, int64_t lvl) const {
        const uint64_t* Bm = B + m * N * W;
        for (int64_t k = 0; k < N; ++k) {
            const uint64_t* cut = Bm + std::min(k, lvl - 1) * W;
            for (int64_t w = 0; w < W; ++w)
                X_new[k * W + w] = X[k * W + w] & cut[w];
        }
    }
};

struct Options {
    bool skip;            // resume at y'(m) + 1
    bool stop;            // abandon m once the prefix test fails
    int64_t max_concepts;
};

// Try every seed (m, lvl), m >= start, at the node (X, Y). Each canonical child
// is left in (X_new, Y_new) and passed to visit, which returns false to halt.
template <class Kernel, class Visit>
void for_each_child(Kernel& K, const Options& opt,
                    const typename Kernel::Word* X, const int64_t* Y, int64_t start,
                    typename Kernel::Word* X_new, int64_t* Y_new, Visit visit) {
    for (int64_t m = start; m < K.M; ++m) {
        int64_t lvl = Y[m] + 1;
        while (lvl <= K.N) {
            K.extent(X, X_new, m, lvl);

            // Prefix test, left to right
            int64_t j = 0;
            for (; j < m; ++j) {
                Y_new[j] = K.coord(X_new, j);
                if (Y_new[j] != Y[j]) break;
            }
            const bool prefix = (j == m);
            if (!prefix && opt.stop) break;             // higher levels fail too
            if (!prefix && !opt.skip) { ++lvl; continue; }

            const int64_t v = K.coord(X_new, m);        // v >= lvl
            if (prefix && (opt.skip || v == lvl)) {
                Y_new[m] = v;
                for (int64_t i = m + 1; i < K.M; ++i)
                    Y_new[i] = K.coord(X_new, i);
                if (!visit(m + 1)) return;
            }
            lvl = opt.skip ? v + 1 : lvl + 1;
        }
    }
}

// Count the canonical descendants of (X, Y). X_buf and Y_buf hold one slot
// per depth, so the search allocates nothing.
template <class Kernel>
int64_t explore(Kernel& K, const Options& opt,
                const typename Kernel::Word* X, const int64_t* Y, int64_t start,
                typename Kernel::Word* X_buf, int64_t* Y_buf,
                int64_t depth, int64_t total) {
    int64_t count = 0;
    if (total >= opt.max_concepts) return count;
    auto* X_new = X_buf + depth * K.size();
    int64_t* Y_new = Y_buf + depth * K.M;
    for_each_child(K, opt, X, Y, start, X_new, Y_new, [&](int64_t next) {
        ++count;
        count += explore(K, opt, X_new, Y_new, next, X_buf, Y_buf,
                         depth + 1, total + count);
        return total + count < opt.max_concepts;
    });
    return count;
}

// Children of the root first, then one parallel task per subtree.
// Returns the number of concepts in each subtree.
template <class Kernel>
py::array_t<int64_t> parallel_counts(const Kernel& kernel, const Options& opt,
                                     const typename Kernel::Word* X_0,
                                     const int64_t* Y_0) {
    using Word = typename Kernel::Word;
    struct Task { std::vector<Word> X; std::vector<int64_t> Y; int64_t start; };

    std::vector<Task> tasks;
    {
        Kernel K = kernel;
        std::vector<Word> X(K.size());
        std::vector<int64_t> Y(K.M);
        // The cap is applied inside the subtrees, not to the root's children.
        for_each_child(K, opt, X_0, Y_0, 0, X.data(), Y.data(), [&](int64_t next) {
            tasks.push_back({X, Y, next});
            return true;
        });
    }

    const int64_t n_tasks = static_cast<int64_t>(tasks.size());
    std::vector<int64_t> counts(n_tasks, 0);
    {
        py::gil_scoped_release release;
        #pragma omp parallel
        {
            Kernel K = kernel;
            std::vector<Word> X_buf((K.M + 1) * K.size());
            std::vector<int64_t> Y_buf((K.M + 1) * K.M);

            #pragma omp for schedule(dynamic, 1)
            for (int64_t t = 0; t < n_tasks; ++t)
                counts[t] = 1 + explore(K, opt, tasks[t].X.data(), tasks[t].Y.data(),
                                        tasks[t].start, X_buf.data(), Y_buf.data(),
                                        0, 1);
        }
    }
    return py::array_t<int64_t>(n_tasks, counts.data());
}

template <class T>
using Array = py::array_t<T, py::array::c_style | py::array::forcecast>;

py::array_t<int64_t> parallel_counts_s(Array<int64_t> X_0, Array<int64_t> Y_0,
                                       Array<int64_t> R_T, int64_t M, int64_t N,
                                       bool skip, bool stop, int64_t max_concepts) {
    const Scalar K{R_T.data(), X_0.shape(0), M, N};
    return parallel_counts(K, {skip, stop, max_concepts}, X_0.data(), Y_0.data());
}

py::array_t<int64_t> parallel_counts_b(Array<uint64_t> X_0, Array<int64_t> Y_0,
                                       Array<uint64_t> B, int64_t M, int64_t N,
                                       bool skip, bool stop, int64_t max_concepts) {
    const int64_t W = X_0.shape(1);
    const Sliced K{B.data(), W, M, N, std::vector<uint64_t>(W)};
    return parallel_counts(K, {skip, stop, max_concepts}, X_0.data(), Y_0.data());
}

}  // namespace

PYBIND11_MODULE(fuzzy_dale_cpp, m) {
    m.def("parallel_counts_s", &parallel_counts_s);
    m.def("parallel_counts_b", &parallel_counts_b);
}
