"""Build an unmodified and an instrumented IonQ Beam adapter for paired studies."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess

UPSTREAM = "5100dc0520672ed2c5b3801f02e62eeb88bd3613"

BRIDGE = r"""
#include <cstdint>
#include <vector>
#include "beam_search.hpp"

using ldpc::bp::BeamSearchDecoder;
using ldpc::bp::BpSparse;

struct Instance {
    BpSparse matrix;
    BeamSearchDecoder decoder;

    Instance(int m, int n, int edges, const int* rows, const int* columns,
             double p, int rounds, int width, int initial, int per_round)
        : matrix(m,n,edges), decoder(matrix, std::vector<double>(n,p),
                                   rounds,width,1,initial,per_round) {
        // The released Cython adapter visits rows in CSR order.
        for (int i=0; i<edges; ++i) matrix.insert_entry(rows[i],columns[i]);
    }
};

extern "C" void* beam_create(int m, int n, int edges, const int* rows, const int* columns,
                             double p, int rounds, int width, int initial, int per_round) {
    return new Instance(m,n,edges,rows,columns,p,rounds,width,initial,per_round);
}

extern "C" void beam_drop(void* raw) { delete static_cast<Instance*>(raw); }

extern "C" void beam_decode(void* raw, const uint8_t* input, int quota, int min_depth,
                            int sweep_cap, uint8_t* out, int64_t* facts, double* root_llr,
                            double* terminal_llr, int* trace, int trace_capacity) {
    auto& d = static_cast<Instance*>(raw)->decoder;
    const int n=d.bit_count;
    std::vector<uint8_t> syndrome(input,input+d.check_count);
    std::fill(facts,facts+12,0);
    facts[1]=-1;
    if (std::none_of(syndrome.begin(),syndrome.end(),[](auto b){return b;})) {
        // BeamSearchDecoder.decode in the official Cython adapter.
        std::fill(out,out+n,0);
        facts[1]=0;
        facts[3]=1;
        facts[4]=1;
        facts[10]=1;
        return;
    }
    d.num_results=quota;
#ifdef MEASURE_BEAM
    d.study_min_depth=min_depth;
    d.study_sweep_cap=sweep_cap;
    d.study_trace_requested=trace_capacity>0;
#endif
    d.decode(syndrome);
    std::copy(d.decoding.begin(),d.decoding.end(),out);
#ifdef MEASURE_BEAM
    facts[0]=d.study_updates;
    facts[1]=d.study_first_depth;
    facts[2]=d.study_prefix;
    facts[3]=d.study_hits.size();
    facts[4]=d.study_unique;
    facts[5]=d.study_duplicate_hits;
    facts[6]=d.study_repeated_pins;
    facts[7]=d.study_early_skip_conflict;
    facts[8]=d.study_exhausted_cap;
    facts[9]=d.study_calls;
    facts[11]=d.study_trace.size()/6;
    if (trace_capacity>0) {
        std::copy(d.study_root_llr.begin(),d.study_root_llr.end(),root_llr);
        std::copy(d.log_prob_ratios.begin(),d.log_prob_ratios.end(),terminal_llr);
        std::copy_n(d.study_trace.begin(),std::min(trace_capacity*6,(int)d.study_trace.size()),trace);
    }
#endif
}
"""

FIELDS = r"""
            int study_min_depth=0, study_sweep_cap=-1;
            bool study_trace_requested=false;
            int64_t study_updates=0, study_prefix=0;
            int study_first_depth=-1, study_unique=0, study_duplicate_hits=0;
            int study_repeated_pins=0, study_early_skip_conflict=0, study_exhausted_cap=0;
            int study_calls=0;
            std::vector<std::vector<uint8_t>> study_hits;
            std::vector<double> study_root_llr;
            std::vector<int> study_trace;

            bool study_hit(int depth, const std::vector<uint8_t>& candidate) {
                if (study_first_depth<0) {
                    study_first_depth=depth;
                    study_prefix=study_updates;
                }
                bool already=std::find(study_hits.begin(),study_hits.end(),candidate)!=study_hits.end();
                study_unique+=!already;
                study_duplicate_hits+=already;
                study_hits.push_back(candidate);
                return study_hits.size()==1 && depth<study_min_depth;
            }

            void study_step(int depth, int q, int bit, int it, bool matched) {
                if (study_trace_requested) {
                    study_trace.insert(study_trace.end(),{depth,q,bit,it,int(matched),int(study_updates)});
                }
            }
"""


def instrument(source):
    """Insert observations and optional stops while preserving native decisions."""
    def patch(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise ValueError(f"upstream source changed around {old!r}")
        source = source.replace(old, new)

    patch("            bool converge;", "            bool converge;\n" + FIELDS)
    patch("                // initial bp iterations", """                study_updates=study_prefix=0;
                study_first_depth=-1;
                study_unique=study_duplicate_hits=study_repeated_pins=0;
                study_exhausted_cap=study_early_skip_conflict=study_calls=0;
                study_hits.clear();
                study_root_llr.clear();
                study_trace.clear();

                // initial bp iterations""")
    patch("                for (int it = 1; it <= this->initial_iters; it++) {",
          "                for (int it = 1; it <= this->initial_iters; it++) {\n"
          "                    study_updates+=edge_msgs_length;")
    patch("                    this->iterations = it;\n\n                    if (this->converge)",
          "                    this->iterations = it;\n"
          "                    study_step(0,-1,-1,it,this->converge);\n"
          "                    if (study_trace_requested) study_root_llr=this->log_prob_ratios;\n\n"
          "                    if (this->converge)")
    patch("                        sol_so_far++;\n                        if (sol_so_far == this->num_results) {",
          "                        sol_so_far++;\n"
          "                        if (study_hit(0,this->decoding) || sol_so_far == this->num_results) {")
    patch("                    converged_value[0] = cur_decoding[min_idx];",
          """                    study_early_skip_conflict=(cur_decoding[min_idx]!=this->decoding[min_idx]);
#ifdef FIX_ROOT_SKIP
                    converged_value[0] = this->decoding[min_idx];
#else
                    converged_value[0] = cur_decoding[min_idx];
#endif""")
    patch("                        // Initialize bit_to_check_msg from the best paths in the previous round",
          """                        const int study_q=fixed_indices[start + list_ele][round];
                        int study_active=edge_msgs_length;
                        for (int i=0; i<=round; ++i) {
                            const int q=fixed_indices[start + list_ele][i];
                            bool duplicate=false;
                            for (int j=0; j<i; ++j) duplicate|=(q==fixed_indices[start + list_ele][j]);
                            study_repeated_pins+=duplicate && i==round;
                            if (!duplicate) study_active-=this->pcm.iterate_column(q).entry_count;
                        }
                        // Initialize bit_to_check_msg from the best paths in the previous round""")
    patch("                        for (int it = 1; it <= this->iters_per_round; it++) {",
          """                        for (int it = 1; it <= this->iters_per_round; it++) {
                            if (study_sweep_cap>=0 && study_first_depth>=0 &&
                                study_updates-study_prefix+study_active>int64_t(study_sweep_cap)*edge_msgs_length) {
                                study_exhausted_cap=1;
                                return this->decoding;
                            }
                            study_calls+=(it==1);
                            study_updates+=study_active;""")
    patch("                            this->iterations = it;\n\n                            if (this->converge)",
          "                            this->iterations = it;\n"
          "                            study_step(round+1,study_q,bit_val,it,this->converge);\n\n"
          "                            if (this->converge)")
    patch("                                sol_so_far++;\n                                if (sol_so_far == this->num_results) {",
          "                                sol_so_far++;\n"
          "                                if (study_hit(round+1,cur_decoding) || sol_so_far == this->num_results) {")
    return source


def build(upstream, output):
    head = subprocess.check_output(["git", "-C", upstream, "rev-parse", "HEAD"], text=True).strip()
    if head != UPSTREAM:
        raise ValueError(f"expected upstream {UPSTREAM}, found {head}")
    includes = upstream / "decoder" / "src_cpp"
    output.mkdir(parents=True, exist_ok=True)
    shim = output / "beam_bridge.cpp"
    shim.write_text(BRIDGE)
    observed = output / "observed"
    observed.mkdir(exist_ok=True)
    (observed / "beam_search.hpp").write_text(instrument((includes / "beam_search.hpp").read_text()))
    instrumented = [f"-I{observed}", "-DMEASURE_BEAM"]
    builds = (("native", []), ("observed", instrumented),
              ("root_skip_fixed", [*instrumented, "-DFIX_ROOT_SKIP"]))
    for name, flags in builds:
        # Quoted includes find beam_search.hpp in the declared search order.
        subprocess.run(["g++", "-std=c++17", "-O3", "-shared", "-fPIC", *flags,
                        f"-I{includes}", str(shim), "-o", str(output / f"{name}.so")], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.upstream.resolve(), args.output.resolve())
