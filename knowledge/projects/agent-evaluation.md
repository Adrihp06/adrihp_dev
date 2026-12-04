---
title: "How I evaluate AI agents"
category: projects
summary: "For me, evaluation is part of building an agent, not a step at the end. I test agents on real tasks, grade what they actually did rather than what they said, freeze the tasks before running and keep some for validation only, look at quality, cost and latency together, and read the traces before trusting a score. This is how every change to Travel Ruter's agent is checked and how I developed my coding-agent harness."
tags: ["evaluation", "agents", "agent-harness", "llm-as-judge", "benchmarks", "observability", "llmops"]
order: 2
draft: false
updated: "2026-12-04"
---

For me, evaluation is part of building an agent, not a step at the end. An agent changes with every prompt, tool or model I touch, and without a way to measure those changes I cannot tell whether it got better or just behaves differently. So before a change ships, the question is not whether it looks better in a few conversations, but whether it holds on a set of tasks I fixed in advance.

## How I work

I evaluate agents on the kind of work they will actually do. Travel Ruter's assistant is tested on conversations over a real, saved trip, and my coding harness on real Travel Ruter issues that had already been shipped to production. When it makes sense I add public benchmarks, to check that what works in my own repository also holds in code the agent has never seen.

I grade what the agent did, not only what it said, because a fluent answer can still leave the wrong state behind. In Travel Ruter, an LLM judge grades each answer with a rubric and separate checks verify what was actually saved. With coding agents, the agent never sees the tests used to grade it: they are added only after the run, along with type checks, lint and the project's own test suites.

I freeze the tasks before running and keep some that are never used to tune prompts or the harness. It is easy to overfit an agent to the tasks you iterate on. In one case a prompt rule I had added ended up mirroring what a hidden test checked; I removed it, and since then I validate prompt changes only on tasks kept for validation.

I look at quality, cost and latency together, because a change can improve one and worsen another. Every run is traced, with model calls, tool calls, tokens, cost and latency, so the trade-off is visible.

I read the traces before trusting a score. A score is only evidence of what actually produced it. On one public benchmark, my coding system scored well, but the traces showed that on most tasks the orchestrator had done the work itself instead of handing it to the local model. The score was real, but it did not measure what I wanted to measure, so I do not use it as evidence for that.

I also write the limits next to the results: small samples, single runs and missing controls.

## Where I apply it

In Travel Ruter, every change to the assistant goes through a frozen set of scenarios, graded by an LLM judge with a rubric and by checks on the saved state. Regressions there have made me revert changes. Each conversation in production is traced with Logfire/OpenTelemetry, with the agent version that answered it. I published a comparison of two agent architectures, [Making a travel agent do less work](https://adrihp.dev/blog/jev-travel-ruter-context-cache-agent-efficiency/), with its method and its limits.

In homelab-llm, my hybrid coding system in which Claude Opus 5.5 plans and a local model writes the code, evaluation drove the design of the harness. I screened local models on real issues, compared the same model with and without orchestration, compared MCP with a lean CLI under the same orchestrator, kept held-out issues and ran two public benchmarks in isolated containers. Evaluation also caught bugs in the harness itself, such as a parser that missed failing tests. The method and the results are in the three-part series: [Part 1](https://adrihp.dev/blog/local-ai-16gb-rtx4080-inkling-inference-engines), [Part 2](https://adrihp.dev/blog/harness-matters-opus-orchestrator-pi-lite-mcp-vs-cli) and [Part 3](https://adrihp.dev/blog/local-ai-hybrid-benchmarks-economics-vs-cheap-apis).

The habit comes from production ML. At DISA, the MLOps platform I built promoted models by champion/challenger comparison after each retraining, and at Intelequia every project ships with versioning, automated training, experiment tracking and monitoring.
