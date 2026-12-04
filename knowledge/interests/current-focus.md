---
title: "What I am working on now: agent harnesses and small models"
category: interests
summary: "Agent harnesses that let coding agents work with the fewest tokens per task, and small and local models. I built homelab-llm, a hybrid coding system in which Claude Opus 5.5 plans and a local model on a 16 GiB RTX 4080 writes the code, and published the results as a three-part series with public benchmarks and the economics."
tags: ["agents", "agent-harness", "small-models", "local-ai", "llm-inference", "evaluation", "llm-economics", "mcp"]
order: 1
draft: false
updated: "2026-12-04"
---

## What I follow most closely

- **Agents and harnesses**, and in particular harnesses that let coding agents work efficiently, with the fewest tokens per task.
- **Small and local models**: how much real engineering work they can do when the harness around them is right, and what that costs.
- **Agents in processes that could not be automated before.** In Travel Ruter, for example, a Gemini decision model evaluates the photos on the platform. That kind of use fascinates me.

## What I built: a frontier brain with local muscle

Between November and December 2026 I built homelab-llm, a hybrid coding system. Claude Opus 5.5 plans and orchestrates, Haiku 5.5 does read-only scouting, and a local model (Inkling 2 Mini, quantized, on a 16 GiB RTX 4080) writes the code and runs the tests inside pi-lite, a minimal harness that bounds each step. Opus talks to the local worker through hl-worker, a small Rust CLI, with Bash as its only tool. I evaluated it on the Travel Ruter codebase and on two public benchmarks, and wrote it up as a three-part series:

1. [Local AI on a 16 GB GPU](https://adrihp.dev/blog/local-ai-16gb-rtx4080-inkling-inference-engines): on the same RTX 4080, a specialised inference engine and keeping the whole model in VRAM took generation on real code prompts from 33.5 to 124.2 tokens per second.
2. [Why the harness matters: Opus 5.5 Orchestrating Local AI](https://adrihp.dev/blog/harness-matters-opus-orchestrator-pi-lite-mcp-vs-cli): across nine Travel Ruter issues, the same local model went from 49/60 hidden evaluation tests on its own to 60/60 when Opus planned and pi-lite bounded each step, at $0.72 per issue. Replacing the client's MCP connection with the Rust CLI cut cost by another 12.6%.
3. [Does local AI pay off?](https://adrihp.dev/blog/local-ai-hybrid-benchmarks-economics-vs-cheap-apis): outside my own repository the picture is mixed. On Terminal-Bench v4.1.0, cost fell 90.7% against Opus alone, but only 4 of 12 tasks passed every check. On SWE-bench Pro V2, auditing the traces showed that Opus had bypassed the local model on 7 of 12 tasks, so I do not count that score as evidence of local offload. At today's prices, a new €2,500 machine does not pay back against cheap open-weight APIs.

## What I take from it

- **The harness matters as much as the model.** A long system prompt starved a 60K context window, and stripping reasoning between turns destroyed the model's working memory. What worked was a planning gate and tightly scoped steps under a stronger planner.
- **MCP is not dead.** It remains the right fit for remote integrations and clients without a shell. For a terminal agent orchestrating long-running local workers, a lean CLI was cheaper.
- **The split itself may be the most valuable part.** Opus orchestrating cheaper cloud models, rather than a home GPU, could cut spend in a similar way without quantization limits. I have not benchmarked it yet; it is an open hypothesis.

## How it connects to my work

I prefer not to put frontier models everywhere inside product agents. The design I aim for is a router that sends each request to a small model and escalates to a large one only when needed, because the cost of the most capable models inside an agent soars. Deploying and running models on a GPU is the area I am strengthening now, and this project is how I am doing it, with the hardware I have at home.

## Scope and limits

- The figures come from my own experiments, on the hardware, models and dates given in each article, where the methodology and caveats are explained.
- Nine of the Travel Ruter issues were also used to tune the harness; the held-out results are in Part 3.
