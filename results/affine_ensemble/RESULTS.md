# Two-member affine binary-BP ensemble

Seven primary-code experiments used the same `p=0.05`, 20-iteration, six-iteration-tail settings as the distance baseline. For each code, two deterministic augmented matrices append one distinct weight-one splitter row with odd overlap on the selected stabilizer. The injected representative supplies each added syndrome bit. Binary BP runs on both matrices and the two `P(error=1)` traces are averaged before conversion back to an ensemble LLR.

| Code | Splitter qubits | First syndrome match | First-representative result | Tail `|time mean|` | Tail mean `|LLR|` |
|---|---:|---:|---|---:|---:|
| Surface toric d=3 | 0, 2 | 2 | exact representative | 27.909280 | 27.909280 |
| Surface toric d=7 | 0, 6 | 2 | exact representative | 35.985891 | 35.985891 |
| Color d=3 | 4, 3 | 2 | logical failure | 2.804666 | 2.804666 |
| Color d=7 | 2, 7 | 3 | exact representative | 3.961039 | 3.961039 |
| Color d=11 | 11, 1 | 3 | exact representative | 8.201019 | 8.201019 |
| `[[72,12,6]]` BB | 18, 2 | 3 | exact representative | 36.043653 | 36.043653 |
| `[[144,12,12]]` Gross | 2, 18 | 3 | exact representative | 36.043653 | 36.043653 |

The affine conditioning eliminates the ordinary BP/BP4 first-versus-complement trace equality: the added syndrome bit flips between representatives because every splitter has odd overlap with the stabilizer. The resulting large, same-sign tail LLRs show confident rather than cancellation-dominated marginals. Six of seven first-representative runs recover the exact injected error; color d=3 instead finds a syndrome-valid logical alternative.

This is an oracle-conditioned initialization diagnostic, not a deployable decoder comparison. A practical affine decoder must enumerate, infer, or select the virtual syndrome without using the injected error.
