# Figure placement and accessibility

The article places the figures and their captions in order. Use the following alt text in website rendering and keep each caption once.

## Figure 1: images/figure-01-solo-vs-orchestrated-en.png

Alt: Comparison of solo Inkling 2 Mini versus orchestrated with Opus and pi-lite

Caption: Figure 1. Controlled ablation across the nine main Travel Ruter issues using the exact same local model (Inkling 2 Mini final build on InklingEngine v0.3.0, 60K, 100% VRAM). A: per-issue wall time against the 45-minute cap; red bars mark the three issues where vanilla pi timed out without committing (#2521, #2323, #2322). B: aggregate results across hidden evaluation tests, clean commits, wall time, and context compactions.

## Figure 2: images/figure-02-architecture-flow-en.png

Alt: Final homelab-llm hybrid architecture linking Opus 5.5, Haiku 5.5, hl-worker, and pi-lite on an RTX 4080

Caption: Figure 2. Conceptual architecture of homelab-llm. Opus 5.5 runs inside Claude Code with access only to Bash (zero client MCP schemas) and talks to the local gateway through the Rust hl-worker binary. The gateway dispatches read-only lookups to Haiku 5.5 and implementation steps to the pi-lite systemd sandbox, which invokes Inkling 2 Mini on the RTX 4080 and enforces the deterministic report gate before allowing any commit.

## Figure 3: images/figure-03-mcp-vs-cli-opus-en.png

Alt: Controlled A/B/C test with Opus 5.5 comparing Solo, MCP, and Rust CLI in Bash-only mode

Caption: Figure 3. Controlled A/B/C comparison across the nine main Travel Ruter issues with the same Claude Opus 5.5. A: total API-equivalent cost in USD. B: cumulative cache reads (cache_read). C: mean Opus turns per issue. D: total wall time; the Rust CLI in Bash-only mode cuts 23.2 minutes (−18.0%) versus client-side MCP by removing polling turns and composing shell pipelines.
