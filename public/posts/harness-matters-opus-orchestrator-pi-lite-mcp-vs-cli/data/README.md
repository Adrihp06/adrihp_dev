# Part 2 reproducibility data

- `table-01-harness-comparison.csv`: four `pi` harnesses compared on `#804` and `#2521` with identical local `Inkling 2 Mini UD-IQ3_XXS` on `InklingEngine` (45-minute cap), plus the solo `Opus 5.5` reference.
- `table-02-solo-vs-orchestrated.csv`: direct ablation across the nine main Travel Ruter issues comparing frozen `Inkling 2 Mini` (`UD-Q3_K_XL` + `pi-adapted` LoRA, 60K, 100% VRAM) solo in vanilla `pi` versus orchestrated in `homelab-llm` (`Opus 5.5` + `pi-lite` + Rust CLI).
- `table-03-mcp-vs-cli.csv`: controlled A/B/C comparison across the same nine Travel Ruter issues (`Opus 5.5` solo vs. `Opus + Inkling` via client MCP vs. `homelab-llm` Rust CLI in Bash-only mode), `n = 1` per arm, API-equivalent list pricing.
- Regenerate all Part 2 figures with: `python3 web/draw_figures.py --lang en`.
