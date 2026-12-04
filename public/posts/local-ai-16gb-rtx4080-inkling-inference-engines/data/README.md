# Part 1 reproducibility data

- `inference-engines.csv`: measured prefill and decode throughput (tokens/s) on real ~11-12K code prompts and long prompts (~95K) on the single NVIDIA RTX 4080 16 GiB server.
- Note on the final production row (`InklingEngine v0.3.0` with `UD-Q3_K_XL + pi LoRA` at 60K context): standalone `11K` tokens/s fields are intentionally left blank because that build was evaluated directly by real agent step time (`17.5s` vs `18.2s` for `UD-IQ3_XXS`) rather than re-running the synthetic 11K throughput probe.
- Regenerate all Part 1 figures with: `python3 web/draw_figures.py --lang en`.
