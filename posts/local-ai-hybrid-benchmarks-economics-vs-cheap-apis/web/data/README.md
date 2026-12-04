# Part 3 reproducibility data

- `table-01-swebench-pro-v2.csv`: deterministic stratified 12-task slice (`seed=42`) of `SWE-bench Pro V2 (HARD-51)` re-graded in pristine verifier containers, including exact local GPU request counts separating Inkling-backed tasks (5/12) from direct Opus `hl-worker edit` tasks (7/12).
- `table-02-terminal-bench-v41.csv`: deterministic stratified 12-task slice (`seed=42`, CPU <=8 GB, 30-minute cap) of `Terminal-Bench v4.1.0` run under Harbor's double-container protocol with genuine Inkling offload on 12/12 tasks.
- `table-03-travel-ruter.csv`: four-arm comparison across the nine main Travel Ruter issues (`Opus 5.5` solo, `homelab-llm`, clean post-mirror `DeepSeek V4.1 Flash`, and solo `Inkling 2 Mini`).
- `table-04-economics.csv`: economic comparison (Dec 2026, EUR 0.18/kWh, 1 USD ~= EUR 0.95) across a new EUR 2,500 rig, an owned GPU running `homelab-llm`, pay-as-you-go `DeepSeek V4.1 Flash` at the logged 10-day volume, `OpenCode Go`, and `NanoGPT Pro`.
- Regenerate all Part 3 figures with: `python3 web/draw_figures.py --lang en`.
