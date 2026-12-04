# Figure placement and accessibility

The article places the figures and their captions in order. Use the following alt text in website rendering and keep each caption once.

## Figure 1: images/figure-01-swebench-pro-v2-en.png

Alt: SWE-bench Pro V2 HARD-51 results separating tasks run on local Inkling from direct Opus edits

Caption: Figure 1. Stratified 12-task slice of SWE-bench Pro V2 (HARD-51). A: cost in USD, wall time, and exact split showing which tasks invoked Inkling 2 Mini on the RTX 4080 (green, 4/5 passed; red with GPU on ProtonMail) versus which tasks Opus handled directly by chaining hl-worker edit (gray, 6/7 passed; red without GPU on NodeBB). B: cost and published accuracy of frontier references plus the trace-audit caveat.

## Figure 2: images/figure-02-terminal-bench-v41-en.png

Alt: Terminal-Bench v4.1.0 accuracy versus cost against tbench.ai and sub-check progress across all 12 tasks

Caption: Figure 2. Official Terminal-Bench v4.1.0 run (CPU <=8 GB slice, 30-minute cap, n=12). A: homelab-llm (green, 33.3% with 95% Wilson error bar 14%–61%, at $1.33/task) against paid tbench.ai submissions (gray, 8-hour cap) on a log cost scale. B: sub-check pass rates across the 12 tasks (278/339 aggregate = 82.0%; 111/172 = 64.5% excluding react-lead-form; 59.4% task mean). Four tasks reached the 30-minute cutoff: three failed in flight (red) and interleaved-vigenere passed 6/6 at the buzzer (green).

## Figure 3: images/figure-03-travel-ruter-comparison-en.png

Alt: Comparison across the nine production Travel Ruter issues for solo Opus, homelab-llm, DeepSeek V4.1 Flash, and solo Inkling

Caption: Figure 3. Direct comparison across the nine main production Travel Ruter issues. A: hidden evaluation tests passed (out of 60) and clean commits (out of 9). B: total API-equivalent cost in USD. C: total wall time in minutes. Bottom: hard-debugging case (#2980) and frozen held-out summary.

## Figure 4: images/figure-04-economics-local-vs-subscriptions-en.png

Alt: 3-year cumulative cost of a €2,500 rig versus pay-as-you-go DeepSeek, open-weight subscriptions, and estimated electricity

Caption: Figure 4. The real economic verdict (€0.18/kWh; 1 USD ≈ €0.95). A: 36-month cumulative cost in euros of buying a €2,500 rig (plus active and idle power) versus paying for the exact same heavy benchmark volume on DeepSeek V4.1 Flash (~€35/month off-peak/peak midpoint), capped flat-rate plans (OpenCode Go, NanoGPT Pro), and running an already-owned GPU strictly locally (excluding Opus orchestrator spend). B: measured GPU runtime in ledger.sqlite (10 days) and estimated active electricity versus 24/7 whole-system idle draw [4, 5, 6].
