#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <vector>
#include <cstdint>
#include <algorithm>
#include <omp.h>

namespace py = pybind11;

static inline int64_t godel_arrow(int64_t a, int64_t b, int64_t top) {
    return (a <= b) ? top : b;
}

static inline int64_t gtce_intent_coord_s(
    const int64_t* __restrict__ X,
    const int64_t* __restrict__ R_T,
    int64_t j, int64_t G_size, int64_t N
) {
    int64_t v = N;
    const int64_t* __restrict__ row = R_T + j * G_size;
    for (int64_t g = 0; g < G_size; ++g) {
        int64_t r = row[g];
        if (X[g] > r && r < v) v = r;
    }
    return v;
}

static inline void gtce_extent_from_prev_s(
    const int64_t* __restrict__ X_prev,
    int64_t* __restrict__ X_new,
    int64_t m, int64_t lvl,
    const int64_t* __restrict__ R_T,
    int64_t G_size, int64_t N
) {
    const int64_t* __restrict__ row = R_T + m * G_size;
    for (int64_t g = 0; g < G_size; ++g) {
        X_new[g] = std::min(X_prev[g], godel_arrow(lvl, row[g], N));
    }
}

static inline bool gtce_decoupled_intent_and_check_s(
    const int64_t* __restrict__ X,
    const int64_t* __restrict__ R_T,
    int64_t G_size, int64_t M_size, int64_t N,
    const int64_t* __restrict__ Y_curr,
    int64_t* __restrict__ Y_star,
    int64_t m_idx, int64_t lvl, int64_t pivot
) {
    for (int64_t j = 0; j < m_idx; ++j) {
        int64_t v = gtce_intent_coord_s(X, R_T, j, G_size, N);
        if (v != Y_curr[j]) return false;
        Y_star[j] = v;
    }
    if (pivot < 0) pivot = gtce_intent_coord_s(X, R_T, m_idx, G_size, N);
    if (pivot != lvl) return false;
    Y_star[m_idx] = pivot;
    for (int64_t j = m_idx + 1; j < M_size; ++j) {
        Y_star[j] = gtce_intent_coord_s(X, R_T, j, G_size, N);
    }
    return true;
}

static int64_t dfs_count_s(
    int64_t depth, int64_t k,
    const int64_t* X_curr, const int64_t* Y_curr,
    int64_t* X_buf, int64_t* Y_buf,
    const int64_t* R_T, int64_t G_size, int64_t M_size, int64_t N,
    bool skip, int64_t max_concepts, int64_t curr_total
) {
    int64_t count = 0;
    int64_t* X_cand = X_buf + depth * G_size;
    int64_t* Y_star = Y_buf + depth * M_size;
    for (int64_t m = k; m < M_size; ++m) {
        int64_t lvl = Y_curr[m] + 1;
        while (lvl <= N) {
            if (curr_total + count >= max_concepts) return count;
            gtce_extent_from_prev_s(X_curr, X_cand, m, lvl, R_T, G_size, N);
            int64_t test_lvl = lvl, pivot = -1;
            if (skip) {
                pivot = gtce_intent_coord_s(X_cand, R_T, m, G_size, N);
                test_lvl = pivot;
            }
            if (gtce_decoupled_intent_and_check_s(
                    X_cand, R_T, G_size, M_size, N,
                    Y_curr, Y_star, m, test_lvl, pivot)) {
                count += 1;
                count += dfs_count_s(
                    depth + 1, m + 1, X_cand, Y_star,
                    X_buf, Y_buf, R_T, G_size, M_size, N,
                    skip, max_concepts, curr_total + count
                );
            }
            lvl = test_lvl + 1;
        }
    }
    return count;
}

py::array_t<int64_t> parallel_counts_s(
    py::array_t<int64_t, py::array::c_style | py::array::forcecast> X_0_arr,
    py::array_t<int64_t, py::array::c_style | py::array::forcecast> Y_0_arr,
    py::array_t<int64_t, py::array::c_style | py::array::forcecast> seed_m_arr,
    py::array_t<int64_t, py::array::c_style | py::array::forcecast> seed_l_arr,
    py::array_t<int64_t, py::array::c_style | py::array::forcecast> R_T_arr,
    int64_t M_size, int64_t N, bool skip, int64_t max_concepts
) {
    int64_t G_size = X_0_arr.shape(0);
    int64_t n_seeds = seed_m_arr.shape(0);
    const int64_t* X_0 = X_0_arr.data();
    const int64_t* Y_0 = Y_0_arr.data();
    const int64_t* seed_m = seed_m_arr.data();
    const int64_t* seed_l = seed_l_arr.data();
    const int64_t* R_T = R_T_arr.data();

    py::array_t<int64_t> out(n_seeds);
    int64_t* task_counts = out.mutable_data();
    std::fill(task_counts, task_counts + n_seeds, 0);

    #pragma omp parallel
    {
        std::vector<int64_t> X_buf((M_size + 1) * G_size);
        std::vector<int64_t> Y_buf((M_size + 1) * M_size);

        #pragma omp for schedule(dynamic, 1)
        for (int64_t idx = 0; idx < n_seeds; ++idx) {
            int64_t m = seed_m[idx], lvl = seed_l[idx];
            int64_t* X_cand = X_buf.data();
            int64_t* Y_star = Y_buf.data();
            gtce_extent_from_prev_s(X_0, X_cand, m, lvl, R_T, G_size, N);
            if (gtce_decoupled_intent_and_check_s(
                    X_cand, R_T, G_size, M_size, N,
                    Y_0, Y_star, m, lvl, -1)) {
                task_counts[idx] = 1 + dfs_count_s(
                    1, m + 1, X_cand, Y_star,
                    X_buf.data(), Y_buf.data(), R_T, G_size, M_size, N,
                    skip, max_concepts, 1
                );
            }
        }
    }
    return out;
}

static inline int64_t gtce_intent_coord_b(
    const uint64_t* __restrict__ X,
    const uint64_t* __restrict__ B,
    uint64_t* __restrict__ D,
    int64_t j, int64_t N, int64_t n_words
) {
    std::fill(D, D + n_words, 0ULL);
    const uint64_t* __restrict__ Bj = B + j * N * n_words;
    for (int64_t k = 0; k < N; ++k) {
        const uint64_t* __restrict__ Xk = X + k * n_words;
        const uint64_t* __restrict__ Bjk = Bj + k * n_words;
        for (int64_t w = 0; w < n_words; ++w) {
            D[w] |= Xk[w] & ~Bjk[w];
        }
    }
    int64_t v = 0;
    for (int64_t k = 0; k < N; ++k) {
        const uint64_t* __restrict__ Bjk = Bj + k * n_words;
        for (int64_t w = 0; w < n_words; ++w) {
            if (D[w] & ~Bjk[w]) return v;
        }
        v += 1;
    }
    return v;
}

static inline void gtce_extent_from_prev_b(
    const uint64_t* __restrict__ X_prev,
    uint64_t* __restrict__ X_new,
    int64_t m, int64_t lvl,
    const uint64_t* __restrict__ B,
    int64_t N, int64_t n_words
) {
    const uint64_t* __restrict__ Bm = B + m * N * n_words;
    for (int64_t k = 0; k < N; ++k) {
        int64_t b = std::min(k + 1, lvl) - 1;
        const uint64_t* __restrict__ Xk = X_prev + k * n_words;
        const uint64_t* __restrict__ Bmb = Bm + b * n_words;
        uint64_t* __restrict__ Xnew_k = X_new + k * n_words;
        for (int64_t w = 0; w < n_words; ++w) {
            Xnew_k[w] = Xk[w] & Bmb[w];
        }
    }
}

static inline bool gtce_decoupled_intent_and_check_b(
    const uint64_t* __restrict__ X,
    const uint64_t* __restrict__ B,
    uint64_t* __restrict__ D,
    int64_t M_size, int64_t N, int64_t n_words,
    const int64_t* __restrict__ Y_curr,
    int64_t* __restrict__ Y_star,
    int64_t m_idx, int64_t lvl, int64_t pivot
) {
    for (int64_t j = 0; j < m_idx; ++j) {
        int64_t v = gtce_intent_coord_b(X, B, D, j, N, n_words);
        if (v != Y_curr[j]) return false;
        Y_star[j] = v;
    }
    if (pivot < 0) pivot = gtce_intent_coord_b(X, B, D, m_idx, N, n_words);
    if (pivot != lvl) return false;
    Y_star[m_idx] = pivot;
    for (int64_t j = m_idx + 1; j < M_size; ++j) {
        Y_star[j] = gtce_intent_coord_b(X, B, D, j, N, n_words);
    }
    return true;
}

static int64_t dfs_count_b(
    int64_t depth, int64_t k,
    const uint64_t* X_curr, const int64_t* Y_curr,
    uint64_t* X_buf, int64_t* Y_buf, uint64_t* D_buf,
    const uint64_t* B, int64_t M_size, int64_t N, int64_t n_words,
    bool skip, int64_t max_concepts, int64_t curr_total
) {
    int64_t count = 0;
    uint64_t* X_cand = X_buf + depth * N * n_words;
    int64_t* Y_star = Y_buf + depth * M_size;
    for (int64_t m = k; m < M_size; ++m) {
        int64_t lvl = Y_curr[m] + 1;
        while (lvl <= N) {
            if (curr_total + count >= max_concepts) return count;
            gtce_extent_from_prev_b(X_curr, X_cand, m, lvl, B, N, n_words);
            int64_t test_lvl = lvl, pivot = -1;
            if (skip) {
                pivot = gtce_intent_coord_b(X_cand, B, D_buf, m, N, n_words);
                test_lvl = pivot;
            }
            if (gtce_decoupled_intent_and_check_b(
                    X_cand, B, D_buf, M_size, N, n_words,
                    Y_curr, Y_star, m, test_lvl, pivot)) {
                count += 1;
                count += dfs_count_b(
                    depth + 1, m + 1, X_cand, Y_star,
                    X_buf, Y_buf, D_buf, B, M_size, N, n_words,
                    skip, max_concepts, curr_total + count
                );
            }
            lvl = test_lvl + 1;
        }
    }
    return count;
}

py::array_t<int64_t> parallel_counts_b(
    py::array_t<uint64_t, py::array::c_style | py::array::forcecast> X_0_arr,
    py::array_t<int64_t, py::array::c_style | py::array::forcecast> Y_0_arr,
    py::array_t<int64_t, py::array::c_style | py::array::forcecast> seed_m_arr,
    py::array_t<int64_t, py::array::c_style | py::array::forcecast> seed_l_arr,
    py::array_t<uint64_t, py::array::c_style | py::array::forcecast> B_arr,
    int64_t M_size, int64_t N, bool skip, int64_t max_concepts
) {
    int64_t n_words = X_0_arr.shape(1);
    int64_t n_seeds = seed_m_arr.shape(0);
    const uint64_t* X_0 = X_0_arr.data();
    const int64_t* Y_0 = Y_0_arr.data();
    const int64_t* seed_m = seed_m_arr.data();
    const int64_t* seed_l = seed_l_arr.data();
    const uint64_t* B = B_arr.data();

    py::array_t<int64_t> out(n_seeds);
    int64_t* task_counts = out.mutable_data();
    std::fill(task_counts, task_counts + n_seeds, 0);

    #pragma omp parallel
    {
        std::vector<uint64_t> X_buf((M_size + 1) * N * n_words);
        std::vector<int64_t> Y_buf((M_size + 1) * M_size);
        std::vector<uint64_t> D_buf(n_words);

        #pragma omp for schedule(dynamic, 1)
        for (int64_t idx = 0; idx < n_seeds; ++idx) {
            int64_t m = seed_m[idx], lvl = seed_l[idx];
            uint64_t* X_cand = X_buf.data();
            int64_t* Y_star = Y_buf.data();
            gtce_extent_from_prev_b(X_0, X_cand, m, lvl, B, N, n_words);
            if (gtce_decoupled_intent_and_check_b(
                    X_cand, B, D_buf.data(), M_size, N, n_words,
                    Y_0, Y_star, m, lvl, -1)) {
                task_counts[idx] = 1 + dfs_count_b(
                    1, m + 1, X_cand, Y_star,
                    X_buf.data(), Y_buf.data(), D_buf.data(),
                    B, M_size, N, n_words, skip, max_concepts, 1
                );
            }
        }
    }
    return out;
}

PYBIND11_MODULE(fuzzy_dale_cpp, m) {
    m.def("parallel_counts_s", &parallel_counts_s);
    m.def("parallel_counts_b", &parallel_counts_b);
}

