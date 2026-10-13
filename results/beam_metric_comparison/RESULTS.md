# Does the best half-stabilizer diagnostic make the best beam brancher?

Mostly for decoding success, not for search efficiency.

- The per-code diagnostic leader tied for the best logical-then-syndrome success on **18 of 19 codes**.
- Once mean branches breaks success ties, it was the best selector on only **10 of 19 codes**.
- Across all 291 held-out pairs, the trained-leader policy achieved **90.4% logical success** and **96.6% syndrome success** with **4.02 mean branches**.
- A single fixed metric, **uncertainty × instability**, achieved the highest pooled logical success at **93.5%**, though it used **5.79 mean branches**.
- The decisive counterexample is the **4D toric L=2** code: the training split chose message sign changes, which reached **31.25% logical success**, while uncertainty × instability reached **100%**.
- Training directed AUROC had moderate association with logical success (Pearson **0.596**, Spearman **0.480**), weak association with syndrome success, and essentially no association with branch count.

The result supports code-adaptive branching, but support-recovery AUROC alone is not a sufficient objective. A beam-specific selector should learn from held-out logical success and search cost, not only from how cleanly a diagnostic ranks the known stabilizer support.

## Experiment contract

The experiment uses binary X-sector BP, a deterministic train/test split of the exhaustive half-stabilizer pairs, and identical held-out pairs for all selectors. The beam-search mechanics follow the Beam Search Decoder's masked-variable branching, warm starts, and signed-LLR path pruning. To keep this comparison tractable, it uses parallel sum-product BP, beam width 4, 10 initial iterations, 4 iterations per round, and at most 4 rounds. This is a controlled selector comparison, not a reproduction of the paper's min-sum circuit-level results.
