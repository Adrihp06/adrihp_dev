# Figure placement and accessibility

The article places the figures and their captions in order. Use the following alt text in website rendering and keep each caption once.

## Figure 1: images/figure-01-hardware-landscape-en.png

Alt: Memory capacity versus bandwidth across local hardware and open-weight model footprints

Caption: Figure 1. Local hardware landscape in December 2026. A: memory bandwidth (GB/s), the physical limit governing token generation speed; 128 GB 256-bit LPDDR5x boxes (DGX Spark and Ryzen AI Max+ 395) fall below 40% of a dedicated RTX 4080. B: contrast between Amazon Ergo's weight footprint (626–658 GB even at 4-bit) and a real 16 GiB VRAM budget, where Inkling 2 Mini only fits completely after moving from native weights (~21 GB) to UD-Q3_K_XL + LoRA (13.0 GiB plus 2.2 GiB of KV cache). Sources: official vendor specs and RTX 4080 measurements [1, 3–8].

## Figure 2: images/figure-02-engines-speed-en.png

Alt: Measured generation and prefill speed across inference engines on the RTX 4080 16 GiB

Caption: Figure 2. Measured throughput on real ~11–12K-token code prompts on the exact same RTX 4080 16 GiB. A: generation speed (decode, tokens/s); the dashed line separates setups that spill weights into system RAM (where latency collapses at long context) from 100% VRAM execution. B: prompt processing speed (prefill, tokens/s). All values come from our own server benchmarks [10–14].

## Figure 3: images/figure-03-parallel-and-vram-en.png

Alt: Parallel throughput versus per-agent speed and VRAM budget at 60K versus 64K

Caption: Figure 3. Concurrency and memory budget on 16 GiB VRAM. A: moving from 1 to 2 concurrent slots raises aggregate generation speed (111.7 to 166.9 t/s), while dropping per-agent speed by 25% (to 83.5 t/s) and cutting context in half; at 4 slots, per-agent speed falls by 44%. B: exact RTX 4080 16 GiB budget for UD-Q3_K_XL + pi-adapted LoRA: at 60K context the entire model stays inside VRAM (15.2 GiB); raising context to 64K exceeds the budget by ~0.3 GiB and forces a silent CPU offload of one layer that slows generation down fivefold.
