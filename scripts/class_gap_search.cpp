// Certify the first two weights in the X stabilizer coset of an injected error.
// Caller verifies that its minimum nonzero stabilizer weight is exactly six.
#include <algorithm>
#include <cstdint>
#include <vector>

namespace {
using Row = std::vector<int>;
struct Search {
    std::vector<Row> rows, cols, generators;
    std::vector<uint8_t> syndrome, blocked;
    int nz, capacity, visits=0, hits=0;
    bool packing=false;
    Row degree, slack, unsatisfied;
    bool timeout=false;
    explicit Search(int n, int z, int budget) : cols(n), blocked(n), nz(z), capacity(budget), degree(n), slack(n) {}

    void toggle(int bit) {
        for (int row : cols[bit]) syndrome[row] ^= 1;
    }
    // Dual feasible fractional cover bound on the number of remaining flips.
    // Multiply by six to represent 1, 1/2 and 1/3 exactly.
    bool exceeds_budget(int left) {
        std::fill(degree.begin(), degree.end(), 0);
        std::fill(slack.begin(), slack.end(), 6);
        unsatisfied.clear();
        for (int j=0; j<nz; ++j) if (syndrome[j]) {
            unsatisfied.push_back(j);
            for (int b : rows[j]) if (!blocked[b]) ++degree[b];
        }
        int total=0;
        for (int j : unsatisfied) {
            int maximum=1;
            for (int b : rows[j]) if (!blocked[b]) maximum=std::max(maximum,degree[b]);
            int price=6/maximum;
            total+=price;
            for (int b : rows[j]) if (!blocked[b]) slack[b]-=price;
        }
        for (int j : unsatisfied) {
            int extra=6;
            for (int b : rows[j]) if (!blocked[b]) extra=std::min(extra,slack[b]);
            total+=extra;
            for (int b : rows[j]) if (!blocked[b]) slack[b]-=extra;
        }
        return total>6*left;
    }
    void visit(int left) {
        if (hits >= 2 || timeout) return;
        if (++visits > capacity) { timeout = true; return; }
        int selected = -1, smallest = cols.size()+1, violations=0;
        for (int j=0; j<nz; ++j) {
            if (!syndrome[j]) continue;
            ++violations;
            int available=0;
            for (int b : rows[j]) available += !blocked[b];
            if (!available) return;
            if (available < smallest) { selected=j; smallest=available; }
        }
        // These registered BB and HGP matrices have Z-column degree three.
        if (violations > 3*left) return;
        if (packing && violations && exceeds_budget(left)) return;
        if (selected < 0) {
            for (int j=nz; j<(int)rows.size(); ++j)
                if (syndrome[j]) { selected=j; break; }
        }
        if (selected < 0) {
            ++hits;
            // Any strict superset differs by a stabilizer of weight >=6.
            // The caller stops the second-weight search once gap 6 is implied.
            return;
        }
        if (!left) return;
        Row used;
        for (int b : rows[selected]) {
            if (blocked[b]) continue;
            blocked[b]=1;
            used.push_back(b);
            toggle(b);
            visit(left-1);
            toggle(b);
            if (timeout || hits>=2) break;
        }
        for (int b : used) blocked[b]=0;
    }
};
}

static void solve(bool packing, int n, int nx, int nz, int k, const uint8_t* hx,
                        const uint8_t* checks, const uint8_t* error,
                        int budget, int* out) {
    Search s(n,nz,budget);
    s.packing=packing;
    s.rows.resize(nz+k);
    s.syndrome.resize(nz+k);
    for (int j=0; j<nz+k; ++j)
        for (int b=0; b<n; ++b)
            if (checks[j*n+b]) {
                s.rows[j].push_back(b);
                s.cols[b].push_back(j);
                s.syndrome[j] ^= error[b];
            }
    std::vector<uint8_t> candidate(error,error+n);
    int w=0;
    for (int b=0; b<n; ++b) w+=candidate[b];
    s.generators.resize(nx);
    for (int j=0; j<nx; ++j)
        for (int b=0; b<n; ++b) if (hx[j*n+b]) s.generators[j].push_back(b);
    int delta;
    do {
        delta=7;
        int selected=-1;
        for (int j=0; j<nx; ++j) {
            int change=6;
            for (int b : s.generators[j]) change-=2*candidate[b];
            if (change<delta) { delta=change; selected=j; }
        }
        if (delta<0) {
            w+=delta;
            for (int b : s.generators[selected]) candidate[b]^=1;
        }
    } while (delta<0);
    int w1=-1, lo=0, hi=6;
    int violations=0;
    for (int j=0;j<nz;++j) violations+=s.syndrome[j];
    int start=(violations+2)/3;
    start += ((start ^ w) & 1);
    for (int t=start; t<=w+6; t+=2) {
        if (t==w && w1<0) w1=w;  // All lower radii have been exhausted.
        if (w1>=0) {
            lo=std::max(0,t-w1);
            hi=std::min(6,w+delta-w1);
            if (lo==hi) break;
        }
        s.hits=0;
        s.visit(t);
        if (s.timeout) {
            // A singleton discovered at the current radius is already minimum.
            if (w1<0 && s.hits) w1=t;
            lo=w1>=0 ? t-w1 : 0;
            hi=std::min(6,w+delta-(w1>=0 ? w1 : t));
            break;
        }
        if (s.hits && w1<0) w1=t;
        if (s.hits>=2) { lo=hi=t-w1; break; }
    }
    out[0]=lo; out[1]=hi; out[2]=w1; out[3]=s.visits;
}

extern "C" void certify(int n, int nx, int nz, int k, const uint8_t* hx,
                        const uint8_t* checks, const uint8_t* error, int budget, int* out) {
    solve(false,n,nx,nz,k,hx,checks,error,budget,out);
}
extern "C" void certify_packed(int n, int nx, int nz, int k, const uint8_t* hx,
                               const uint8_t* checks, const uint8_t* error, int budget, int* out) {
    solve(true,n,nx,nz,k,hx,checks,error,budget,out);
}
