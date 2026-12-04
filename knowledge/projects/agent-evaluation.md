---
title: "How I evaluate AI agents"
category: projects
summary: "I evaluate agents on real tasks and grade what they actually did, not only what they said: frozen scenario sets with an LLM judge and checks on the saved state gate every change to Travel Ruter's agent, and my coding-agent harness is measured with hidden tests, ablations, held-out issues, two public benchmarks and trace audits. Three published studies show the method, the results and their limits."
tags: ["evaluation", "agents", "agent-harness", "llm-as-judge", "benchmarks", "observability", "llmops"]
order: 2
draft: false
updated: "2026-12-04"
---

Evaluation is how I decide whether a change to an agent ships. I have built it into my own product, Travel Ruter, and used it to develop and measure homelab-llm, my hybrid coding-agent system. Three of my blog posts are evaluation studies, and a fourth screens local models on real issues.

## How I approach it

- **Real tasks.** Travel Ruter's assistant is evaluated on conversations over a real, saved trip. My coding harness is evaluated on real Travel Ruter issues that had already been closed and deployed to production, and then on public benchmarks to avoid home-field bias.
- **Grade what the agent did, not only what it said.** An LLM judge grades each answer, and separate checks verify the state that was actually saved. For coding agents, hidden evaluation tests that the agent never sees are added only after the run, along with typecheck, lint, architecture checks and the related test suites.
- **Freeze the set before running, and keep a held-out set** that was never used to tune the harness or the prompts.
- **Measure quality, cost and latency together.** Every run is traced, with model calls, tool calls, tokens, cost and latency.
- **Read the traces.** A score is only evidence for what actually produced it.
- **State the limits**: sample size, single runs, judges that are not blinded and missing controls.

## Travel Ruter: an evaluation gate for every agent change

- **The gate.** A frozen set of 50 scenarios, graded with a rubric by an LLM judge plus checks on what was actually saved, gates every change to the agent. Its regressions have made me revert changes, for example a change to web search.
- **Tracing.** Every conversation is traced with Logfire/OpenTelemetry (model, tool calls, tokens, cost and latency), and each turn records the agent version that answered it.
- **A published study.** [Making a travel agent do less work](https://adrihp.dev/blog/jev-travel-ruter-context-cache-agent-efficiency/) compares the previous agent architecture with one in which a decision model selects the context and tools, on the same model. I ran 30 new four-turn scenarios over a fresh seven-day Lisbon and Porto trip, frozen before running, each starting from an isolated copy of the same state. I measured three things: response acceptance per turn (75/120 to 96/120), strict conversation success, where every turn passes and the final state matches (0/30 to 18/30), and correct saved changes in the 18 scenarios that modify data (15/18 in both). In a ten-scenario instrumented subset, mean latency fell 45% and inference cost fell 42%. The study states its limits: a single itinerary, one run per arm, a judge that knew which arm it was grading and no per-component ablation.

## homelab-llm: evaluating a coding-agent harness

The three-part series ([Part 1](https://adrihp.dev/blog/local-ai-16gb-rtx4080-inkling-inference-engines), [Part 2](https://adrihp.dev/blog/harness-matters-opus-orchestrator-pi-lite-mcp-vs-cli), [Part 3](https://adrihp.dev/blog/local-ai-hybrid-benchmarks-economics-vs-cheap-apis)) is an evaluation of a system in which Claude Opus 5.5 plans and a local model writes the code.

- **Clean conditions.** Hidden tests added after the run; workspaces cloned from Git mirrors cut at the commit before each fix; offline containers on the public benchmarks; and re-grading in a fresh verifier container with the official scripts. The Git mirrors came after I caught a model reading the real fix from later Git history; those runs were quarantined and never scored.
- **Model screening.** Five local models and a cheap cloud baseline ran in the same agent on five real issues, graded with hidden tests, typecheck, lint, architecture checks and about 3,750 related project tests.
- **Ablation.** The same local model, solo and orchestrated, on nine issues: hidden tests went from 49/60 to 60/60 and clean commits from 6/9 to 9/9.
- **Controlled A/B/C test.** With the same Opus 5.5 on the same nine issues, Opus alone, Opus with the local model over MCP, and Opus with the local model over a Rust CLI all passed 60/60. Total cost was $15.61, $7.39 and $6.46.
- **Held-out issues.** Three issues never used for tuning: 7/12 hidden tests. I did not run Opus alone on them, so there is no frontier baseline for that score.
- **Public benchmarks.** Deterministic stratified slices of 12 tasks (seed 42) from SWE-bench Pro V2 and Terminal-Bench v4.1.0, with 95% Wilson confidence intervals for the scores.
- **Trace audit.** The system solved 10 of 12 SWE-bench Pro tasks, but the traces showed that Opus had bypassed the local model on 7 of them by chaining small direct edits, each within the per-call limit. I do not count that score as evidence of local offload, and the fix is a cumulative budget per task.
- **What evaluation caught in the harness.** A parser that missed failing tests because of a `|dom|` prefix in Vitest's output; a prompt rule that mirrored what a hidden test checked, which I removed, so prompt changes are now validated only on held-out issues and external benchmarks; and a full disk that the harness misread as "no changes".

## Before agents: evaluation in production ML

At Intelequia, every project ships with versioning, automated training, experiment tracking and monitoring. At DISA, the MLOps platform I built promoted models by champion/challenger comparison after each retraining.

## Scope and limits

- The figures come from my published articles, where the methodology, the dates and the caveats are explained.
- Most comparisons are single runs on small sets: they show patterns and failure modes, not leaderboard rankings.
