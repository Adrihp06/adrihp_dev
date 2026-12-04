---
title: "Real Local AI on 16 GiB: Consumer Hardware, Inkling 2 Mini, and the Inference Engine Battle"
pubDate: 2026-12-02
description: "Measured benchmarks of llama.cpp, Strata, maya-ik2, Tintero, and InklingEngine on a 16 GiB RTX 4080, plus LoRA attention merging, parallelism, and the 64K CPU-offload trap."
tags: ["local-ai","inference","engineering"]
draft: false
language: "en"
author: "Adrián Hernández Padrón"
cover: "/posts/local-ai-16gb-rtx4080-inkling-inference-engines/images/figure-02-engines-speed-en.png"
---

*From 33 to 124 tokens per second on an RTX 4080: how much came from the engine, how much from quantization, and why not a single megabyte can spill out of VRAM.*

## Abstract

When Inkling 2 Mini (Thinking Machines Lab) came out with strong coding benchmark results and the appeal of running an agentic coding model locally, I decided to test it thoroughly on my consumer GPU: an NVIDIA RTX 4080 with 16 GiB of VRAM. Official specs place the native distribution (~20–21 GB of weights in NVFP4 and MXFP8) on machines with at least 32 GB of VRAM or unified memory. However, quantized builds fit entirely inside 16 GiB with enough headroom left for a practical context window and iterative coding work.

This article is the first part of a three-part series of controlled experiments measuring how far local AI on consumer hardware goes in real software engineering on the Travel Ruter repository (>15,000 files in TypeScript/React and Python/FastAPI). In Part 1, I draw the line between real consumer hardware and data-center open-weight models, compare five local models against a cheap cloud baseline (`DeepSeek V4.1 Flash`) on five production issues, and walk through optimizing the inference stack on the exact same RTX 4080. Without changing GPUs, moving from our starting point (`UD-Q4_K_XL` spilling experts to RAM on `llama.cpp`) to a specialized Rust and CUDA engine (`InklingEngine v0.3.0`) running 100% in VRAM (`UD-IQ3_XXS`) lifted real ~11–12K-token code prompts from 33.5 to 124.2 tokens per second in generation (3.7× overall, of which ~1.5× is the pure engine gain over `llama.cpp` at the same quantization) and from 575 to 4,749 tokens per second in prefill (8.3× overall; ~2.2× pure engine gain). Stepping up to `UD-Q3_K_XL` and merging the `pi-adapted` LoRA adapter into the 96 attention tensors showed an initial 16% to 32% step-time reduction, while capping context at 60K tokens with `--offload off` prevented a silent single-layer CPU spill that made the server five times slower under real workload. These results solve the physical speed bottleneck on 16 GiB; they do not by themselves mean a local model replaces a frontier model without a dedicated harness and orchestration layer, which we examine in Part 2.

## 1. Open Weights vs. Real Consumer Hardware

### 1.1 Publishing weights does not make a model local AI

Public discussion around open models routinely mixes two categories that look nothing alike in practice. On one side are **open-weights models**: their parameters are downloadable, anyone can inspect or self-host them, and independent inference providers can serve them competitively. On the other side is what I consider **real local AI**: a model that fits and runs smoothly on consumer hardware, meaning desktop GPUs originally built for gaming or home workstations that we now repurpose for inference, even though prices have surged and top NVIDIA cards are almost impossible to buy at MSRP.

A recent release illustrates that gap better than any abstract argument. On December 1, 2026, Amazon Frontier Model Research released Amazon Ergo, an open-weights *Mixture of Experts* (MoE) coding model with 1.1 trillion total parameters (55 billion active per token) and a 1-million-token context window [1]. Its full BF16 weights take about 2.22 TB; at 8-bit (MXFP8), 1.17 TB; and even in its 4-bit MXFP4 distribution it still exceeds 626–658 GB before reserving memory for context [1, 2]. Standing up hardware capable of holding and moving more than 600 GB at usable speed easily costs over €10,000, or requires multi-GPU data-center nodes. Having open weights is great news because third-party providers can host the model under different pricing, privacy, and contractual terms than closed models like Claude, GPT, or Gemini. Calling that "local AI", however, stretches the phrase past recognition.

### 1.2 The hardware landscape: the trap of capacity without bandwidth

Even narrowing down to single-box setups, the late-2026 hardware market involves sharp trade-offs worth understanding before buying anything or reading benchmarks:

- **NVIDIA consumer GPUs:** still set the pace for raw speed and software support (CUDA), but AI demand and supply constraints have broken street pricing. An RTX 5090 (32 GB GDDR7 and 1,792 GB/s of memory bandwidth) carries an official European price around €2,099, yet street listings run from €4,600 to over €5,500 [3]. Even discontinued last-generation cards like the 16 GB RTX 4080 sell above their original launch price.
- **AMD alternatives with larger VRAM:** cards such as the 32 GB Radeon AI PRO R9700 (~640 GB/s) or the 24 GB RX 7900 XTX (~960 GB/s, even higher bandwidth than the RTX 4080) deliver far more dedicated memory per euro than NVIDIA, and ROCm 7.2 has closed much of the historical gap with CUDA across engines like `llama.cpp` and `vLLM` [4]. If you need 24–32 GB of dedicated VRAM without paying extreme premiums, AMD is now a serious contender.
- **Intel options:** the Intel Arc Pro line (such as the 24 GB B60 at ~456 GB/s) looks attractive on paper for memory per euro [5], but its software stack and day-zero support for unusual architectures (like a looped MoE) still trail CUDA and ROCm.
- **Unified-memory boxes (`NVIDIA DGX Spark` and `AMD Ryzen AI Max+ 395 / Strix Halo`):** on paper, putting 128 GB of unified memory in a desktop box sounds like the dream. The catch shows up in **memory bandwidth**, the physical ceiling that governs single-stream token generation (*decode*). Both the NVIDIA DGX Spark (GB10 chip, 273 GB/s theoretical; launched at $3,999 and raised to $6,950 MSRP in October 2026 due to memory supply constraints, landing around €6,000–€8,150 with VAT in Europe for 128 GB) and AMD Ryzen AI Max+ 395 ("Strix Halo", 256 GB/s theoretical and ~215 GB/s sustained) sit on a 256-bit LPDDR5x bus [6, 7]. That is less than 40% of the bandwidth of a 2022 RTX 4080 (716.8 GB/s). Very sparse MoE models with ~3B active parameters remain usable on them, but dense models or larger active MoEs feel sluggish during long agentic coding loops.
- **Apple Silicon and MLX:** unified-memory Macs are a genuine, increasingly compelling option. Unlike 256-bit LPDDR5x systems, Max-tier (~614 GB/s on M5 Max) and Ultra-tier chips (up to 800–1,200 GB/s) combine large capacity with dedicated-GPU-class bandwidth [8]. Combined with the MLX framework and hardware Neural Accelerators, more models now receive Mac-optimized kernels, making Apple Silicon worth keeping in the conversation.

![Memory capacity versus bandwidth across local hardware and open-weight model footprints](/posts/local-ai-16gb-rtx4080-inkling-inference-engines/images/figure-01-hardware-landscape-en.png)

*Figure 1. Local hardware landscape in December 2026. A: memory bandwidth (GB/s), the physical limit governing token generation speed; 128 GB 256-bit LPDDR5x boxes (DGX Spark and Ryzen AI Max+ 395) fall below 40% of a dedicated RTX 4080. B: contrast between Amazon Ergo's weight footprint (626–658 GB even at 4-bit) and a real 16 GiB VRAM budget, where Inkling 2 Mini only fits completely after moving from native weights (~21 GB) to `UD-Q3_K_XL` + LoRA (13.0 GiB plus 2.2 GiB of KV cache). Sources: official vendor specs and RTX 4080 measurements [1, 3–8].*

## 2. The Test Machine and the 16 GiB Rule

The goal of this study is strictly pragmatic: push the hardware I already own at home without renting cloud GPUs. Every measurement, engine build, and repository test ran on the same home server, summarized in Table 1.

*Table 1. Exact hardware and OS specifications used across all measurements in this series.*

| Component | Specification | Practical impact on local inference |
| --- | --- | --- |
| GPU | NVIDIA GeForce RTX 4080 (`16,376 MiB` VRAM) | Ada Lovelace (`sm_89`), 716.8 GB/s GDDR6X, 320 W TDP, PCIe Gen 4. No native hardware FP4/NVFP4 support (Blackwell only). |
| CPU | Intel Core i5-13600KF (14 cores / 20 threads) | Supports AVX2, no AVX-512 (rules out hybrid CPU lanes that depend on AVX-512). |
| System RAM | 32 GB (`31 GiB` usable) | Tight headroom when an engine pins 10–15 GiB of experts in RAM while the host also runs tests or CI. |
| OS & runtime | Linux (Debian 13, kernel 6.12), Docker + NVIDIA Container Toolkit | Shared with real CI and test workloads (`load 2–30`), exposing CPU-offload slowdowns an idle lab box would hide. |

Understanding why 16 GiB of VRAM drives every technical choice in this article comes down to one rule. On every generated token, the GPU reads two things from memory: the active model weights and the **KV cache** (*Key-Value cache*), the working memory storing the conversation context (repository code, tool-call history, and prior reasoning). As long as both fit inside the RTX 4080's `16,376 MiB`, the card reads at 716.8 GB/s. The moment memory runs short and the engine pushes even a small slice into system RAM, every token has to cross PCIe Gen 4 x16 (~25–32 GB/s effective, roughly 22–28× slower) or wait on the CPU to compute those layers.

In a coding agent chaining dozens of turns (reading files, editing code, running tests, fixing errors), the gap between 30 t/s and 100+ t/s is not cosmetic: it determines whether a task takes five minutes or an hour. I therefore set a clear operational floor from day one: at least 70 tokens per second in generation while preserving enough real context to work on a production repository.

## 3. Screening Local Models on Real Code (`Travel Ruter`)

Before diving into inference engines, I wanted to see which models that fit on this machine actually solve real engineering issues. To avoid synthetic benchmarks disconnected from daily work, I evaluated five local models alongside `DeepSeek V4.1 Flash` (an inexpensive open-weights cloud API baseline) on the first five real Travel Ruter issues (`#1465`, `#2321`, `#1561`, `#2322`, and `#2323`).

Every model used the exact same agent (`pi`) in an isolated workspace, scored automatically against hidden evaluation tests the agent could never see, plus `typecheck`, `eslint`, architecture checks, and ~3,750 related project tests. Table 2 summarizes that initial screen.

*Table 2. Initial model screen on five real Travel Ruter issues (November 18, 2026). All local candidates ran on the same 16 GiB RTX 4080 with `llama.cpp` prior to engine tuning. For `Inkling 2 Mini`, we extended the per-issue cap to 2 hours (`#1465` and `#2322` passed the hidden tests but hit 120 min without committing) and I stopped it manually during the fifth issue (`#2323`) after crossing five cumulative hours.*

| Model | Architecture / size | Issues passed (hidden tests) | Related tests | Types / Lint / Arch | Total time (5 issues) | Decode (t/s) | Prefill (t/s) | Initial takeaway |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `deepseek-v4.1-flash` *(API ref.)* | Open weights in cloud | 5/5 (`42/42`) | 100% | yes / yes / yes | 66 min | n/a | n/a | Solid cheap cloud baseline. |
| `ornith-1.5-35b-a3b` | MoE 35B-A3B (`Q4_K_M`, 21 GB) | 5/5 (`42/42`) | 100% | yes / yes / yes | 65 min | 85–109 | 643–805 | Fast and reliable on `llama.cpp`; strong local baseline. |
| `qwen3.8-27b-pi-iq3` | Dense 27B (`IQ3`) | 4/5 (`40/42`) | 100% | yes / yes / yes | 64 min | 58–65 | 1,210–1,409 | Good code, but below 70 t/s because it is dense. |
| `qwen3.6-35b-a3b` | MoE 35B-A3B | 3/5 (`38/42`) | 100% | yes / yes / yes | 74 min | 75–79 | 837–880 | Weaker correctness than Ornith. |
| `gemma-4-26b-a4b` | MoE 26B-A4B | 1/5 (`24/42`) | failures | type fails in 4/5 | 37 min | 97–109 | 4,382–4,593 | Blazing fast, but misses types, lint, and hidden tests. |
| `inkling-2-mini` *(1st `llama.cpp Q4_K_XL` run)* | Looped MoE 26.4B (NVFP4 experts) | 4/4 tested *(2 no-commit at 2 h cap; stopped on `#2323`)* | 100% | yes (on 4 tested) | >310 min (21–120m/issue) | 33 | 573 | Best code judgment in manual review, but 2–11× slower. |

### What makes `Inkling 2 Mini` different and why it won on quality

At first glance, `Ornith 1.5` looked like the obvious winner: five for five in 65 minutes near 100 t/s. However, when I manually inspected every diff produced on the real codebase (a personal qualitative review over a single run per model, not a blind study), `Inkling 2 Mini` stood out above Ornith and Qwen in engineering judgment:

- On `#2321`, it wrote the cleanest fix and was the only model to preserve the light-mode selector in `index.css` that the others broke.
- On `#2322`, it delivered the tightest change set and strongest test coverage.
- On `#2323`, it was the only local model that also found and updated both end-to-end Playwright specs.

The technical reason behind that capability in such a compact footprint is an architecture combining two unusual ideas [9]:

1. **Fine-grained Mixture of Experts (MoE):** the model stores roughly 26.4 billion physical parameters across 128 experts per layer, but the router activates only 8 experts per token (~3.4 billion active parameters per pass) [9]. It carries the capacity of a mid-sized model at the compute cost of a small one.
2. **Looped transformer architecture:** rather than stacking 48 distinct layers (which would double memory requirements), `Inkling 2 Mini` has 24 physical layers arranged in three blocks (`6 + 12 + 6`). Layers `0–5` run once up front, the 12 middle layers (`6–17`) loop three times reusing the exact same weights, and layers `18–23` finish the pass [9]. The result acts like 48 logical layers (`6 + 3×12 + 6`, roughly 5.4 billion effective active parameters per token across the three middle passes [9]) inside the memory footprint of 24.

The initial price of that clever architecture was speed: in our first `llama.cpp` run, `Inkling 2 Mini` crawled at 33 t/s and burned over five hours across four issues. The central question was whether that slowdown was a hardware limit of the RTX 4080 or a consequence of engine, quantization, and offload choices.

## 4. The Inference Engine Battle on 16 GiB

To test this fairly, I fixed the hardware and used a consistent benchmark prompt drawn directly from Travel Ruter (10.8K tokens on `llama.cpp` and 12.1K tokens on `InklingEngine` from `Timeline.tsx`, generating 400 tokens at `temperature = 1.0`, the real sampling regime coding agents need to avoid looping), plus context-scaling checks up to 123K tokens.

Two metrics matter in daily agentic use:

- **Prefill (tokens/second):** how fast the engine reads your prompt and codebase context before emitting the first token. At 500 t/s, reading 20,000 tokens makes you wait 40 seconds every turn; at 4,700 t/s, it takes roughly four seconds.
- **Decode or generation (tokens/second):** how fast the model writes its reasoning and code edits.

I tested six CUDA engines and branches on the exact same RTX 4080. Each takes a different design stance and clarifies why the winner came out ahead.

### 4.1 `llama.cpp` and the Unsloth branch (`b12588` to `b12649`)

- **What it is built on and offers:** `llama.cpp` is the universal C++/CUDA engine for GGUF models. It supports hundreds of architectures, automatic GPU/RAM splitting (`--fit`), manual per-tensor placement (`-ot`), and recent builds (`b12649`, including Unsloth patches) added a major `q8_0` KV-cache fix (freeing ~4 GB of VRAM) plus a dynamic GPU expert cache (`--moe-cache-mib`).
- **What happened on the RTX 4080:** on `b12588` with `UD-Q4_K_XL`, `--fit` filled layers front-to-back and ended up spilling layers `6–17` (the exact block looped 3× per token) into CPU RAM, leaving generation at 33.5 t/s and prefill at 575 t/s on the `Timeline.tsx` benchmark (matching the 573 t/s average from the initial screen). Manually moving only the non-looped layers (`0–5` and `18–23`) to RAM barely budged decode to 38.6 t/s.

Here we ran a diagnostic check. Because the RTX 4080 (Ada) lacks hardware FP4/NVFP4 acceleration (Blackwell only), we manually requantized those experts to classic `Q4_K`. Speed was identical: 35–36 t/s. That proved NVFP4 was not the bottleneck; what slowed `llama.cpp` down was the massive per-token compute graph (~12,800 nodes from the 3× loop) in a general-purpose engine, compounded by RAM-resident experts.

In `b12649`, the KV-cache fix kept more experts in VRAM and raised `UD-Q4_K_XL` to 54.7 t/s at 11K, but a 95.6K prompt collapsed to 1.06 t/s (unusable for an agent). Enabling `--moe-cache-mib` (9.8 GB) prevented the collapse (62–64 t/s short, 45 t/s at 95.6K), at the cost of sluggish 300–790 t/s prefill. Dropping to `UD-IQ3_XXS` (100% in GPU at 128K), `llama.cpp b12649` jumped to 83.5 t/s decode and 2,200 t/s prefill (61.9 t/s at 113K). That cleared our 70 t/s bar, yet stayed well below the GPU's ceiling.

### 4.2 `Strata v0.2.19` (stock and with our 219-line C++/CUDA patch)

- **What it is built on and offers:** `Strata` (`strata-inkling`) is a specialized CUDA engine with custom packed formats (`SQ-15` and `SQ-10`) aimed at shrinking MoE memory footprints and speeding up long-prompt prefill.
- **What happened on the RTX 4080:** in 100% VRAM (`SQ-10` at 32K) the stock build reached 74 t/s, but broke down as soon as context grew, throwing out-of-memory (OOM) crashes on 10K–30K prompts. Inspecting the source revealed why: its fixed 1.28 GB VRAM reservation accounted for only 256 global KV positions and allocated the attention prefill workspace mid-prompt, crashing the engine mid-response. In addition, compressed KV cache (`--kv k8v4`, 8-bit keys and 4-bit values) segfaulted (`rc 139`), and hybrid mode (`SQ-15` with experts in RAM) fell back to CPU execution at 6.5 t/s.

We wrote a 219-line C++/CUDA patch (`strata-inkling-reserve-hybrid.patch`) that reserved the full KV cache and prefill workspace at startup, disabled the default drafter, and enabled direct DMA streaming of experts to the GPU (`STRATA_INK_M1_DMA=1`). The patch eliminated every OOM up to 123K tokens and lifted hybrid decode from 6.5 to 46.3 t/s with 2,150 t/s prefill on `SQ-15` at 64K (roughly matching `llama.cpp` on `IQ3_XXS` at 2,200 t/s), though decode remained below 70 t/s.

### 4.3 `maya-ik2` (`alesha-pro/maya-inkling-mini`)

- **What it is built on and offers:** a specialized descendant of Strata tailored to `Inkling 2 Mini`, with a smart strategy for 16 GiB GPUs when you want to keep `UD-Q4_K_XL` weights instead of dropping to 3-bit: pin all experts (14.7 GiB) in host RAM and dedicate all remaining VRAM to a dynamic hot-expert cache (`--cache-gb 60`), pulling misses over PCIe.
- **What happened on the RTX 4080:** it was the clear winner for running `Q4_K_XL` on 16 GiB, hitting 78.0 t/s at 64K and 74.3 t/s at 128K (1,740 t/s prefill), holding 52.2 t/s at 123K without collapsing. Still, it hit two practical snags on our server: its auxiliary CPU path required AVX-512 (missing on the `i5-13600KF`), and during a real agent run (`#2322`) a watchdog exit hung for over ten minutes releasing 14.7 GiB of pinned RAM, stalling the next run.

### 4.4 `Tintero v0.2.1` and `Atomic Engine` (ruled out at launch)

- **`Tintero v0.2.1`:** built for multi-request batching (`IK2_BATCH`), but requires 100% VRAM and only decoded `IQ4_NL`, `Q8_0`, or `NVFP4`, rejecting the `IQ2_XS` tensors inside Unsloth's 16 GiB quantizations.
- **`Atomic Engine`:** its Inkling-specific optimizations existed only for Apple Metal; its CUDA backend was not qualified for Inkling on an RTX 4080.

### 4.5 `InklingEngine v0.3.0` (from-scratch Rust + CUDA): the chosen engine and why it won

- **What it is built on and offers:** `InklingEngine` (`ManyGlue0/InklingEngine`, MIT license) is written from scratch in Rust and CUDA exclusively for `Inkling 2 Mini` [10]. That narrow focus is its superpower: instead of dispatching thousands of tiny graph nodes per token like `llama.cpp`, it fuses custom CUDA kernels specifically for the `6 + 12×3 + 6` looped block, cuts kernel-launch overhead, and packs KV cache in `q6`.
- **Why it won on our hardware:** once the model sits 100% in VRAM (`UD-IQ3_XXS` at 128K), measurements jump to 124.2 t/s decode (136 t/s short prompt) and 4,749 t/s prefill (5,115 t/s on an 8,192-token prompt, `pp8192`). Compared to our starting point (`UD-Q4_K_XL` spilling to RAM on `llama.cpp`), that is 3.7× decode and 8.3× prefill; isolating the engine strictly on identical `UD-IQ3_XXS` 100% in VRAM (`llama.cpp b12649`: 83.5 and 2,200 t/s), `InklingEngine`'s pure engine advantage is still ~1.5× in decode and ~2.2× in prefill. Even at 122.4K tokens of context it holds 3,245 t/s prefill and 97.3 t/s decode.
- **Its one weakness (and why it matters):** `InklingEngine` only delivers that speed when zero layers leave VRAM. Its CPU offload is static per whole layer with no dynamic expert cache like `maya-ik2`; trying `UD-Q4_K_XL` (which left layers `18–23` on CPU) started at 65 t/s on short prompts but hung for over 17 minutes (0% GPU, 200% CPU) on a 95.6K prompt.

That trade-off set a clear engineering target: `InklingEngine v0.3.0` was the winning engine, provided we tuned quantization, adapter merging, and context size so not a single megabyte ever touched CPU RAM.

![Decode and prefill speed comparison across inference engines on an RTX 4080](/posts/local-ai-16gb-rtx4080-inkling-inference-engines/images/figure-02-engines-speed-en.png)

*Figure 2. Measured `Inkling 2 Mini` throughput on the same 16 GiB RTX 4080 (real 10.8K–12.1K-token prompt from `Timeline.tsx`, `temperature = 1.0`). The vertical dashed line marks the 70 t/s operational target. Red bars mark configurations that collapsed or hung on long prompts. Same-GPU reference: tuned `Ornith 1.5 35B-A3B` on `llama.cpp` reached 92.0 t/s decode and 2,851 t/s prefill.*

## 5. Quantization, LoRA Merging, Speculative Decoding, Parallelism, and Final Context

With `InklingEngine` chosen, five practical engineering decisions separated a fast demo from a reliable daily coding worker.

### 5.1 Quantization: choosing among `Q4_K_XL`, `IQ3_XXS`, and `Q3_K_XL`

**Quantization** stores model weights with fewer bits per number to shrink memory usage, much like compressing an image while keeping critical detail intact. In Unsloth's dynamic quantizations (`UD-*`), sensitive layers such as attention matrices stay at high precision (`Q8_0` or `Q6_K`), while the 128 MoE experts that dominate file size drop to 3 or 4 bits.

Rather than guessing, we checked two metrics published in `InklingEngine`'s quantization tables against an 8-bit (`Q8`) reference [10]: **KL divergence (`KLD`)**, which measures how far the quantized probability distribution drifts from `Q8` (lower is better), and **Top-1 match**, the share of tokens where the quantized model picks the exact same top word as `Q8`.

*Table 3. Progression of `Inkling 2 Mini` quantizations tested on the 16 GiB RTX 4080. KLD and Top-1 figures come from `InklingEngine` documentation [10]; runtime behavior and turn times are our own measurements.*

| Variant | Size on disk | KLD vs. Q8 | Top-1 vs. Q8 | Measured behavior on `InklingEngine` | Decision |
| --- | --- | --- | --- | --- | --- |
| `UD-Q4_K_XL` | ~18 GB | `0.0107` | 98.0% | Spills 4–6 layers to CPU; hangs at 95.6K | Ruled out on `InklingEngine` (kept for `maya-ik2`). |
| `UD-IQ3_XXS` | 11.0 GiB | `0.0269` | 94.7% | 100% GPU at 128K (124.2 t/s decode, 4,749 prefill) | Early winner (first iterations), noticeable quality loss on hard tasks. |
| `UD-Q3_K_XL` (`Old_Support`) | 12.7 GiB | `0.0174` | 96.3% | 100% GPU; equivalent real turn time (17.5 s vs. 18.2 s) | Quality upgrade with no practical speed penalty. |
| `UD-Q3_K_XL` + `pi-adapted` LoRA | 13.0 GiB | `Q3_K_XL` + RL for `pi` | n/a | 100% GPU at 60K (`--offload off`); initial −16% to −32% step time | Final frozen model (final Travel Ruter runs & external benchmarks). |

Stepping from `UD-IQ3_XXS` to `UD-Q3_K_XL` was one of the best trade-offs in the study: it cuts KL divergence by more than a third (`0.0269` down to `0.0174`), raises Top-1 match to 96.3%, still fits completely inside the RTX 4080, and kept equivalent real agent turn times (17.5 s vs. 18.2 s, though we did not re-run the isolated raw t/s micro-benchmark on `UD-Q3_K_XL`). One practical tip that saves hours of debugging: Unsloth publishes two GGUF layouts; the mainline layout (`Mainline_Support`, `inkling2_loop`) was rejected by `InklingEngine`, requiring the classic compatibility layout (`Old_Support`).

### 5.2 Surgical merging of the `pi-adapted` LoRA into `Q8_0` attention

A **LoRA** (*Low-Rank Adaptation*) is a small set of trained adapter matrices that specialize a base model for a workflow without retraining all 26.4 billion parameters. An official RL-trained adapter existed specifically for the `pi` agent's tool-calling loop: `harness-hub/Inkling-2-Mini-pi-adapted` (`lora-F16.gguf`, rank `r = 32`, `alpha = 64`).

The catch was that `InklingEngine` does not support dynamic runtime LoRA loading (`--lora`). Inspecting the adapter revealed a stroke of luck: it modifies only the 96 attention tensors (`blk.N.attn_{q,k,v,output}`), which `UD-Q3_K_XL` already stores at high precision (`Q8_0` and `Q6_K`), not 3-bit. We wrote a small script (`merge_lora_attn.py`) that dequantizes only those 96 matrices to `float32`, applies `W += (alpha / r) · (B @ A)`, requantizes them to `Q8_0`, and copies every remaining tensor and metadata byte-for-byte into a single 13.0 GiB GGUF file.

Comparing `UD-Q3_K_XL` before and after merging the adapter on the exact same issues and prompts (one run per issue at `temperature = 1.0`) showed a consistent positive signal: −16% tokens and −16% time per step on `#2521`, and −14% tool calls, −28% tokens, and −32% time per step on `#804`. With two issues and single runs this is an indication rather than a formal statistical proof, but the model wandered less before editing the right files and became our frozen artifact.

### 5.3 Speculative decoding (`MTP`, `DSpark`, `DFlash2`): why it won synthetic benches and lost on real code

**Speculative decoding** works like autocomplete inside the engine: a tiny draft model guesses two or three tokens ahead and the main model verifies them in one memory pass. In theory, high acceptance rates multiply decode speed nearly for free.

It is one of the most popular ways to post flashy local-AI speed records, yet our RTX 4080 tests showed why you should always verify it on real agent workloads:

1. **The `temperature = 0` illusion:** on deterministic (*greedy*) synthetic tests, drafters shine: `Strata` hit 150–167 t/s and `InklingEngine v0.4.0` with `DFlash2` hit 140 t/s. Coding agents, however, require sampling (`temperature = 1.0`) to explore fixes without looping. Under real sampling, `DSpark`'s acceptance rate dropped to 35–47% (~55% pure GPU).
2. **It eats the card's scarcest resource:** the drafter and its KV cache take 1 to 2.6 GiB of VRAM (causing 128K OOMs in `llama.cpp` and forcing context cuts or RAM spills in `Strata`).
3. **Worse end-to-end wall time:** trying `InklingEngine v0.4.0 + DFlash2` on a real issue (`#804`) stretched wall time to 31 minutes (versus the usual 11–14 minutes without a drafter on the same issue). Likewise, raising `Ornith 1.5` from `MTP 2` to `MTP 3` dropped speed from 92.0 to 72.4 t/s.

We kept speculative decoding turned off. On 16 GiB, every gigabyte spent on the main model and KV cache pays back more than a drafter.

### 5.4 Parallelism (`N = 1` vs. `N = 3`) and the 64K vs. 60K context trap

Two final production choices went against naive intuition.

First, **parallelism**: if you have three subtasks, should you run three agents concurrently against one RTX 4080? We tested a synthetic GPU-bound benchmark (three agents, each starting with a 20K-token prompt followed by four follow-up turns):

- **3 concurrent agents on `InklingEngine`:** 119.6 s measured (23 s per turn). Because the engine holds a single active KV cache, switching between three conversations forces repeated re-prefills.
- **3 concurrent agents on `llama.cpp --parallel 3`:** 77.8 s measured (7–14 s per turn), splitting VRAM across three slots.
- **3 serial agents on `InklingEngine` (`3 × 18.2 s`, calculated from the `N = 1` run):** 54.6 s estimated (2 s per turn with a hot KV cache).

Under continuous GPU load, queueing a single fast lane on `InklingEngine` (54.6 s) beats running three concurrently on the same engine by 2.2× (119.6 s) and beats `llama.cpp --parallel 3` by 1.4× (77.8 s). One honest caveat: this synthetic bench measures continuous GPU saturation; in real coding agents where the GPU sits idle during multi-minute test runs, light concurrency across independent tasks could recover some idle time. Still, on a single 16 GiB card we disabled parallel slots in our gateway to avoid KV-cache thrashing.

Second, **context window sizing**, which yielded the sharpest operational lesson of Part 1. We had already seen with `Ornith 1.5` that pushing context from 64K to 128K or 256K under `--fit` is never free: extra KV space evicts experts to RAM and slows every token by 10–30%, even on short prompts. With our final 13.0 GiB `Inkling 2 Mini` build, starting at 64K (65,536 tokens) sprung an even subtler trap:

- Without an explicit guard, `InklingEngine` saw it was half a gigabyte short and silently moved a single expert layer out of 24 (`layer 5`, just 0.5 GiB) into CPU RAM.
- On an idle server, the model still posted 64.8 t/s and looked fine. The moment the same host started running `vitest`, `eslint`, or background CI builds, that single 0.5 GiB layer on CPU made the agent five times slower, invalidating the run.

The fix was simple and strict: trim just 4,096 tokens of context (from 64K to 60K, i.e., 61,440 tokens) and pass `--offload off` as a mandatory launch flag so the server fails immediately instead of silently degrading to CPU. With 4K trimmed, all 24 of 24 layers plus the full `q6` KV cache fit in 15.2 of 16.0 GiB of VRAM, eliminating PCIe traffic and CPU contention.

![Serial versus parallel execution and 64K versus 60K VRAM budget on 16 GiB](/posts/local-ai-16gb-rtx4080-inkling-inference-engines/images/figure-03-parallel-and-vram-en.png)

*Figure 3. Two critical configuration choices on 16 GiB. A: wall time for three agents with 20K initial prompts and four follow-up turns in a GPU-bound synthetic benchmark; three serial sessions on `InklingEngine` (`3 × 18.2 s = 54.6 s`, calculated from `N = 1`) beat both `llama.cpp` batching (77.8 s) and concurrent `InklingEngine` (119.6 s). B: VRAM budget for the final `UD-Q3_K_XL` + `pi-adapted` LoRA build (13.0 GiB); lowering context from 64K to 60K with `--offload off` prevents layer 5 (0.5 GiB) from spilling silently to CPU and multiplying latency 5× during host test runs.*

### Frozen inference stack

With every component verified, this is the local stack frozen for the rest of the series (final Travel Ruter runs, SWE-bench Pro V2, and Terminal-Bench `v4.1.0`):

- **Engine:** `InklingEngine v0.3.0` inside an isolated network-free CUDA container (`--network none`).
- **Model:** `Inkling-2-Mini-UD-Q3_K_XL-old-pi.gguf` (13.0 GiB, with the 96 attention tensors merged from `pi-adapted` in `Q8_0`).
- **Context and memory:** 60K context (61,440 tokens), `q6` KV cache, and mandatory `--offload off` (15.2 / 16.0 GiB VRAM, 0 CPU layers).
- **Sampling and serving:** `temperature = 1.0`, `top_p = 1.0`, `max_tokens = 6,144`, no speculative drafter, served in a single queue through the OpenAI-compatible local gateway of `homelab-llm` (with automatic 15-minute idle unload and SQLite telemetry).

## 6. Wrap-up and Next Step: From a Fast Engine to a Useful Agent

Part 1 shows that real local AI on 16 GiB is physically viable, provided you respect the hardware's hard rule: the entire model and its context must stay in GPU VRAM with zero silent spills to RAM. On the exact same RTX 4080, choosing the right architecture (`Inkling 2 Mini`), moving from a general-purpose engine to a custom one (`InklingEngine`), picking the quantization sweet spot (`UD-Q3_K_XL`), merging the LoRA at high precision, and locking context at 60K with `--offload off` turned an unusable 33 t/s first try into a stable 100%-VRAM stack with turn times matching our fastest configuration.

Raw speed, however, is only half the story. Drop this same local model on its own into a 15,000-file repository and a quantized 26B model still wanders, burns turns searching poorly, or loses the plot after context compactions. What turned this local stack into a system capable of matching Claude Opus 5.5 on our production repo at 59% lower cost (and cutting up to 90% on external benchmarks, though trading off quality on long tasks) was not another CUDA kernel, but the hybrid system we built around it, which we call **`homelab-llm`**: a frontier orchestrator directing the local worker through the minimal `pi-lite` harness and a Rust CLI (`hl-worker`) in Bash-only mode. We dissect that entire layer in [Part 2](/blog/harness-matters-opus-orchestrator-pi-lite-mcp-vs-cli).

## References and Methodological Notes

[1] Amazon Frontier Model Research. *Amazon Ergo (`Amazon-FMR/Ergo`)*. Parameter counts (1.1T total, 55B active), context window (1M), and weight footprints in BF16 (2.22 TB), MXFP8 (1.17 TB), and MXFP4 (626–658 GB). Released December 1, 2026.

[2] Hugging Face. `Amazon-FMR/Ergo` model card and *Amazon Ergo Open-Weights License*. Accessed December 3, 2026.

[3] European retail GPU market tracking (RTX 5090 32 GB GDDR7, 1,792 GB/s; RTX 4080 16 GB GDDR6X, 716.8 GB/s). Accessed December 3, 2026.

[4] AMD. *Radeon AI PRO R9700 (32 GB, ~640 GB/s)*, *RX 7900 XTX (24 GB, ~960 GB/s)*, and *ROCm 7.2* local inference specifications. Accessed December 3, 2026.

[5] Intel. *Intel Arc Pro B60 (24 GB GDDR6, ~456 GB/s)* specifications and vLLM/OpenVINO/Vulkan support. Accessed December 3, 2026.

[6] NVIDIA. *NVIDIA DGX Spark* specifications (GB10 Grace Blackwell superchip, 128 GB unified LPDDR5x on 256-bit bus, 273 GB/s; launched at $3,999, revised to $6,950 MSRP in October 2026; ~€6,000–€8,150 with VAT in Europe). Accessed December 3, 2026.

[7] AMD. *Ryzen AI Max+ 395 ("Strix Halo")* specifications (up to 128 GB LPDDR5x-8000 on 256-bit bus, 256 GB/s theoretical / ~215 GB/s sustained). Accessed December 3, 2026.

[8] Apple. Apple Silicon unified memory architecture (M5 Max ~614 GB/s) and *MLX* framework with *Neural Accelerators*. Accessed December 3, 2026.

[9] Thinking Machines Lab. *Inkling 2 Mini*: looped MoE architecture (26.4B physical, 24 physical layers `6 + 12×3 + 6 = 48` logical, 128 experts with 8 active per token, ~5.4B effective active across the looped block, native NVFP4/MXFP8 weights, and DSpark drafter). Accessed December 3, 2026.

[10] `ManyGlue0/InklingEngine` (MIT). Rust + CUDA inference engine for Inkling 2 Mini and published quantization metrics KLD/Top-1 vs. Q8 (`Q4_K_XL`, `Q3_K_XL`, `IQ3_XXS`). Accessed November 27 to December 3, 2026.

- **Screening and quantization:** in-house evaluation of five local models plus `DeepSeek V4.1 Flash` on five real Travel Ruter issues (`#1465`, `#2321`, `#1561`, `#2322`, `#2323`), qualitative diff review, and before/after tests for `UD-Q3_K_XL` and the `pi-adapted` LoRA adapter (November 18–30, 2026).
- **RTX 4080 engine benchmarks:** measurements on `Timeline.tsx` (November 19–27, 2026), 219-line C++/CUDA `Strata` patch, three-agent concurrency benchmark (November 30, 2026), and frozen 60K `--offload off` configuration.
- **Recorded infrastructure failures:** `InklingEngine` `Q4_K_XL` hang at 95.6K, `llama.cpp b12649` collapse to 1.06 t/s, `maya-ik2` pinned-RAM release stall, GGUF layout incompatibility, and 5× slowdown from layer-5 CPU spill.
