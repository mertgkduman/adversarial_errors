#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <omp.h>
#include <vector>

// Each thread accumulates an integer histogram along a contiguous Gray path.
template <int Words>
void histogram(int n, int rank, const std::uint64_t* basis,
               const std::uint64_t* offset, std::uint64_t character,
               int threads, std::int64_t* out) {
    const auto states = std::uint64_t{1} << rank;
    const auto bins = n + 1;
    std::vector<std::int64_t> partial(static_cast<std::size_t>(threads) * bins);
    #pragma omp parallel num_threads(threads)
    {
        const int worker = omp_get_thread_num();
        const int workers = omp_get_num_threads();
        const auto first = (states / workers) * worker + std::min<std::uint64_t>(worker, states % workers);
        const auto last = first + states / workers + (worker < states % workers);
        const auto gray = first ^ (first >> 1);
        std::array<std::uint64_t, Words> word{};
        std::copy_n(offset, Words, word.begin());
        for (auto active = gray; active != 0; active &= active - 1) {
            const auto row = std::countr_zero(active) * Words;
            for (int k = 0; k < Words; ++k) {
                word[k] ^= basis[row + k];
            }
        }
        auto* counts = partial.data() + worker * bins;
        if (character == 0) {
            for (auto i = first; i < last; ++i) {
                int weight = 0;
                for (auto value : word) {
                    weight += std::popcount(value);
                }
                ++counts[weight];
                if (i + 1 < last) {
                    const auto row = std::countr_zero(i + 1) * Words;
                    for (int k = 0; k < Words; ++k) {
                        word[k] ^= basis[row + k];
                    }
                }
            }
        } else {
            int sign = (std::popcount(gray & character) & 1) ? -1 : 1;
            for (auto i = first; i < last; ++i) {
                int weight = 0;
                for (auto value : word) {
                    weight += std::popcount(value);
                }
                counts[weight] += sign;
                if (i + 1 < last) {
                    const auto bit = std::countr_zero(i + 1);
                    sign *= ((character >> bit) & 1) ? -1 : 1;
                    for (int k = 0; k < Words; ++k) {
                        word[k] ^= basis[bit * Words + k];
                    }
                }
            }
        }
    }
    std::fill_n(out, bins, 0);
    for (int worker = 0; worker < threads; ++worker) {
        for (int w = 0; w < bins; ++w) {
            out[w] += partial[worker * bins + w];
        }
    }
}

extern "C" int affine_histogram(int n, int rank, const std::uint64_t* basis,
                               const std::uint64_t* offset, std::uint64_t character,
                               int threads, std::int64_t* out) {
    if (n < 0 || n > 256 || rank < 0 || rank >= 63 || threads < 1) {
        return -1;
    }
    switch (std::max(1, (n + 63) / 64)) {
    case 1: histogram<1>(n, rank, basis, offset, character, threads, out); break;
    case 2: histogram<2>(n, rank, basis, offset, character, threads, out); break;
    case 3: histogram<3>(n, rank, basis, offset, character, threads, out); break;
    case 4: histogram<4>(n, rank, basis, offset, character, threads, out); break;
    }
    return 0;
}

extern "C" void expand_affine(int count, int words, int free_words,
                              const std::uint64_t* base, const std::uint64_t* basis,
                              const std::uint64_t* flips, std::uint64_t* result) {
    for (int sample = 0; sample < count; ++sample) {
        const auto* row = flips + static_cast<std::size_t>(sample) * free_words;
        auto* out = result + static_cast<std::size_t>(sample) * words;
        std::copy_n(base, words, out);
        for (int word = 0; word < free_words; ++word) {
            for (auto bits = row[word]; bits; bits &= bits - 1) {
                const auto j = word * 64 + std::countr_zero(bits);
                const auto* selected = basis + static_cast<std::size_t>(j) * words;
                for (int k = 0; k < words; ++k) {
                    out[k] ^= selected[k];
                }
            }
        }
    }
}
