// Periodic square lattice in the coordinate order of codes.surface_code.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <vector>

extern "C" void toric_class(int d, const uint8_t* error, double p,
                            int* info, double* mass) {
    const int states = 1 << d;
    std::vector<int> horiz(d), vert(d), bonds(states), weight(states);
    std::vector<double> odds(d + 1, 1);
    for (int x = 1; x <= d; ++x) odds[x] = odds[x-1] * p / (1-p);
    for (int y = 0; y < d; ++y)
        for (int x = 0; x < d; ++x) {
            horiz[y] |= error[y*d+x] << x;
            vert[y] |= error[d*d+y*d+x] << x;
        }
    for (int a = 0; a < states; ++a) {
        weight[a] = std::popcount(static_cast<unsigned>(a));
        bonds[a] = a ^ ((a >> 1) | ((a & 1) << (d-1)));
    }
    std::fill(mass, mass+4, 0.0);
    // Pack twice the minimum energy and a low bit for a repeated minimum.
    auto merge = [](int a, int b) {
        if ((a >> 1) == (b >> 1)) return a | 1;
        return std::min(a, b);
    };
    int overall = 20000;
    std::vector<int> best(states), nextbest(states);
    std::vector<double> prob(states), nextprob(states);
    for (int twist = 0; twist < 2; ++twist) {
        // Fix one vertex spin. Each physical representative is counted once.
        for (int initial = 0; initial < states; initial += 2) {
            std::fill(prob.begin(), prob.end(), 0.0);
            std::fill(best.begin(), best.end(), 20000);
            int start = weight[bonds[initial] ^ horiz[0] ^ (twist << (d-1))];
            prob[initial] = odds[start];
            best[initial] = 2*start;
            for (int y = 1; y < d; ++y) {
                // Tensor product of d binary vertical-bond operators.
                for (int step = 1; step < states; step *= 2)
                    for (int block = 0; block < states; block += 2*step)
                        for (int j = block; j < block+step; ++j) {
                            double a = prob[j], b = prob[j+step];
                            prob[j] = a + odds[1]*b;
                            prob[j+step] = b + odds[1]*a;
                            if (!twist) {
                                int u = best[j], v = best[j+step];
                                best[j] = merge(u, v+2);
                                best[j+step] = merge(v, u+2);
                            }
                        }
                for (int a = 0; a < states; ++a) {
                    int h = weight[bonds[a] ^ horiz[y] ^ (twist << (d-1))];
                    int prev = a ^ vert[y-1];
                    nextprob[a] = prob[prev] * odds[h];
                    if (!twist) nextbest[a] = best[prev] + 2*h;
                }
                prob.swap(nextprob);
                if (!twist) best.swap(nextbest);
            }
            for (int a = 0; a < states; ++a) {
                int v = weight[initial ^ a ^ vert.back()];
                mass[2*twist] += prob[a]*odds[v];
                mass[2*twist+1] += prob[a]*odds[d-v];
                if (!twist) overall = merge(overall, best[a]+2*v);
            }
        }
    }
    info[0] = overall >> 1;
    info[1] = (overall & 1) ? 0 : (info[0] ? 2 : 4);
}
