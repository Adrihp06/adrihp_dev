---
title: "Mnemosyne — agentic duplicate detection for bug bounty reports"
category: projects
summary: "Mnemosyne is an open-source system I built in December 2025 that detects duplicate bug bounty reports: hybrid retrieval in Qdrant (dense plus BM25, fused with RRF), cross-encoder re-ranking, and a ReAct agent on the Claude Agent SDK that refines its search and explains each decision."
start: "2025-12"
tags: ["agents", "react", "rag", "hybrid-search", "qdrant", "reranking", "claude-agent-sdk", "python"]
links:
  - { label: "GitHub: Mnemosyne", url: "https://github.com/Adrihp06/Mnemosyne" }
  - { label: "Write-up", url: "https://adrihp.dev/blog/mnemosyne-bug-bounty-duplicate-detection/" }
order: 3
draft: false
updated: "2026-12-03"
---

Mnemosyne detects duplicate vulnerability reports in bug bounty programmes. It is open source, with a command-line interface and a Docker setup.

## How it works

- **Hybrid retrieval.** Reports are normalized and indexed in Qdrant. A search combines dense embeddings (BGE) and keyword search (BM25), fused with Reciprocal Rank Fusion.
- **Re-ranking.** A cross-encoder (FlashRank) re-ranks the candidates for precision.
- **ReAct agent.** A Claude agent on the Claude Agent SDK uses search and re-ranking as tools. After each search it decides whether the answer is good enough to stop, or whether to run the pipeline again with a different starting query to find other similar reports. That decision is why there is an agent and not a single search.
- **Decision.** Each report is classed as a duplicate, similar or new, with the agent's reasoning attached.

## Results

- **Accuracy.** On the edge cases where a single search did poorly (about 0.67 accuracy), the agent's ability to refine its query lifted overall detection accuracy to 0.89. Adding semantic search to keyword search improved recall by about 55 %.
- **Latency.** A typical scan takes about 30 to 40 seconds over five iterations, and clear duplicates stop early in 10 to 15 seconds. The median was about 30 seconds, and even very large reports took under 50 seconds.

## My part

I designed and built it alone. I first wrote the ReAct loop by hand with the Anthropic Python SDK (about 400 lines) and later moved it to the Claude Agent SDK, which gave better observability and cost tracking.

## Status and limits

- It is an open-source project.
- I evaluated it myself. The size of the evaluation set and the cost per report are not published.
