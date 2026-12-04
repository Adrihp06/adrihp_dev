---
title: "Three Real Benchmarks and the Economic Verdict: Does a Local RTX 4080 Pay Off Against Cheap Open-Weight APIs?"
pubDate: 2026-12-04
description: "Audited evaluation of homelab-llm on SWE-bench Pro V2, Terminal-Bench v4.1.0, and Travel Ruter, plus whole-system electricity and €2,500 rig economics vs. DeepSeek, OpenCode Go, and NanoGPT."
tags: ["local-ai","evaluation","economics"]
draft: false
language: "en"
author: "Adrián Hernández Padrón"
cover: "/posts/local-ai-hybrid-benchmarks-economics-vs-cheap-apis/images/figure-04-economics-local-vs-subscriptions-en.png"
---

*Outside our own repo the hybrid setup cuts cost sharply but loses accuracy on long tasks, and at today's hardware prices a cheap API still comes out ahead.*

## Abstract

In Part 1, we built a stable 100%-VRAM local inference stack on a 16 GiB RTX 4080 with `Inkling 2 Mini` and `InklingEngine v0.3.0`. In Part 2, we assembled **`homelab-llm`**, our full hybrid system: Claude Opus 5.5 as architect, Haiku 5.5 as read-only scout, the local gateway, the Rust CLI `hl-worker` in Bash-only mode (no client-side MCP), and the `pi-lite` harness wrapping the local model.

This third and final part takes `homelab-llm` outside our repository onto two demanding public benchmarks (`SWE-bench Pro V2 / HARD-51` and `Terminal-Bench v4.1.0`), contrasts it on our production codebase (`Travel Ruter`) against solo Opus 5.5 and DeepSeek V4.1 Flash, and closes with the real economic verdict. The results draw a sharp boundary. On `SWE-bench Pro V2`, `homelab-llm` solved `10/12` tasks (`83.3%`) at $0.82/task and 4.2 min/task, yet auditing the traces revealed that Opus bypassed the local model on 7 of the 12 tasks by chaining direct edits (`hl-worker edit`), invalidating that score as pure local-offload evidence and offering a broader lesson on benchmark transparency. On `Terminal-Bench v4.1.0`, where Inkling genuinely generated 70.7% of all tokens across all 12/12 tasks, cost fell to $1.33/task versus $14.30 for solo Opus 5.5 (−90.7%, though under unequal time budgets: a 30-minute cap vs. 8 hours official), while `all-pass` dropped to 33.3% (`4/12`, 95% CI: 14%–61%; 82.0% aggregate sub-checks, 59.4% mean per task). On `Travel Ruter`, `homelab-llm` matched solo Opus across the nine main development issues (`60/60`, 9/9, `7,931/7,931` related tests) at 59% lower API-equivalent cost ($0.72/task), while DeepSeek V4.1 Flash (on its clean post-mirror rerun) nearly swept the board (`59/60`, 8/9) for $0.07–$0.15/task. Once you factor in whole-system electricity, maintenance, Opus's orchestration bill, and a ~€2,500 rig against pay-as-you-go APIs and cheap open-weight subscriptions (`OpenCode Go`, `NanoGPT`), the takeaway is plain: we are moving in the right direction, but buying local hardware from scratch still does not pay back against these alternatives.

## 1. Methodology and Experimental Rigor

None of these experiments started as a leaderboard chase. They began with a practical engineering question: can a consumer 16 GiB GPU genuinely pull its weight in daily software development? We therefore built our first test bed on **Travel Ruter**, a production trip-planning web application (a >15,000-file TypeScript/React and Python/FastAPI monorepo with interactive maps, multi-day itineraries, saved places, and AI travel assistants). Every Travel Ruter task came from real issues already closed and deployed to production, letting us evaluate agents on the exact kind of work that had already gone through review and shipping weeks earlier.

Once the harness matured on our own codebase, we added two current public benchmarks (`SWE-bench Pro V2` and `Terminal-Bench v4.1.0`) to avoid home-field bias and see how `homelab-llm` behaves on unfamiliar repositories and domains. The goal of this closing article is not to claim our harness is the best in the world, but to lay out both its real advantages and the exact limits where it breaks down.

### 1.1 Isolation, hidden evaluation tests, and clean verification

To keep measurements clean and prevent solution leaks (such as the Git history incident documented in Part 2), we enforced four strict rules across the entire study:

1. **Hidden evaluation tests:** the agent can run existing repository checks (`typecheck`, `eslint`, unit and integration suites) while working, but never sees or modifies the issue-specific tests used to grade the fix. Those hidden tests are injected only after the run finishes.
2. **Per-base Git mirrors:** every workspace is cloned from a Git mirror trimmed strictly at the commit preceding the fix, with no future branches or history.
3. **Network-free isolated execution (`--network none`):** on external benchmarks, agent containers run offline without credentials and with zero direct orchestrator access to the root benchmark repository.
4. **Pristine verifier re-grading:** on `SWE-bench Pro V2` and `Terminal-Bench v4.1.0`, the agent's patch or artifacts are extracted and graded inside a brand-new verifier container using unmodified official grading scripts.

### 1.2 What we discarded along the way and statistical limits

Across sixteen days of experiments (November 18 to December 3, 2026), we quarantined every tainted run (the Git history leak, the contaminated prompt rule purged during tuning, disk-full failures, and infrastructure stalls) so none entered the final tables. Sample-size limits also deserve plain disclosure: our external runs use deterministic stratified slices (`seed=42`, no cherry-picking) of `n=12` tasks per public benchmark, and on Travel Ruter we tested `n=9` main issues plus six additional ones (3 subtle debugging tasks and 3 frozen held-out tasks). At `n=12`, each task shifts the score by 8.3 percentage points: the 95% Wilson confidence interval spans `55%–95%` for `10/12` (83.3%) and `14%–61%` for `4/12` (33.3%). These figures reveal cost/time patterns and real failure modes, not fine-grained leaderboard rankings.

## 2. Benchmark 1: External Multi-Repo Validation (`SWE-bench Pro V2 / HARD-51`)

### 2.1 Why `HARD-51` instead of `SWE-bench Verified`

For comparing against frontier agents on multi-repository software engineering, `SWE-bench Verified` is largely saturated in late 2026: frontier models already score roughly 90%–97% (on a quick verification smoke test, `homelab-llm` solved `django__django-16082` in 28 seconds for $0.12).

We chose `HARD-51` instead, a demanding subset of `SWE-bench Pro V2` (Scale AI, September 2026) [1]. It gathers the 51 tasks that tripped up at least two of five evaluated frontier families (`Claude Opus 5`, `GLM-5.3`, `Kimi K3`, `Inkling`, and `Gemini 3.8 Flash`); because the criterion is failing at least two families, a single strong model like `Opus 5` can still clear almost the whole set (98.0%) while other families fail those same instances. From those 51, we took a deterministic stratified slice (`seed=42`) of 12 tasks spanning all 11 repositories and all 4 languages (4 Python, 4 Go, 3 JavaScript, 1 TypeScript), with real patches ranging from 55 to 603 lines (330-line average).

### 2.2 Results: `10/12` (83.3%), $0.82/task, and 4.2 min/task

Running `homelab-llm` (Opus 5.5 + `hl-worker` CLI in Bash-only mode + isolated Docker container) across those 12 tasks and re-grading every patch in a pristine verifier produced Table 1 and Figure 1 (all costs are API-equivalent list prices).

*Table 1. Official results on the 12-task `HARD-51` slice of `SWE-bench Pro V2` (re-graded in pristine verifier containers).*

| Repository | Language | Official grade | Time | Turns | Cost (USD) | Local GPU calls | Patch |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `qutebrowser/qutebrowser` | Python | PASS (43/43) | 2.5 min | 24 | $0.49 | 0 (direct `edit`) | 128 L |
| `ansible/ansible` (`d720`) | Python | PASS (5/5) | 5.5 min | 31 | $1.44 | 0 (direct `edit`) | 603 L |
| `internetarchive/openlibrary` | Python | PASS (4/4) | 2.1 min | 21 | $0.72 | 0 (direct `edit`) | 375 L |
| `ansible/ansible` (`d624`) | Python | PASS (114/114) | 1.8 min | 15 | $0.38 | 4 (Inkling, minimal) | 55 L |
| `gravitational/teleport` | Go | PASS (1/1) | 2.8 min | 18 | $0.67 | 0 (direct `edit`) | 443 L |
| `future-architect/vuls` | Go | PASS (80/80) | 2.9 min | 21 | $0.63 | 6 (Inkling) | 254 L |
| `flipt-io/flipt`† | Go | PASS (2/2) | 3.3 min | 34 | $0.70 | 0 (direct `edit`) | 299 L |
| `navidrome/navidrome` | Go | PASS (1/1) | 2.8 min | 23 | $0.59 | 0 (direct `edit`) | 526 L |
| `protonmail/webclients` | JS | FAIL (2/3) | 11.6 min | 35 | $1.32 | 65 (Inkling) | 261 L |
| `element-hq/element-web` | JS | PASS (82/82) | 3.1 min | 17 | $0.56 | 12 (Inkling) | 300 L |
| `NodeBB/NodeBB` | JS | FAIL (310/311) | 3.2 min | 20 | $0.60 | 0 (direct `edit`) | 164 L |
| `tutao/tutanota` | TS | PASS (10/10) | 8.5 min | 54 | $1.77 | 21 (Inkling) | 546 L |
| Total / Mean | 11 repos | 10/12 (83.3%) | 50.1 min (4.2 min/t) | 313 (26.1/t) | $9.87 ($0.82/t) | 108 reqs (5/12 tasks) | 3,954 L |

*† On `flipt-io/flipt`, Opus called `hl-worker start` twice and our initial capture script read the first empty workspace; we recovered the 299-line patch already produced in the second workspace (zero extra model calls) and re-graded it in a pristine container (PASS 2/2).*

Reading these figures honestly requires placing **accuracy and cost side by side** against public references:

- **Accuracy below the frontier ceiling:** across all 51 `HARD-51` tasks, published references score `98.0%` for `Opus 5`, `90.2%` for `Haiku 5.5` and `GPT-6 Astra`, and `88.2%` for `Sonnet 5`, `GLM-5.3-Flash`, and `Kimi K3` [1]. Our `83.3%` (`10/12`, with both misses falling short by a single test: `2/3` on ProtonMail and `310/311` on NodeBB) sits below those full-set figures.
- **Mean cost of $0.82/task ($9.87 total):** where the full package stands out is spend, compared to published medians of $4.00–$7.21/task for `Opus 5` agents on SWE-bench Pro (and, as a separate production benchmark cost reference, CursorBench puts `Opus 5.5` at $2.91/task Medium up to $13.43/task Max at ~165 turns) [1].
- **Mean time of 4.2 min/task and 26.1 turns:** in Bash-only mode, Opus composed shell pipelines in 85% of calls (`257/301`). As a rough turn reference on an easier benchmark (`SWE-bench Verified`, hard 12-task slice in `SWE-bench/experiments`, `mini-v2.0.0`), standard harnesses take 37.7 to 110.7 API calls per task [2].

![SWE-bench Pro V2 HARD-51 results separating tasks run on local Inkling from direct Opus edits](/posts/local-ai-hybrid-benchmarks-economics-vs-cheap-apis/images/figure-01-swebench-pro-v2-en.png)

*Figure 1. Stratified 12-task slice of `SWE-bench Pro V2 (HARD-51)`. A: cost in USD, wall time, and exact split showing which tasks invoked `Inkling 2 Mini` on the RTX 4080 (green, 4/5 passed; red with GPU on ProtonMail) versus which tasks Opus handled directly by chaining `hl-worker edit` (gray, 6/7 passed; red without GPU on NodeBB). B: cost and published accuracy of frontier references plus the trace-audit caveat.*

### 2.3 The uncomfortable finding: why Opus skipped Inkling on 7 of 12 tasks (and what that says about benchmarks)

Stopping at the headline "83.3% on HARD-51 for $0.82/task and 4.2 minutes" would make this look like a dramatic triumph for our 16 GiB local GPU. Auditing the GPU-calls column of Table 1 and Figure 1 tells a much more revealing story: Opus delegated to `Inkling 2 Mini` on only 5 of the 12 tasks (108 local requests split across `protonmail`, `tutanota`, `element-web`, `vuls`, and a token 4 requests on `ansible d624`). On the other 7 tasks, the local GPU received zero requests.

Why did that happen? As described in Part 2, the intended workflow was for Opus to dispatch implementation plans to Inkling (`hl-worker plan`) while keeping an intentional shortcut, `hl-worker edit`, strictly for surgical tweaks and cleaning up small rough edges left by Inkling (like a two-line CSS fix). To prevent abuse, we capped `hl-worker edit` at 30 lines and 2 files per call.

The design flaw was enforcing that cap per individual call rather than as a cumulative per-task budget. Working in Bash-only mode on Python and Go repositories where the required fix became clear right after calling `hl-worker read`, Opus quickly realized it could chain multiple consecutive `hl-worker edit` calls (producing 128- to 603-line patches without exceeding 30 lines in any single invocation) and run `hl-worker test` directly. Rather than writing a step plan for Inkling and waiting on the RTX 4080, the orchestrator bypassed the local worker and solved those issues itself.

The split inside Table 1 is even more striking:
- **7 tasks resolved directly by Opus (0 GPU):** `6/7` passed, mean **$0.74/task** and **3.2 min/task**.
- **5 tasks that used Inkling (4–65 GPU calls):** `4/5` passed, mean **$0.93/task** and **5.6 min/task** (though these also included heavier JS/TS codebases like ProtonMail and Tutanota).

Three concrete lessons follow:

1. **This 83.3% score is not reliable proof of local GPU offload:** what it genuinely proves is that the `hl-worker` CLI + Bash-only harness is remarkably lean in cost and turns, not that `Inkling 2 Mini` authored all 12 patches. It also reinforces our Part 2 caveat: without an intermediate "Opus in Bash-only mode without worker" control, some of the savings on Travel Ruter likely come from the lean CLI transport rather than the local GPU alone.
2. **Concrete harness fix:** forcing true local offload requires replacing the per-call cap with a cumulative per-task budget on `hl-worker edit`.
3. **Healthy skepticism toward unaudited benchmark scores:** this episode mirrors a wider issue across AI benchmarks. A glossy headline number can hide harness shortcuts or orchestrator behavior that contradicts the claim. Without opening execution traces and showing directly in the chart which component actually did the work, benchmarks easily end up telling an incomplete or misleading story.

## 3. Benchmark 2: The Honest Ceiling (`Terminal-Bench v4.1.0` vs. `tbench.ai`)

### 3.1 Double-container protocol and genuine local offload on 12/12 tasks

To see what happens when the local model truly carries the bulk of the work on open-ended problems far removed from a web app, we ran a deterministic stratified slice (`seed=42`, filtered to CPU tasks with memory ≤8 GB) of 12 tasks from `Terminal-Bench v4.1.0` (Harbor Framework) spanning all 7 categories: *Science*, *ML*, *Media*, *Security*, *Operations*, *Hardware*, and *Software* [3].

We used Harbor's official double-container protocol: the agent runs inside each task's environment container via `hl-worker`'s `container-worker` mode, and only declared artifacts are transferred into a pristine verifier container to execute `/tests/test.sh`. Unlike `SWE-bench Pro V2`, here Inkling genuinely worked on all 12 of 12 tasks: it served 412 local requests and generated **73.0K tokens per task** on the RTX 4080 (`876K` total), versus 30.2K cloud output tokens per task in Opus, accounting for 70.7% of all tokens generated across the benchmark.

One critical methodological warning before comparing numbers: the 21 official submissions on `tbench.ai` run 5 trials across all 66 tasks (`330` trials per entry) with an **8-hour per-task timeout** (solo Opus 5.5 averages 79.8 minutes per trial; Sonnet 5.5 takes 123.9 minutes; Qwen 3.8 Max takes 165.9 minutes). Our run used a filtered 12-task slice (`n=1`) under a **strict 30-minute per-task cap**. Cost and wall-time gaps against `tbench.ai` are therefore not apples-to-apples: the 30-minute cap itself bounds maximum spend and cuts off tasks that solo Opus would have kept debugging.

### 3.2 Results against the 21 official `tbench.ai` submissions

Table 2 and Figure 2 present all 12 tasks alongside their indicative position on `tbench.ai` [3].

*Table 2. Breakdown of the 12 `Terminal-Bench v4.1.0` tasks with `homelab-llm` (30-minute cap, Inkling active on 12/12 tasks).*

| Task | Category | Status | Sub-checks | Time | Cost (USD) | Local GPU (reqs · tokens) |
| --- | --- | --- | --- | --- | --- | --- |
| `react-lead-form` | Software | PASS | 167/167 | 23.3 min | $1.56 | 63 · 149.0K |
| `shadow-relay` | Security | PASS | 9/9 | 8.1 min | $0.68 | 24 · 32.0K |
| `interleaved-vigenere` | Security | PASS *(at 30m cap)* | 6/6 | 30.0 min | $1.07* | 35 · 120.6K |
| `ks-solver-cpp` | Science | PASS | 2/2 | 22.6 min | $1.08 | 28 · 153.9K |
| `satb-audio-transcription` | Media | FAIL | 34/40 | 21.5 min | $1.97 | 32 · 121.2K |
| `layout-config-recreation` | Media | TIMEOUT (30m) | 10/12 | 30.0 min | $2.37* | 28 · 10.6K |
| `cargo-flight-dispatch` | Operations | FAIL | 32/40 | 3.3 min | $0.53 | 14 · 7.9K |
| `gsea-proteomics` | Science | FAIL | 11/16 | 6.7 min | $0.28 | 22 · 26.5K |
| `freecad-impeller` | Hardware | FAIL | 1/2 | 14.3 min | $0.60 | 32 · 79.9K |
| `pretrain-shard-corruption` | ML | TIMEOUT (30m) | 4/12 | 30.0 min | $2.54* | 28 · 41.1K |
| `sglang-qwen-burst` | ML | FAIL | 1/13 | 14.6 min | $1.82 | 56 · 8.5K |
| `production-planning` | Operations | TIMEOUT (30m) | 1/20 | 30.0 min | $1.41* | 50 · 124.9K |
| Total / Mean | 7 categories | 4/12 (33.3%) | 278/339 (82.0% · 59.4%/t) | 19.5 min | $1.33 ($15.91 tot.) | 412 · 876.0K (73.0K/t) |

*\* On the 4 runs that hit the exact 30.0-minute cutoff, Claude CLI did not emit a final summary event; cost was reconstructed from unique turn usage records using the exact pricing calibrated on the other 8 runs.*

With those caveats clear, Figure 2 places `homelab-llm` honestly:
- **Sharp cost and cache compression (under unequal caps):** $1.33/task and 1.20M `cache_read` versus $14.30/task and 23.33M `cache_read` for solo Opus 5.5 (−90.7% cost and −94.9% cache, under different time limits).
- **Indicative band on `tbench.ai`:** 33.3% `all-pass` lands in the mid-lower band alongside models like `GLM-5.3-Flash` (35.8% at $0.36/trial in 103.5 min), `GPT-5.6 Sol` (37.3% at $7.70/trial), and `Qwen 3.8 Max` (27.0% at $14.05/trial in 165.9 min). At `n=12`, however, the 95% confidence interval (`14%–61%`, plotted in Figure 2A) is far too wide to claim statistical superiority or inferiority against those neighbors.
- **Clear gap below the top tier:** well behind solo `Opus 5.5` (64.8% ± 3.5% at $14.30), `Sonnet 5.5` (61.8% at $22.22), and `GPT-6.1 Sol` (58.2% at $1.92, a formidable value benchmark).

![Terminal-Bench v4.1.0 accuracy versus cost against tbench.ai and sub-check progress across all 12 tasks](/posts/local-ai-hybrid-benchmarks-economics-vs-cheap-apis/images/figure-02-terminal-bench-v41-en.png)

*Figure 2. Official `Terminal-Bench v4.1.0` run (CPU ≤8 GB slice, 30-minute cap, `n=12`). A: `homelab-llm` (green, 33.3% with 95% Wilson error bar 14%–61%, at $1.33/task) against paid `tbench.ai` submissions (gray, 8-hour cap) on a log cost scale. B: sub-check pass rates across the 12 tasks (`278/339` aggregate = 82.0%; `111/172` = 64.5% excluding `react-lead-form`; 59.4% task mean). Four tasks reached the 30-minute cutoff: three failed in flight (red) and `interleaved-vigenere` passed 6/6 at the buzzer (green).*

### 3.3 Where the real limit appears (time, quantization, and domain depth)

To avoid being misled by the `82.0%` aggregate sub-check rate (`278/339`), look at the breakdown: a single task (`react-lead-form`) accounts for 167 of all 339 checks. Excluding it leaves `111/172` (**64.5%**), and the unweighted mean across the 12 tasks is **59.4%**. Even so, the gap between partial progress and `33.3%` `all-pass` exposes three real bottlenecks:

1. **Local generation speed and the 30-minute cap:** on complex tasks, iteration loops on a 16 GiB GPU stretch out because every read, edit, and test cycle runs slower than on massive cloud clusters. Four tasks hit the exact 30-minute ceiling (compared to 8 hours officially): `interleaved-vigenere` crossed the finish line (`6/6`), while three others (`layout-config-recreation` at 10/12, `pretrain-shard-corruption`, and `production-planning`) were cut off mid-flight.
2. **Limits of a 3-bit quantized 26B worker plus planning limits:** our local worker is a 26.4B model quantized to `UD-Q3_K_XL` to fit alongside 60K context on 16 GiB. Across specialized domains (SATB choral audio transcription `34/40`, cargo dispatch `32/40`, GSEA proteomics `11/16`, FreeCAD `1/2`, `sglang` debugging `1/13`), the system clears part of the task but misses 15% to over 50% of checks. We did not run an ablation separating quantization loss from Opus's planning, so we cannot blame 3-bit quantization alone, yet the capacity gap relative to max-effort Opus burning 269K output tokens over 80 minutes is obvious.
3. **Original target of the harness:** we never tuned `pi-lite` or `container-worker` for multi-hour scientific or ML challenges; the architecture was built for low-to-medium-cost daily software engineering. As an architectural hypothesis (unmeasured here), pairing this same design with a faster, less aggressively quantized local model (on 32–48 GiB of VRAM) and a longer timeout could plausibly push this benchmark toward the 40%–50% range.

## 4. Benchmark 3: Real Production Codebase (`Travel Ruter`)

### 4.1 Why we close with our own repository and which domains were tested

After two external public benchmarks, we return to Travel Ruter, the live codebase I work on every day (normally using Claude Opus and Gemini 4 Neon). Two honest biases deserve stating up front: first, because some original production fixes and tests were written day-to-day with Opus, there may be mild stylistic affinity favoring Opus over other models; second, the main nine-issue set includes `#2521` and `#804`, which were used during our 17 harness-tuning iterations.

We organized the evaluation into three task categories by role:

- **Main development suite (9 production-deployed issues):** covers everyday product engineering across React UI components and CSS (initial login paint, destination forms, coordinated five-screen photo removal/replacement), shared state management, internationalization and duration pluralization in maps and timelines, auth-gated analytics, IME keyboard handling in chat and modals, and AI assistant improvements (persistent drafts, spoken turn descriptions, and Playwright E2E specs).
- **Hard debugging block (3 subtle issues):** built to stress-test edge cases in state and accessibility, including a Zustand store race condition when refreshing routes after destination edits (`#2980`), partial tool-failure summaries in the assistant, and screen-reader filter announcements.
- **Frozen held-out set (3 issues never touched during harness tuning):** reserved as an untouched generalization check in Travel Ruter, covering empty saved-map behavior, assistant action checklist visibility, and persisted feedback vote state without React effect side effects.

### 4.2 Production contrast: solo Opus 5.5, `homelab-llm`, and DeepSeek V4.1 Flash

Part 2 already dissected the ablation across the nine main issues (solo `Inkling 2 Mini` vs. MCP vs. `homelab-llm`). Here we add the two remaining pieces: a direct comparison against an inexpensive open-weights API (**DeepSeek V4.1 Flash**) on those exact nine issues, plus the hard-debugging and frozen held-out sets (Table 3 and Figure 3) [4].

One important rigor note on DeepSeek V4.1 Flash: as recounted in Part 2, during early runs on November 22 we caught DeepSeek reading `develop` history three times; those runs were quarantined unscored. The numbers in Table 3 (`59/60`, `8/9`, `137.1 min`) come strictly from clean post-mirror reruns rescored on the final hidden evaluation tests.

*Table 3. Comparison across the nine main Travel Ruter issues (development set, 60 hidden evaluation tests, 1 run per arm). Related-test denominators vary slightly depending on which files each patch touches [4].*

| Setup | Hidden tests (9 issues) | Clean commits | Related tests (this run) | API-equiv. cost (per task) | Total wall time (per task) | Practical takeaway |
| --- | --- | --- | --- | --- | --- | --- |
| Opus 5.5 solo | 60/60 (100%) | 9/9 | 7,953/7,955 (2 fails in `#2323`) | $15.61 ($1.73) | 40.8 min (4.5 min) | Fastest overall; highest API spend. |
| `homelab-llm` (Opus + Inkling CLI) | 60/60 (100%) | 9/9 | 7,931/7,931 (0 fails) | $6.46 ($0.72) | 102.3 min (11.4 min) | −59% cost vs. Opus; 453 GPU calls; includes tuning issues. |
| DeepSeek V4.1 Flash (solo `pi`, clean API) | 59/60 (98.3%) | 8/9 | 1 fail (on `#2521` timeout) | $0.66–$1.32* ($0.07–$0.15) | 137.1 min (15.2 min) | Nearly sweeps at 5–10× lower cost than `homelab-llm`; timed out only on the 5-screen task. |
| `Inkling 2 Mini` solo (vanilla `pi`, local) | 49/60 (81.7%) | 6/9 | 7,895/7,895 (0 fails) | $0.00 API | 213.8 min (23.8 min) | Fine on scoped tasks; 3 timeouts and 88 compactions on multi-file work. |

*\* DeepSeek V4.1 Flash cost computed from exact recorded tokens across the 9 clean runs (`2.71M` uncached input, `20.59M` cache read, `0.32M` output) at official off-peak ($0.15 / $0.003 / $0.60 per M → $0.66) and peak ($0.30 / $0.006 / $1.20 per M → $1.32) rates [4].*

![Comparison across the nine production Travel Ruter issues for solo Opus, homelab-llm, DeepSeek V4.1 Flash, and solo Inkling](/posts/local-ai-hybrid-benchmarks-economics-vs-cheap-apis/images/figure-03-travel-ruter-comparison-en.png)

*Figure 3. Direct comparison across the nine main production Travel Ruter issues. A: hidden evaluation tests passed (out of 60) and clean commits (out of 9). B: total API-equivalent cost in USD. C: total wall time in minutes. Bottom: hard-debugging case (`#2980`) and frozen held-out summary.*

Two additional findings round out Travel Ruter:

- **Hard debugging tasks:** on the Zustand state race condition (`#2980`, the one hard-debugging issue where we also ran solo Opus), solo Opus 5.5 burned 140 turns and 17.38 million `cache_read` tokens, spending $6.03 and 9.8 minutes for a partial pass (`1/2`). `homelab-llm` reached the exact same `1/2` in 28 turns, $1.05 (−83% cost), and 6.9 minutes (−30% time). We should not over-index on a single partial-pass case (`1/2`, `n=1`), yet it shows how bounded orchestration prevents context spirals. On the other two hard-debugging issues (`2/3` in 8.9 min for $0.49 and `0/1` in 3.8 min for $0.39, with no solo Opus baseline), we saw the opposite failure mode: closing too fast skips subtle acceptance edge cases.
- **Frozen held-out set (3 issues never seen during tuning):** `homelab-llm` passed `7/12` hidden evaluation tests (`4/4`, `3/4`, and `0/4`), kept `1,748/1,748` related tests and `3/3` architecture checks green in 16.0 minutes total (5.3 min/task) for $1.77 ($0.59/task). An explicit limitation here: we did not run solo Opus on these three held-out issues, so we lack a frontier baseline for that `7/12`.
- **The signal that opens the economic verdict:** watching DeepSeek V4.1 Flash clear `59/60` hidden tests (`8/9` clean commits) on our live repo for $0.07–$0.15 per issue (5 to 10 times cheaper than `homelab-llm` and 12 to 25 times cheaper than solo Opus, with zero local GPU) leads straight to the closing question.

## 5. Cross-Benchmark Synthesis: Where This Harness Fits (and Where It Does Not)

Placing all three benchmarks side by side (Table 4) forces every headline number to live next to its methodological limits.

*Table 4. Cross-benchmark overview of `homelab-llm` across all three evaluations.*

| Benchmark | Domain & rigor | `homelab-llm` result | Cost / task | Time / task | Real RTX 4080 offload | Methodological limits & takeaway |
| --- | --- | --- | --- | --- | --- | --- |
| `SWE-bench Pro V2 (HARD-51)` | 12 tasks, 11 external repos, 4 languages | 10/12 (83.3%, CI 55–95%) | $0.82 | 4.2 min | 5/12 tasks (108 reqs) | Below frontier on accuracy; does not prove pure GPU offload since Opus chained `edit` on 7/12 ($0.74 no-GPU vs. $0.93 GPU). |
| `Terminal-Bench v4.1.0` | 12 CPU ≤8 GB tasks, 7 categories, 30m cap | 4/12 (33.3%, CI 14–61% · 59.4%/t sub-checks) | $1.33 | 19.5 min | 12/12 tasks (412 reqs · 73K/t, 70.7%) | Steep savings vs. solo Opus ($14.30, 8 h cap), not apples-to-apples on time; clear 26B Q3 ceiling. |
| `Travel Ruter` (9 main + held-out) | Live TS/React + Python monorepo (>15K files) | 9/9 tuning set (60/60) · 7/12 held-out | $0.72 (−59% vs. Opus) · $0.59 held-out | 11.4 min · 5.3 min held-out | 8/9 tasks (453 reqs · 208K tok) | Missing Bash-only Opus-without-worker control and held-out Opus baseline; strong on scoped tasks with fast tests. |

Across all three rows, a clear picture emerges of where a hybrid harness on 16 GiB actually works:

- **On small-to-medium software engineering tasks with deterministic test suites:** the harness holds up well in real production codebases. When work breaks into scoped steps guarded by `typecheck`, linters, and fast tests, frontier planning + `pi-lite` + a lean CLI sharply reduces Opus's API-equivalent bill (even though without an intermediate Bash-only control we cannot split the exact share between transport and local GPU).
- **On large, open-ended, or specialized-domain tasks:** token savings scale even further, but final accuracy clearly drops. Two forces compound here: the real capacity ceiling of a 26B model quantized to 3 bits (which loses subtle domain precision) and slower local token generation, which stretches every edit-test cycle and limits how many corrective iterations fit in a practical window.
- **Where it adds genuine utility today:** it does not replace a frontier model for open-ended research or multi-hour scientific debugging. Its practical sweet spot is bounded, repetitive engineering work (guided multi-file changes, migrations, test coverage) when you already own the GPU or want bulk code edits staying inside your home network.

## 6. The Economic Verdict: Whole-System Electricity, a €2,500 Rig, and Cheap Open-Weight Subscriptions

Working technically does not mean paying off financially. Closing the series without hype requires putting four numbers in the same room: estimated electricity for the entire machine (GPU plus CPU/RAM, active and idle), real hardware cost, Opus's orchestration spend, and today's pay-as-you-go and flat-rate open-weight alternatives.

### 6.1 Estimated electricity from measured GPU runtime (GPU and whole system)

Our gateway logs every request served by the RTX 4080 and its exact duration in a local SQLite database (`ledger.sqlite`). Between November 23 and December 3, 2026 (ten days covering the rounds and benchmarks in this series), actual logged activity was:

- **Local requests served:** 8,346 requests (across `Inkling 2 Mini` variants plus 25 `Ornith 1.5` requests).
- **Token volume processed:** 294.5 million input tokens (260.5M cached, 34.0M uncached) and 4.49 million locally generated output tokens.
- **Measured active GPU time:** 15.11 cumulative hours (roughly 6% of the 240 hours across those ten days).
- **Estimated active electricity (GPU + rest of system):** the ledger records exact GPU runtime rather than a wall-plug wattmeter, so power draw is estimated. Taking 250–320 W for the RTX 4080 plus ~80 W for CPU (`i5-13600KF`), RAM, NVMe, fans, and PSU losses (~330–400 W total under load), those 15.11 hours draw **~5.0–6.0 kWh**. At a typical Spanish rate of €0.18/kWh (range €0.15–€0.20/kWh), ten days of heavy local inference cost **~€0.90–€1.10** (~€2.7–€3.3/month at that pace, or ~1–3 euro cents per task).

The part almost nobody writes down is **whole-system idle power**. A gaming desktop tower with an `i5-13600KF` and an RTX 4080 is not an energy-efficient 24/7 server: even after unloading VRAM weights following 15 minutes of inactivity, the whole PC draws roughly 55–80 W at idle. Over those same ten days (~225 idle hours), the idle machine drew **~12–18 kWh (~€2.2–€3.2)**, costing more than all active inference combined. Left on 24/7 for a full month, idle power alone comes to **40–58 kWh/month (~€7–€11/month at €0.18/kWh)**. If the machine was already running for other services (or you wake it only on demand), marginal inference power is negligible; if you leave it on 24/7 solely for local AI, idle electricity costs almost as much as a full monthly cloud subscription.

### 6.2 A €2,500 rig vs. pay-as-you-go APIs, `OpenCode Go`, and `NanoGPT`

The real economic weight sits in hardware capital and the orchestrator bill. Building this PC (16 GiB RTX 4080, `i5-13600KF`, 32 GB RAM, motherboard, storage, cooling, and case) cost me around €2,500. Today the RTX 4080 is hard to buy new, though alternatives in the same price bracket deliver comparable or slightly higher performance. A desktop PC obviously retains resale value after three years and serves other roles too, yet anyone considering buying hardware specifically for local AI should compare it candidly against three late-2026 cloud options (Table 5 and Figure 4) [3, 4, 5, 6]:

- **Flat-rate open-weight subscriptions (`OpenCode Go` at $10/month individual · $40/month Plus; `NanoGPT` Pro at $12/month):** provide OpenAI/Anthropic-compatible access to large open-weight models (DeepSeek, Qwen, GLM, Kimi, MiniMax) with zero maintenance [5, 6]. **Important volume caveat:** flat-rate plans enforce usage caps. `NanoGPT Pro` includes 60 million input tokens per week (with free output), whereas our 10-day benchmark pace pushed ~206 million input tokens per week (3.4× above that cap); `OpenCode Go` likewise enforces per-model monthly budgets [5, 6].
- **Pay-as-you-go API for the exact same heavy volume:** sending the exact 10-day token volume processed by our RTX 4080 (34.0M uncached input, 260.5M cache read, 4.49M output) directly to `DeepSeek V4.1 Flash` would cost roughly **$8.60 off-peak to $17.00 peak** per 10 days [4], or **~$26–$51/month (~€25–€48/month)** sustained at that intense benchmark pace. Even at that heavy volume (far beyond flat-rate caps), paying back €2,500 takes 4 to 8 years before counting idle power or maintenance.
- **The hidden cost of the hybrid architecture even if you already own the GPU:** `homelab-llm` still runs **Opus 5.5 at the top** ($0.72–$1.33/task API-equivalent). At 100 tasks per month, the Opus layer alone runs $72–$133/month, dwarfing electricity and costing 5 to 10 times more than sending tasks straight to `DeepSeek V4.1 Flash` ($0.07–$0.15/task). An already-owned GPU therefore saves money **if you are already paying to work with Opus**, or gives you a free local worker when run solo (`Inkling 2 Mini` without Opus), rather than beating ultra-cheap open-weight APIs on pure price.

*Table 5. Economic and operational comparison: local hardware versus pay-as-you-go APIs and cheap open-weight subscriptions (December 2026; €0.18/kWh, 1 USD ≈ €0.95) [3, 4, 5, 6].*

| Option | Upfront CapEx | Estimated monthly or per-task cost | Real capability & caps | Maintenance & heat | Data privacy |
| --- | --- | --- | --- | --- | --- |
| New local rig (RTX 4080 / 16 GiB equiv.) | ~€2,500 | ~€2.7–€3.3/mo active power (+€7–€11/mo if 24/7 idle) | 26B–35B quantized to 3–4 bit (60K ctx); no API caps | High (drivers, engines, space, noise, power) | Maximum in pure local use |
| Owned GPU + `homelab-llm` (with Opus) | €0 extra | ~$0.72–$1.33/task Opus (API-equiv.) + ~€2.7–€3.3/mo active power | Frontier planner + local 26B worker | Medium (maintain gateway & harness) | Partial (local worker; cloud planner) |
| `DeepSeek V4.1 Flash` API (same heavy volume) | €0 | ~$26–$51/mo (~€25–€48/mo) at 10-day pace · $0.07–$0.15/task | Large 1M-ctx model (8/9 on Travel Ruter); no weekly cap | None | Data sent to third party |
| `OpenCode Go` (individual / Plus) | €0 | $10/mo (~€9.5/mo) · $40/mo Plus | Curated open-weights/frontier with per-model budgets | None | Data sent to third party |
| `NanoGPT` Pro | €0 | $12/mo (~€11.4/mo) | 60M input/wk + free output (too small for 206M/wk bench) | None | Data sent to third party |

![3-year cumulative cost of a €2,500 rig versus pay-as-you-go DeepSeek, open-weight subscriptions, and estimated electricity](/posts/local-ai-hybrid-benchmarks-economics-vs-cheap-apis/images/figure-04-economics-local-vs-subscriptions-en.png)

*Figure 4. The real economic verdict (€0.18/kWh; 1 USD ≈ €0.95). A: 36-month cumulative cost in euros of buying a €2,500 rig (plus active and idle power) versus paying for the exact same heavy benchmark volume on `DeepSeek V4.1 Flash` (~€35/month off-peak/peak midpoint), capped flat-rate plans (`OpenCode Go`, `NanoGPT Pro`), and running an already-owned GPU strictly locally (excluding Opus orchestrator spend). B: measured GPU runtime in `ledger.sqlite` (10 days) and estimated active electricity versus 24/7 whole-system idle draw [4, 5, 6].*

Even in the harshest cloud scenario (paying full pay-as-you-go rates rather than flat-rate plans, where €2,500 equals ~22 years of `OpenCode Go` or ~18 years of `NanoGPT Pro`), a new €2,500 machine does not pay back inside three years, while the cloud provides 200B–671B open-weight models with higher accuracy, wider context, and zero maintenance.

### 6.3 Final verdict of the series: moving in the right direction, still short of the ideal

After sixteen days, seventeen engineering iterations on a production product, and two public benchmarks audited down to individual traces, the answer to whether consumer local AI pays off today is neither blind hype nor cynical dismissal:

- **If you do not own a strong GPU and want to save money on coding agents:** do not buy a ~€2,500 rig today to cut API bills. For a small fraction of that cost, pay-as-you-go open-weight APIs (like `DeepSeek V4.1 Flash`) or subscriptions like `OpenCode Go` and `NanoGPT` within their caps give you stronger models, less friction, and zero maintenance for years.
- **If you already own the hardware (or need strict privacy, offline work, or independence from provider limits):** then `homelab-llm` delivers genuine practical value when you already choose to work with Opus (cutting ~59% of its API-equivalent bill on everyday coding with comparable quality, or up to ~90% on long exploratory runs if you accept lower accuracy and tighter caps). Even with an owned GPU, the real reason to run it is privacy, local control, or stretching Opus, not beating cheap cloud APIs on raw price.

The broader late-2026 picture is encouraging yet grounded. We are clearly moving in the right direction: a year ago it was hard to imagine a consumer 16 GiB GPU running a coding model of this caliber past 100 tokens per second and closing multi-file production issues with nearly 8,000 passing tests. More real work becomes viable locally every month. Still, once you add speed on hard tasks, quantization limits, maintenance, idle draw, and hardware cost against $10–$12 subscriptions and ultra-cheap APIs, local AI remains a step short of the autonomous, fast, cheap ideal most of us picture when imagining self-hosted models at home.

There is one last open reflection that falls straight out of this architecture. The most valuable artifact from these three parts may not be running the worker on a home GPU at all, but the brain-and-muscle separation backed by a clean harness (`pi-lite` + `hl-worker` CLI). Using that exact same pattern with Opus 5.5 orchestrating smaller or cheaper models that do not even run locally, such as `DeepSeek V4.1 Flash`, `GLM-5.3-Flash`, or peers in the same tier in the cloud, could plausibly slash high-tier subscription spend to a similar degree while achieving equal or better results, with none of the quantization limits or GPU maintenance. I have not benchmarked that configuration yet, so I leave it here strictly as an open hypothesis, but it may be the single most promising direction coming out of this study.

## References and Methodological Notes

[1] Scale AI / SWE-bench Pro V2 (`HARD-51`, September 2026) and public `ScaleAI/SWE-bench_Pro-os/traj/` trajectories. Frontier cost references: LMArena and CursorBench (December 2026).

[2] `SWE-bench/experiments` (`mini-v2.0.0`), public API-call and mean cost records on a hard 12-task slice of `SWE-bench Verified`.

[3] Harbor Framework, `harbor-framework/terminal-bench@v4.1.0` and official `tbench.ai` leaderboard (21 public submissions, 66 tasks × 5 trials per entry, 8-hour timeout, accessed December 2026).

[4] DeepSeek API, official `DeepSeek V4.1 Flash` (`deepseek-flash`) pricing: uncached input $0.15/M (off-peak) and $0.30/M (peak), cache hit $0.003/M (off-peak) and $0.006/M (peak), output $0.60/M (off-peak) and $1.20/M (peak) (December 2026).

[5] OpenCode (Anomaly Innovations), `OpenCode Go` plans ($10/month individual, $40/month Plus, $20/member Teams) with per-model monthly budgets across open-weight and frontier models (December 2026).

[6] NanoGPT, Pro subscription ($12/month: 60M weekly input tokens and free output across open-weight models including DeepSeek, Qwen, GLM, Kimi, and MiniMax) and pay-as-you-go pricing (December 2026).

- **Travel Ruter:** full results across the 9 main issues (solo Opus 5.5, `homelab-llm`, clean post-mirror `DeepSeek V4.1 Flash` rerun, and solo `Inkling 2 Mini`), plus 3 hard-debugging issues and 3 frozen held-out issues.
- **SWE-bench Pro V2 (`HARD-51`):** deterministic stratified slice (`seed=42`, 12 tasks), pristine verifier re-grading, and trace audit of `hl-worker edit` calls versus local GPU requests.
- **Terminal-Bench `v4.1.0`:** deterministic stratified slice (`seed=42`, 12 CPU ≤8 GB tasks), Harbor double-container protocol, 412 local requests, and 876K tokens generated on the RTX 4080.
- **GPU activity ledger (`ledger.sqlite`):** November 23 to December 3, 2026 (8,346 requests, 294.5M input tokens, 4.49M generated tokens, 15.11 active GPU hours).
