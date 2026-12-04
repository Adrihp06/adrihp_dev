---
title: "Why the Harness Matters: Opus Orchestrating a Local Worker with pi-lite, and MCP vs. a Rust CLI"
pubDate: 2026-12-03
description: "Controlled ablation of Inkling 2 Mini solo vs. orchestrated by Opus 5.5 in homelab-llm across nine production issues, plus MCP vs. a 395 KB Rust CLI in Bash-only mode."
tags: ["agents","local-ai","evaluation"]
draft: false
language: "en"
author: "Adrián Hernández Padrón"
cover: "/posts/harness-matters-opus-orchestrator-pi-lite-mcp-vs-cli/images/figure-03-mcp-vs-cli-opus-en.png"
---

*The exact same local model jumps from 81.7% to 100% on hidden evaluation tests when Opus plans and pi-lite bounds each step; dropping MCP from the client trims another 12.6% off cost.*

## Abstract

In Part 1, we built a stable 100%-VRAM local stack on a 16 GiB RTX 4080 using `Inkling 2 Mini` and `InklingEngine v0.3.0`. Raw inference speed, however, does not solve real software engineering on its own. A local model brings a fixed baseline capability, yet its real-world effectiveness on multi-file tasks shifts dramatically depending on the **harness** (the tools, context management, and verification loop wrapped around it) and the surrounding workflow.

This second part documents the design, iteration, and controlled evaluation of **`homelab-llm`**, the hybrid coding system we built on the production Travel Ruter repository (>15,000 files in TypeScript/React and Python/FastAPI). The system brings three pieces under one roof: the local gateway, the zero-dependency Rust CLI `hl-worker`, and the `pi-lite` harness wrapping the local model. Responsibilities are split cleanly: Claude Opus 5.5 acts as architect and orchestrator, Haiku 5.5 (inside the Claude subscription) acts as a read-only scout, and the exact same local `Inkling 2 Mini` (`UD-Q3_K_XL` + LoRA) on the RTX 4080 handles the heavy coding and test loops at $0 API cost. In a direct head-to-head test across nine main development issues using the exact same local model, `Inkling 2 Mini` running solo in vanilla `pi` passed 49/60 hidden evaluation tests (6/9 clean commits, 88 context compactions, and 213.8 minutes total); inside `homelab-llm` with Opus 5.5 and `pi-lite` it reached 60/60 hidden tests (9/9 commits, 7,931/7,931 related tests passing) in 102.3 minutes (2.1× faster) for $6.46 API-equivalent total cost ($0.72 per issue). Replacing the client-side MCP connection with `hl-worker` (395 KB, 0.9 ms startup) in Bash-only mode reduced cost by another 12.6% versus MCP (−58.6% vs. Opus solo), cache reads by 33.1% (−84.0% vs. solo), Opus turns by 19.7% (−72.1% vs. solo), and wall time by 18.0%. These nine issues include the tuning set used to refine the harness (blind validation outside our repo comes in Part 3), and the measurements isolate what the harness and transport contribute without claiming that MCP is dead or that `homelab-llm` beats a frontier model on wall-clock speed when budget is unconstrained.

## 1. What We Wanted to Measure and the Ceiling of a Solo Local Model

This phase of the study set out to answer a practical question: once `Inkling 2 Mini` runs fast on 16 GiB, how much can it handle solo under different harnesses, and what changes when we turn it into the local muscle beneath a frontier orchestrator (Opus 5.5 planning, Haiku 5.5 scouting)?

To avoid mixing variables, we split the evaluation in two. First, we tested four distinct harnesses on the same base agent (`pi`) with `Inkling 2 Mini` working solo on demanding Travel Ruter issues to diagnose exactly why it failed. Then we compared our final frozen local model (`Inkling 2 Mini` in `UD-Q3_K_XL` with the `pi-adapted` LoRA from Part 1) across the same nine production issues in two configurations: solo in vanilla `pi` versus orchestrated by Opus 5.5 with `pi-lite`.

### 1.1 Four harnesses on `pi` with the same `Inkling`

On the five scoped issues from Part 1, `Inkling 2 Mini` had already shown good coding instincts. Its ceiling surfaced as soon as we introduced broader frontend and shared-state tasks, notably `#804` and `#2521` (adding "Remove" and "Replace" actions for user-uploaded photos across five separate screens with legal notices, translations, and tests). We ran four harnesses on `pi` over those two issues using the exact same model and engine (`InklingEngine`):

- **Vanilla `pi`:** the minimal out-of-the-box agent with basic file reading, editing, and shell tools, with no planning gate or context guards. It gives a clean baseline of raw model behavior.
- **`gentle-pi` (v5.0.0):** a harness built around an exhaustive system prompt (~23K tokens) packed with conventions and protocols. On frontier models with 200K–1M windows that overhead is manageable; inside a 60K local window it eats over a third of working memory before reading a single line of code.
- **`jeito` (`codeweave-pi`):** a harness focused on semantic repository indexing, terminal output compression (`LeanCTX`), and anti-loop guards (`stall-guard`). Useful for navigating large codebases, but its cold index pass added ~8 minutes and it did not constrain edit scope.
- **`method` (my own harness, evolved from `lean`):** a custom harness tailored to a 26B local model in a 60K window. It grew directly out of an earlier experiment called `lean`, which produced one of the sharpest lessons of the entire study: in `lean`, we tried stripping prior reasoning blocks between turns to save context, and got the worst run of all (431 tool calls, 49 Vitest runs, 118 `grep` calls, and zero edits in 45 minutes). Deleting reasoning destroyed Inkling's cross-turn working memory. In `method`, we kept reasoning intact and added an explicit planning gate (*plan gate*) that blocked edits or open-ended reading until every acceptance criterion was mapped to concrete files and tests.

*Table 1. Harness comparison on `pi` using the exact same local model (`Inkling 2 Mini UD-IQ3_XXS` on `InklingEngine`, prior to upgrading to `UD-Q3_K_XL` + LoRA) on `#804` and `#2521` (final hidden evaluation tests, 45-minute cap).*

| Harness on `pi` | Core approach | `#804` (hidden tests) | `#2521` (hidden tests) | `#2521` time | What happened in practice |
| --- | --- | --- | --- | --- | --- |
| Vanilla `pi` | Minimal default agent | 3/3 (17–29m) | 0/5, 0/5, 1/5 (no commit) | 45.0 min | 220 turns reading files without starting edits. |
| `pi + gentle-pi` | Long prompt (~23K) with detailed rules | 0/3 (14.7m) | 0/5 (no commit) | 45.0 min | Prompt starved context; 161 bash calls without touching any screen. |
| `pi + jeito` | Code indexing + terminal compression | 3/3 (14.1m) | 0/5 (no commit) | 45.1 min | ~8 min cold index; edited backend unnecessarily, 328 turns, broken `typecheck`. |
| `pi + method` *(evolved from `lean`)* | Mandatory plan + bounded scope + intact reasoning | 3/3 (11.2m) | 0–5/5 (avg ~2.5/5, 1 commit in 4 runs) | 44–45 min | First harness where Inkling planned and edited all 5 screens (20 files, lint and types green). |
| Frontier reference (`Opus 5.5`) | Solo frontier model | 3/3 (~4m) | 5/5 (committed) | 11–13 min | Designed the shared component first and wired screens consistently. |

Table 1 explains why `method` became the foundation for our worker. Where the other harnesses left Inkling looping on reads or breaking the backend, `method` solved the process problem: a 26B model planned and updated 20 files with `typecheck` and `eslint` green. Even with `method`, however, architectural judgment and finishing five screens inside 45 minutes stayed erratic (0/5 to 5/5 across runs). That pointed to the core insight: the local model had plenty of coding muscle if a stronger planner set the architecture and handed it tightly scoped steps.

### 1.2 Direct ablation: the exact same `Inkling 2 Mini` solo vs. orchestrated

To measure what orchestration and `pi-lite` add without changing a single weight of the local model, we ran a direct control using our frozen final build (`Inkling 2 Mini` in `Q3_K_XL` + LoRA, 60K, `--offload off`, 100% VRAM) solo in vanilla `pi` across the nine main Travel Ruter issues, compared against the exact same model inside `homelab-llm` with Opus 5.5 and `pi-lite`. Two methodological caveats apply here: first, this comparison changes both the harness and the presence of an orchestrator at once (we did not run `pi-lite` in `solo` mode across all nine issues); second, this set includes `#2521` and `#804`, which were used to iterate on the harness, so blind generalization is evaluated separately in Part 3.

*Table 2. Direct ablation across the nine main Travel Ruter issues using the exact same local model (`Inkling 2 Mini` final build on `InklingEngine v0.3.0`).*

| Issue | `Inkling 2 Mini` solo (vanilla `pi`, $0 API) | `homelab-llm` (Opus 5.5 + `pi-lite` + CLI) | Key difference |
| --- | --- | --- | --- |
| `#1465` | 4/4 · commit · 29.3 min · 139 turns · 13 comp. | 4/4 · commit · 7.4 min · $0.65 | 4.0× faster orchestrated. |
| `#1561` | 10/10 · commit · 7.3 min · 72 turns · 3 comp. | 10/10 · commit · 6.3 min · $0.41 | Both clean; solo already works well. |
| `#2322` | 17/17 · no commit (45m timeout) · 17 comp. | 17/17 · commit · 16.7 min · $0.94 | Avoids timeout and commits cleanly. |
| `#2323` | 1/7 (fail) · no commit (45m timeout) · 20 comp. | 7/7 · commit · 14.8 min · $0.92 | Moves from hard failure to 100% green. |
| `#2321` | 4/4 · commit · 4.9 min · 56 turns · 1 comp. | 4/4 · commit · 3.6 min · $0.40 | Scoped fix; both fast. |
| `#2519` | 6/6 · commit · 4.7 min · 54 turns · 1 comp. | 6/6 · commit · 3.6 min · $0.35 | Scoped fix; both fast. |
| `#2639` | 4/4 · commit · 4.4 min · 27 turns · 1 comp. | 4/4 · commit · 4.0 min · $0.42 | Scoped fix; both fast. |
| `#2521` | 0/5 (fail) · no commit (45m timeout) · 21 comp. | 5/5 · commit · 32.4 min · $1.41 | Moves from 0/5 loop to full 5/5. |
| `#804` | 3/3 · commit · 28.1 min · 147 turns · 11 comp. | 3/3 · commit · 13.4 min · $0.97 | 2.1× faster orchestrated. |
| Total (9 issues) | 49/60 (81.7%) · 6/9 commits · 213.8 min · 88 comp. | 60/60 (100%) · 9/9 commits · 102.3 min · $6.46 | +18.3 pts hidden tests, 2.1× faster. |

The pattern in Table 2 and Figure 1 is unmistakable. On tight one- or two-file issues (`#1561`, `#2321`, `#2519`, `#2639`), solo `Inkling 2 Mini` in vanilla `pi` finishes in 4.4–7.3 minutes at $0 API cost with zero broken related tests. As soon as a task spans multiple files, types, and test suites (`#1465`, `#2322`, `#2323`, `#2521`, `#804`), running without a harness or orchestrator triggers 82 context compactions across those five issues alone (88 across all nine), degrading working memory and causing three 45-minute timeouts with no commit plus two hard failures (`1/7` on `#2323` and `0/5` on `#2521`). Wrapping that same local model in Opus 5.5 and `pi-lite` raises clean commits from 6/9 to 9/9 (60/60 hidden tests) and cuts total wall time by more than half (213.8 to 102.3 minutes) for $0.72 per task.

![Comparison of solo Inkling 2 Mini versus orchestrated with Opus and pi-lite](/posts/harness-matters-opus-orchestrator-pi-lite-mcp-vs-cli/images/figure-01-solo-vs-orchestrated-en.png)

*Figure 1. Controlled ablation across the nine main Travel Ruter issues using the exact same local model (`Inkling 2 Mini` final build on `InklingEngine v0.3.0`, 60K, 100% VRAM). A: per-issue wall time against the 45-minute cap; red bars mark the three issues where vanilla `pi` timed out without committing (`#2521`, `#2323`, `#2322`). B: aggregate results across hidden evaluation tests, clean commits, wall time, and context compactions.*

## 2. Frontier Brain and Local Muscle: `homelab-llm` and `pi-lite` Architecture

### 2.1 Separation of responsibilities

Instead of paying Claude Opus 5.5 to read dozens of whole files, write boilerplate edits, fight TypeScript or ESLint errors, and rerun Vitest fifteen times, `homelab-llm` splits the workflow into three focused roles (Figure 2):

- **Opus 5.5 as architect and orchestrator:** interprets the issue, designs the architecture and data contracts, writes small verifiable steps (injecting verbatim code ranges via `facts_from`, a harness directive that copies exact lines from the repo into the step so the worker does not waste turns hunting for them), and reviews the final diff before closing.
- **Haiku 5.5 as read-only scout:** runs with `--effort low` inside the Claude subscription (no extra API bill) to answer concrete repository lookups in 5–41 seconds. Its sole job is keeping Opus from bloating its prompt cache just to locate a function or import.
- **`Inkling 2 Mini` on the RTX 4080 as local muscle:** executes each plan step inside an isolated sandbox, writes code, updates tests, resolves every `tsc`, `eslint`, and `vitest` failure, and commits the clean step. It generates hundreds of thousands of tokens on the home GPU at $0 API cost.

![Final homelab-llm hybrid architecture linking Opus 5.5, Haiku 5.5, hl-worker, and pi-lite on an RTX 4080](/posts/harness-matters-opus-orchestrator-pi-lite-mcp-vs-cli/images/figure-02-architecture-flow-en.png)

*Figure 2. Conceptual architecture of `homelab-llm`. Opus 5.5 runs inside Claude Code with access only to Bash (zero client MCP schemas) and talks to the local gateway through the Rust `hl-worker` binary. The gateway dispatches read-only lookups to Haiku 5.5 and implementation steps to the `pi-lite` `systemd` sandbox, which invokes `Inkling 2 Mini` on the RTX 4080 and enforces the deterministic `report` gate before allowing any commit.*

### 2.2 Inside `pi-lite`

Our custom harness evolved from `method` into `pi-lite`, a compact TypeScript extension (~490 lines on top of `pi`) wired into the `homelab-llm` gateway (`workers.py`, `gateway.py`, and `hl-worker`). It supports two modes (`PI_LITE_MODE`):

1. **`solo` mode (the `method` harness):** built for running the local model without an orchestrator. It enforces a plan gate blocking the first edit until the model maps each requirement to concrete files via `plan`, writes open questions as explicit decisions in `.lean/PLAN.md`, caps off-plan reads (`OFFPLAN_LIMIT = 6`), and checks before committing that required literal strings appear in the diff.
2. **`worker` mode (orchestrated by Opus 5.5):** the production mode of `homelab-llm`, where every mechanism compensates for a real weakness of a 26B model in a 60K window:
   - **Fresh session per step:** every plan step (`{goal, files, tests, acceptance, commit_message}`) starts a brand-new `pi` session. That eliminated cross-step clutter and cut peak worker context from 46–50K tokens down to 15–28K.
   - **Strict edit scoping:** the harness automatically rejects any edit outside the step's declared `files` list.
   - **Protected reads (`--clip 300`):** if the worker tries to read a file longer than 300 lines in full, `pi-lite` first returns a line-numbered outline of imports, signatures, and components so it reads only the relevant range.
   - **Deterministic 90% hand-off:** rather than compacting repeatedly and losing coherence as in vanilla `pi`, when context approaches 90% of 60K the worker stops cleanly and writes `.lean/HANDOFF.json` (goal, current diff, files read, latest failures). Opus then decides whether to continue in a fresh session or finish with a surgical edit.
   - **LLM-free compaction with preserved reasoning:** if compaction is needed, the summary is rebuilt deterministically from `git diff` and `git status` without spending a model call, keeping prior reasoning blocks intact (the direct lesson from `lean`) alongside `LeanCTX` terminal compression and `stall-guard` from `jeito`.
   - **Deterministic `report` gate:** the local model never self-certifies passing tests. When it thinks it is done, it calls `report`; `pi-lite` runs `typecheck`, `eslint --cache`, and step tests in parallel, filters output down to real failures, and runs `git commit` only when every check is green.
   - **Real isolation and container mode:** on the host, each worker runs under `systemd-run --user` with `ProtectHome=tmpfs`, no credentials, no Docker socket, and `NO_DB` guards blocking PostgreSQL, Alembic, or dev servers (while `InklingEngine`'s CUDA container runs with `--network none`). We also added a `container-worker` mode with a native tool-calling loop (`read_file`, `write_file`, `bash`, `report`) to run `Inkling 2 Mini` directly inside isolated Docker containers without relying on a host Git repo, which becomes essential in Terminal-Bench (Part 3).

## 3. Seventeen Iterations: How We Reached the Final Harness

The design above did not appear on a whiteboard on day one. It emerged from seventeen successive iterations on real Travel Ruter issues, where several reasonable ideas failed under measurement and real infrastructure bugs forced deterministic guardrails.

### 3.1 What we tested and dropped based on data

Four discarded experiments shaped the final design:

- **Frontier orchestrating frontier (`Opus → Opus`):** we tried a second Opus instance as worker to test whether role separation alone cut cost. On `#2521` it cost $8.69, more than our early solo Opus baseline ($7.77 on the initial test suite; after refining the final evaluation suite, solo Opus dropped to $5.52). Orchestration only saves money when the execution muscle is local and free. Still, the independent reviewer from that run surfaced eight harness improvements that stayed in production.
- **Downgrading the orchestrator (`Sonnet`):** swapping Opus for Sonnet at the top did not save money ($1.17 on `#804`, pricier than Opus + Inkling) and timed out on `#2521` leaving 66 failing tests. Skimping on the planner costs more because vague plans make the worker thrash. Opus stayed at the top.
- **Unified patches (`worker_apply_patch`):** early on we let Opus apply edits via unified diffs. In that iteration it emitted 54,000 characters of failing patches (only 2/11 and 6/11 applied cleanly) due to line-number drift. Replacing it on the next iteration with exact `worker_edit` (`old → new` literal replacements capped at 30 lines per call) eliminated patch errors and pushed bulk coding back to the worker (0–2 direct Opus edits per issue).
- **Accumulated session vs. fresh session per step:** reusing one worker conversation across steps pushed peak context past 45K and triggered late errors. Resetting the `pi` session on every step cut peak context in half (15–28K) and brought remote execution cost close to our first local prototype ($1.82–$1.94 on `#2521`, down from $3.04 in the first remote iteration and close to $1.54 local; $0.82–$0.85 on `#804`).

### 3.2 Real failures that hardened the system

Five concrete failures caught during the study (all preserved as invalidated runs) explain why `homelab-llm` carries its deterministic guards:

1. **Git history leak in early workspaces:** initial workspaces mounted the main repo's `.git` and kept branches with later commits containing the real fixes. On November 22 we caught `DeepSeek V4.1 Flash` reading the real fix from `develop` three times (neither Ornith nor Inkling tried to read history). We quarantined those runs unscored, switched to Git mirrors cut cleanly at each issue's base commit so there is zero direct access to the root repository, and reran the scored benchmarks cleanly.
2. **Barrel ripple effects and the blind Vitest regex:** re-exporting a new component from an index barrel (`place-photos/index.ts`) that imported `ErrorBoundary/withTranslation` broke 68 related tests using partial `react-i18next` mocks. Worse, in an intermediate iteration our base-commit diff comparator missed those failures because Vitest printed `FAIL  |dom| path` and our regex did not match the `|dom|` prefix. Fixing the parser, adding a hard gate rejecting any commit that introduces a new regression against the base commit, and launching background checks whenever barrels, hooks, or i18n files change closed the gap.
3. **Silent disk-full failure (`ENOSPC`):** Docker cache filled 96% of the disk; `git status` failed for lack of space, `pi-lite` misread that as "no changes", and passed the step without committing, leaving Opus waiting 30 minutes. A failing `git status` is now an immediate hard error.
4. **Accidental prompt contamination on `#2521`:** after an earlier failure on `#2521` (creating a `<label>` instead of a `<button>`), we added a generic rule stating that an action named in an issue should be a button with that accessible name, which mirrored what the hidden evaluation test checked and was guidance solo Opus never received. Once spotted, we invalidated that block of iterations as generalization evidence on `#2521`/`#804`, purged the rule immediately, and adopted the discipline of validating prompt changes strictly on held-out issues and external benchmarks.
5. **The leading space in `git status --porcelain`:** when a step modified a single file, calling `.strip()` on output stripped the leading status space, mangled the filename, and caused the harness to skip `typecheck` and `eslint`.

*Table 3. Key milestones across the seventeen harness-tuning iterations.*

| Phase | Core change introduced | Measured impact |
| --- | --- | --- |
| Phase 1 · Initial prototype | First Opus + Inkling orchestration (local, then remote HTTP MCP) | On `#2521`, cost fell from $7.77 (initial baseline) to $1.54 (local) and $3.04 (remote MCP) while keeping 5/5. |
| Phase 2 · Exact editing | Multi-step plans + replacing `apply_patch` with exact `worker_edit` | Eliminated 54K chars of failed diffs; returned heavy editing to the worker. |
| Phase 3 · Fresh sessions | Clean `pi` session reset on every step | Peak worker context dropped to 15–28K; remote cost fell to $1.82–$1.94 on `#2521`. |
| Phase 4 · Parallel verification | Parallel `report` checks + deterministic 90% hand-off | Verification loop fell from ~23 min cumulative to 2–3 min. |
| Phase 5 · Controls & gate | `Opus → Opus` and `Sonnet` controls; `UD-Q3_K_XL`; base-commit gate | Confirmed Opus on top + local below; base-commit gate stopped regressions. |
| Phase 6 · Final local model | Merged `pi-adapted` LoRA + 60K window with `--offload off` | Steps 16%–32% faster (on `#2521`/`#804`); zero silent CPU spills. |
| Phase 7 · Cleanup & scout | Purged contaminated rule + Haiku 5.5 scout + trimmed MCP schemas | Stable under 60 s HTTP MCP clients; 7/7 on clean issues ($4.82 vs. $8.99 solo). |
| Phase 8 · Final architecture | Replaced client MCP with Rust `hl-worker` CLI + Bash-only (`--tools Bash`) | Across 9 issues: 60/60 hidden tests, 7,931/7,931 related tests, $0.72/task, 11.4 min/task. |

### Where the final harness fits best

After all that hardening, `homelab-llm`'s behavior is predictable by task shape:

- **Where it shines:** multi-file issues with tests, repetitive refactors across several screens (such as `#2521`, cutting 74% off solo Opus's $5.52 on the final test suite), and long state-debugging loops (we examine the extreme `#2980` case in Part 3).
- **Where shortcuts make sense (and a limit we caught later):** for tiny surgical edits (like `#2321`, a minimal CSS tweak), waking the local worker adds unnecessary latency; the protocol therefore lets Opus apply a verified `hl-worker edit` (capped at 30 lines per call). In Part 3 we will see what happens when that cap applies per call rather than as a cumulative per-task budget.

## 4. Communication: MCP vs. a Rust CLI (`hl-worker`) and Code Mode

Through the first sixteen iterations, Claude Code talked to `homelab-llm` over **MCP** (*Model Context Protocol*) via HTTP. It worked and already cut solo Opus spend in half. Inspecting turn-by-turn traces, however, showed that how the client consumed tools was adding measurable, avoidable friction.

Before looking at numbers, an important caveat is in order. It has become fashionable to declare that "MCP is dead", which strikes me as overly simplistic. MCP is not dead: it remains the right fit when connecting an agent to external services behind OAuth, when the client has no shell (web, desktop, or mobile apps), when you need dynamic tool discovery across servers, or when teams require auditable per-tool permissions. In fact, our own Rust CLI still speaks to the exact same `/mcp` JSON-RPC endpoint on the server. The issue is not MCP as a protocol in the abstract, but injecting schemas and polling from the client in one specific setting: a coding agent that already lives inside a terminal orchestrating long-running local workers.

In this article, we use **Code Mode** in its strictest sense to name that alternative: launching the agent with a single tool (`--tools "Bash"`), zero MCP schemas, and zero auxiliary client tools, letting the shell handle composition.

### 4.1 Why client-side MCP penalized long-running workers

Measuring those sixteen MCP iterations exposed four practical bottlenecks:

1. **Fixed schema tax on every turn:** even after trimming our server from 15 tools (13.3 KB) to 10 tools (5.7 KB), every turn carried all MCP JSON schemas plus roughly 15 local client tools in its input prefix.
2. **60-second timeouts and empty polling turns:** a local GPU step or test suite runs for 2 to 8 minutes. To stay compatible with MCP clients that drop HTTP calls at 60 seconds (such as Antigravity), we capped server waits at `WAIT_MAX = 45 s` and returned `"still running, call worker_wait again"`. Even though Claude Code allows longer tool timeouts, that shared cap caused 12 to 19 empty polling turns per issue, re-sending orchestrator context just to ask whether the worker had finished.
3. **No command composition:** with atomic MCP tool calls, starting a worker, running a scout, reading three line ranges, and filtering a `grep` required multiple cloud round-trips.
4. **JSON escaping friction:** stuffing code, diffs, and fact lists into JSON arguments led to avoidable truncations and retries.

### 4.2 `hl-worker` (Rust) and Bash-only mode (`--tools Bash`, zero client MCP)

In the final architecture, we kept the gateway, its `/mcp` endpoint, the `pi-lite` sandbox, and local `Inkling 2 Mini` untouched. Two things changed in the orchestrator client at once: replacing the MCP connection with **`hl-worker`**, a zero-dependency compiled Rust binary (395 KB, 0.9 ms startup) talking HTTP/1.1 to the same gateway endpoint, and launching Claude Code with Bash only (`--tools "Bash"`), stripping both MCP schemas and redundant local client tools.

That removed all four bottlenecks together:

- **Transparent internal auto-wait:** when `hl-worker plan` or `hl-worker scout` gets `"still running"`, the Rust binary itself polls until completion (with `BASH_DEFAULT_TIMEOUT_MS = 600000`). Polling turns in Opus dropped to zero.
- **Shell-friendly syntax:** concise subcommands like `hl-worker start`, `hl-worker scout`, `hl-worker read <wid> path1:10-80 path2:1-50` (batched range reads), `hl-worker plan <<'EOF'` (zero JSON escaping), `hl-worker edit`, and `hl-worker test`.
- **Real shell composition:** given clean Bash, Opus chained commands (`&&`, pipes `|`, `$()` substitution, and tiny helper scripts) in 118 of 127 total calls across Travel Ruter (93%).

### 4.3 Controlled A/B/C test with Opus 5.5 (9 real issues)

To evaluate practical impact with the same orchestrator, we compared all three setups using the exact same Claude Opus 5.5, repository, hidden evaluation tests, and nine main Travel Ruter issues (one run per issue; all dollar figures are API-equivalent list prices).

*Table 4. Controlled A/B/C test across the nine main Travel Ruter issues with Claude Opus 5.5 (identical local `Inkling 2 Mini` in both hybrid arms). Related-test denominators vary slightly per arm because Vitest selects tests based on which files each patch touches.*

| Metric (9 Travel Ruter issues) | Opus 5.5 solo | Opus + Inkling via MCP | `homelab-llm` (Rust CLI + Bash-only) | Δ CLI vs. MCP | Δ CLI vs. Solo |
| --- | --- | --- | --- | --- | --- |
| Hidden evaluation tests | 60/60 (100%) | 60/60 (100%) | 60/60 (100%) | Same | Same |
| Related tests (this run) | 7,953/7,955 (2 fails in `#2323`) | 7,918/7,920 (2 fails in `#2323`) | 7,931/7,931 (0 fails) | −2 fails | −2 fails |
| Total API-equiv. cost (9 issues) | $15.61 ($1.73/task) | $7.39 ($0.82/task) | $6.46 ($0.72/task) | −12.6% | −58.6% |
| Mean `cache_read` per task (total) | 3,001K (27.01M) | 718K (6.47M) | 480K (4.32M) | −33.1% | −84.0% |
| Mean Opus turns per task | 54.2 | 18.8 | 15.1 | −19.7% | −72.1% |
| Mean wall time per task (total) | 4.5 min (40.8 min) | 13.9 min (125.5 min) | 11.4 min (102.3 min) | −18.0% | +2.5× (slower) |
| Local GPU calls and tokens | 0 | ~400 reqs | 453 reqs / 208K tokens | n/a | $0 API |

Figure 3 summarizes all four dimensions. Moving from client-side MCP to the Rust CLI in Bash-only mode passed 60/60 hidden evaluation tests (and in this run avoided the two related-test failures seen in `#2323` under both solo Opus and MCP), while trimming cost by 12.6%, cache reads by 33.1%, turns by 19.7%, and wall time by 23.2 minutes (−18.0%). Against solo Opus 5.5, savings reach 58.6% in cost and 84.0% in cache reads, at the expense of 2.5× longer total wall time (and up to ~3.3× on short tasks like `#1561`) because bulk editing moves onto our 16 GiB local GPU.

Three honest limits belong right next to Table 4:

1. **Missing intermediate control ("Opus in Bash-only mode without a local worker"):** the 58.6% drop vs. solo Opus combines three simultaneous changes: Bash-only mode (fewer schemas in context), the Haiku 5.5 scout, and delegating to local Inkling. We did not run a Bash-only Opus-without-worker arm across these nine issues, so we cannot credit the entire reduction to the GPU alone; we return to this with revealing data when auditing `SWE-bench Pro V2` in Part 3.
2. **Single-run variance (`n = 1`) between CLI and MCP:** per issue, the CLI arm was slightly pricier than MCP on `#2322` ($0.94 vs. $0.88) and `#804` ($0.97 vs. $0.81), and part of the MCP arm's penalty came from setting `WAIT_MAX = 45 s` for 60-second clients and keeping local client tools enabled. Turn, cache, and wall-time gains are clear, while the 12.6% cost delta on single runs sits close to run-to-run noise.
3. **Only extreme debugging loops invert wall time:** in Part 3 we will see that `homelab-llm` beats solo Opus on both cost and wall-clock time only when solo Opus falls into long debugging spirals (such as the `#2980` state race condition).

![Controlled A/B/C test with Opus 5.5 comparing Solo, MCP, and Rust CLI in Bash-only mode](/posts/harness-matters-opus-orchestrator-pi-lite-mcp-vs-cli/images/figure-03-mcp-vs-cli-opus-en.png)

*Figure 3. Controlled A/B/C comparison across the nine main Travel Ruter issues with the same Claude Opus 5.5. A: total API-equivalent cost in USD. B: cumulative cache reads (`cache_read`). C: mean Opus turns per issue. D: total wall time; the Rust CLI in Bash-only mode cuts 23.2 minutes (−18.0%) versus client-side MCP by removing polling turns and composing shell pipelines.*

## 5. Wrap-up and Next Step: External Benchmarks and Real Economics

Part 2 shows that a fast local model delivers real value only when surrounded by an environment tailored to its physical limits. The exact same `Inkling 2 Mini` that hit 88 compactions and three timeouts in vanilla `pi` solved 9 of 9 development issues with zero related-test failures once wrapped in fresh per-step sessions under `pi-lite`, guided by Opus 5.5, and driven through a lean Rust CLI in Bash-only mode. It also leaves a balanced takeaway on protocols: MCP remains valuable for remote integrations and non-terminal clients (our gateway still exposes `/mcp`), yet for orchestrating long local workers from a terminal agent, moving schemas out of client context and polling into the CLI saved a third of cache reads and nearly a fifth of wall time.

With `homelab-llm` frozen, two uncomfortable questions remained to avoid home-field bias: how does this exact system hold up on public external benchmarks we never tuned on (`SWE-bench Pro V2` and `Terminal-Bench v4.1.0`), and does local AI actually pay off economically once you count whole-system electricity, today's hardware cost, and ultra-cheap open-weight subscriptions? We close the series with the full, unvarnished numbers in [Part 3](/blog/local-ai-hybrid-benchmarks-economics-vs-cheap-apis).

## Methodological Notes and Experimental Log

- **Harnesses and iteration history:** comparative runs (`pi` vanilla, `gentle-pi 5.0.0`, `jeito / codeweave-pi`, `lean`, and `method` on `UD-IQ3_XXS`) on `#804` and `#2521`, `pi-lite` implementation (~490 lines of TypeScript), and seventeen design iterations (November 18 to December 1, 2026).
- **Travel Ruter evaluation:** full results on the nine main issues (`#1465`, `#1561`, `#2322`, `#2323`, `#2321`, `#2519`, `#2639`, `#2521`, `#804`) plus the solo `Inkling 2 Mini` control on vanilla `pi 1.6.1` (December 3, 2026).
- **MCP vs. CLI transport:** controlled comparison of client-side MCP versus the compiled Rust `hl-worker` binary (395 KB, 0.9 ms startup) with Claude Code in Bash-only mode (`--tools Bash`), including shell-composition counts (118/127 calls).
- **Recorded study failures:** Git history leak exploited by `DeepSeek V4.1 Flash` (quarantined and fixed with per-base Git mirrors), 68 barrel failures plus the Vitest `|dom|` regex bug, silent `ENOSPC` disk-full error, accidental `#2521` prompt contamination purged prior to final runs, and the `git status --porcelain` leading-space bug.
