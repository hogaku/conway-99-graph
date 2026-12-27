// Exact exhaustive enumeration of ALL legal degree-preserving 2-switches of a 99-vertex graph.
//
// A legal 2-switch takes two vertex-disjoint edges (a,b), (c,d) and replaces them by either
// (a,d), (c,b) or (a,c), (d,b), provided both replacement edges are absent. Both orientations
// are counted as separate moves. For every legal move the exact change dU in the number of
// unsatisfied pair constraints is evaluated, and the move is applied and re-scored from scratch
// as a cross-check. The CAISc score is
//   (99 - number of vertices whose degree is not 14) + (4851 - unsat),
// so degree violations are counted exactly as in verify_full99.py.
//
// Edge-list grammar: one edge per line, exactly two decimal integer endpoints u v
// with 0 <= u, v < 99 and u != v; blank lines are ignored. Self-loops, out-of-range
// endpoints, lines with any other number of tokens, non-integer tokens, duplicate
// edges (including the reverse (v, u) of an earlier (u, v)) and missing or
// unreadable files are rejected with a non-zero exit status.
//
// Evaluates every legal 2-switch with no score cutoff and writes no output files.
// Single-threaded, standard C++20, no external dependencies.
//
// Build: g++ -O3 -std=c++20 exact_2switch_enum.cpp -o exact_2switch_enum
// Usage: exact_2switch_enum <in.edges>
#include <algorithm>
#include <bit>
#include <filesystem>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

using u64 = uint64_t;
static constexpr int N = 99;

// Strict decimal integer token: optional sign followed by one or more digits.
static bool parse_int(const std::string& t, long long& out) {
    size_t i = 0;
    if (i < t.size() && (t[i] == '+' || t[i] == '-')) ++i;
    if (i == t.size() || t.size() - i > 9) return false;
    long long val = 0;
    for (; i < t.size(); ++i) {
        if (t[i] < '0' || t[i] > '9') return false;
        val = val * 10 + (t[i] - '0');
    }
    out = (t[0] == '-') ? -val : val;
    return true;
}

struct Graph99 {
    u64 A[N][2]{};
    uint8_t S[N][N]{};
    int unsat = 0;

    inline int getb(int u, int v) const { return (int)((A[u][v >> 6] >> (v & 63)) & 1ULL); }
    inline void setb(int u, int v) {
        A[u][v >> 6] |= (1ULL << (v & 63));
        A[v][u >> 6] |= (1ULL << (u & 63));
    }
    inline void toggleb(int u, int v) {
        A[u][v >> 6] ^= (1ULL << (v & 63));
        A[v][u >> 6] ^= (1ULL << (u & 63));
    }

    // Returns an empty string on success, otherwise an error message.
    std::string load(const std::string& path) {
        for (auto& row : A) { row[0] = 0; row[1] = 0; }
        std::error_code ec;
        if (!std::filesystem::is_regular_file(path, ec))
            return "input is not a readable regular file: " + path;
        std::ifstream f(path);
        if (!f) return "cannot open input file: " + path;
        std::set<std::pair<int, int>> seen;
        std::string line;
        long lineno = 0;
        while (std::getline(f, line)) {
            ++lineno;
            std::istringstream ls(line);
            std::string tu, tv, extra;
            if (!(ls >> tu)) continue;  // blank line
            if (!(ls >> tv) || (ls >> extra))
                return path + ":" + std::to_string(lineno) + ": expected exactly two endpoints";
            long long u = 0, v = 0;
            if (!parse_int(tu, u) || !parse_int(tv, v))
                return path + ":" + std::to_string(lineno) + ": endpoints must be decimal integers";
            if (u == v)
                return path + ":" + std::to_string(lineno) + ": self-loop";
            if (u < 0 || u >= N || v < 0 || v >= N)
                return path + ":" + std::to_string(lineno) + ": endpoint out of range 0..98";
            std::pair<int, int> e{(int)std::min(u, v), (int)std::max(u, v)};
            if (!seen.insert(e).second)
                return path + ":" + std::to_string(lineno) + ": duplicate edge";
            setb((int)u, (int)v);
        }
        if (f.bad()) return "error while reading input file: " + path;
        recompute();
        return "";
    }

    void recompute() {
        unsat = 0;
        for (int i = 0; i < N; ++i) {
            S[i][i] = 0;
            for (int j = i + 1; j < N; ++j) {
                int s = std::popcount(A[i][0] & A[j][0]) + std::popcount(A[i][1] & A[j][1]);
                S[i][j] = S[j][i] = (uint8_t)s;
                if (s + getb(i, j) - 2 != 0) unsat++;
            }
        }
    }

    int deg_viol() const {
        int d = 0;
        for (int i = 0; i < N; ++i)
            if (std::popcount(A[i][0]) + std::popcount(A[i][1]) != 14) ++d;
        return d;
    }

    int edges() const {
        int e = 0;
        for (int i = 0; i < N; ++i) e += std::popcount(A[i][0]) + std::popcount(A[i][1]);
        return e / 2;
    }

    // Degree-preserving switches never change deg_viol(), so differences of caisc()
    // still equal the change in unsatisfied pair constraints.
    int caisc() const { return 4950 - unsat - deg_viol(); }

    // Exact O(deg) read-only dU for 2-switch (a,b),(c,d) -> (a,d),(c,b)
    inline int eval_dU(int a, int b, int c, int d) const {
        int dU = 0;
        u64 q0 = 0, q1 = 0;
        auto addq = [&](int x) { if (x < 64) q0 |= (1ULL << x); else q1 |= (1ULL << (x - 64)); };
        addq(a); addq(b); addq(c); addq(d);

        u64 mbd[2] = {(A[b][0] ^ A[d][0]) & ~q0, (A[b][1] ^ A[d][1]) & ~q1};
        for (int wd = 0; wd < 2; ++wd) {
            u64 m = mbd[wd];
            int base = wd << 6;
            while (m) {
                int w = base + std::countr_zero(m);
                m &= m - 1;
                int delta = getb(d, w) ? 1 : -1;
                int qa = (int)S[a][w] + getb(a, w) - 2;
                dU += ((qa + delta) != 0) - (qa != 0);
                int qc = (int)S[c][w] + getb(c, w) - 2;
                dU += ((qc - delta) != 0) - (qc != 0);
            }
        }
        u64 mac[2] = {(A[a][0] ^ A[c][0]) & ~q0, (A[a][1] ^ A[c][1]) & ~q1};
        for (int wd = 0; wd < 2; ++wd) {
            u64 m = mac[wd];
            int base = wd << 6;
            while (m) {
                int w = base + std::countr_zero(m);
                m &= m - 1;
                int delta = getb(c, w) ? 1 : -1;
                int qb = (int)S[b][w] + getb(b, w) - 2;
                dU += ((qb + delta) != 0) - (qb != 0);
                int qd = (int)S[d][w] + getb(d, w) - 2;
                dU += ((qd - delta) != 0) - (qd != 0);
            }
        }
        int ds = getb(a, c) + getb(b, d);
        int dq_rem = ds - 1, dq_add = 1 - ds;
        auto upd = [&](int u, int v, int adj, int dq) {
            int q0 = (int)S[u][v] + adj - 2;
            dU += ((q0 + dq) != 0) - (q0 != 0);
        };
        upd(a, b, 1, dq_rem);
        upd(c, d, 1, dq_rem);
        upd(a, d, 0, dq_add);
        upd(c, b, 0, dq_add);
        return dU;
    }

    void apply(int a, int b, int c, int d) {
        toggleb(a, b); toggleb(c, d);
        toggleb(a, d); toggleb(c, b);
        recompute();
    }
};


struct Stat {
    long long legal = 0;
    int min_dU = 1 << 30;
    long long n_best = 0;
    long long improving = 0;
    long long tied = 0;
    long long mismatches = 0;
};

static Stat enum_all_1step(const Graph99& G) {
    std::vector<std::pair<int, int>> edges;
    for (int i = 0; i < N; ++i)
        for (int j = i + 1; j < N; ++j)
            if (G.getb(i, j)) edges.push_back({i, j});
    int E = (int)edges.size();
    Stat st;
    auto consider = [&](int a, int b, int c, int d) {
        int du = G.eval_dU(a, b, c, d);
        Graph99 H = G;
        H.apply(a, b, c, d);
        if (G.caisc() - du != H.caisc()) st.mismatches++;
        st.legal++;
        if (du < 0) st.improving++;
        if (du == 0) st.tied++;
        if (du < st.min_dU) { st.min_dU = du; st.n_best = 1; }
        else if (du == st.min_dU) st.n_best++;
    };
    for (int i = 0; i < E; ++i) {
        int a = edges[i].first, b = edges[i].second;
        for (int j = i + 1; j < E; ++j) {
            int c = edges[j].first, d = edges[j].second;
            if (c == a || c == b || d == a || d == b) continue;
            // Orientation 1: (a,d) and (c,b)
            if (!G.getb(a, d) && !G.getb(c, b)) consider(a, b, c, d);
            // Orientation 2: (a,c) and (d,b)
            if (!G.getb(a, c) && !G.getb(d, b)) consider(a, b, d, c);
        }
    }
    return st;
}

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "Usage: exact_2switch_enum <in.edges>\n";
        return 2;
    }
    Graph99 G;
    std::string err = G.load(argv[1]);
    if (!err.empty()) {
        std::cerr << "error: " << err << "\n";
        return 1;
    }
    int deg_viol = G.deg_viol();
    std::cout << "Loaded " << argv[1] << " CAISc=" << G.caisc() << "/4950 (unsat=" << G.unsat
              << ", edges=" << G.edges() << ", deg_viol=" << deg_viol << ")\n";
    Stat st = enum_all_1step(G);
    std::cout << "legal 2-switches: " << st.legal << "\n";
    if (st.legal == 0) {
        std::cout << "min_dU=n/a (no legal 2-switch)\n";
        std::cout << "improving moves (dU<0): 0 | tied moves (dU=0): 0\n";
        std::cout << "delta cross-check mismatches: " << st.mismatches << "\n";
        std::cout << "strict 1-step 2-switch local optimum: n/a (no legal 2-switch)\n";
        return st.mismatches == 0 ? 0 : 1;
    }
    std::cout << "min_dU=" << st.min_dU << " (best 1-step neighbour CAISc=" << (G.caisc() - st.min_dU)
              << ", reached by " << st.n_best << " moves)\n";
    std::cout << "improving moves (dU<0): " << st.improving << " | tied moves (dU=0): " << st.tied << "\n";
    std::cout << "delta cross-check mismatches: " << st.mismatches << "\n";
    if (deg_viol != 0) {
        std::cout << "strict 1-step 2-switch local optimum: n/a (graph is not 14-regular)\n";
    } else {
        bool strict = (st.improving == 0 && st.tied == 0);
        std::cout << "strict 1-step 2-switch local optimum: " << (strict ? "yes" : "no") << "\n";
    }
    return st.mismatches == 0 ? 0 : 1;
}
