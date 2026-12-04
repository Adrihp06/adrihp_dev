#!/usr/bin/env python3
"""Generate Part 3 charts in Style A (Editorial Research, strict 3-role palette).

Usage:
  uv run --with matplotlib python3 draw_figures.py --lang es
  uv run --with matplotlib python3 draw_figures.py --lang en
  uv run --with matplotlib python3 draw_figures.py --lang both
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "local-ai-hybrid-study"))
from chart_theme import (
    ALERT,
    ALERT_TINT,
    BODY,
    INK,
    MONO,
    MUTED,
    NEUTRAL,
    PAPER_BG,
    PRIMARY,
    RULE_LIGHT,
    SUBTLE,
    SURFACE_TINT,
    add_section_header,
    create_canvas,
    save_figure,
)

OUT = Path(__file__).resolve().parent / "images"


def make_figure_1_swebench(lang: str = "es") -> None:
    is_es = lang == "es"
    fig, bg = create_canvas(
        width_in=12.6,
        height_in=7.6,
        kicker="FIGURA 1 · SWE-BENCH PRO V2 (HARD-51)" if is_es else "FIGURE 1 · SWE-BENCH PRO V2 (HARD-51)",
        title=(
            "10/12 resueltas a 0,82 $/tarea, pero Opus se saltó a Inkling en 7 de 12"
            if is_es
            else "10/12 solved at $0.82/task, yet Opus bypassed Inkling on 7 of 12"
        ),
        subtitle=(
            "Corte estratificado (seed=42, 11 repos, 4 lenguajes) · protocolo offline (--network none) y re-evaluación en contenedor virgen"
            if is_es
            else "Stratified slice (seed=42, 11 repos, 4 languages) · offline (--network none) + pristine verifier re-grade"
        ),
        legend_items=(
            [
                (PRIMARY, "Aprobada con Inkling RTX 4080 (4/5)"),
                (NEUTRAL, "Aprobada directo por Opus vía edit (6/7, 0 GPU)"),
                (ALERT, "Fallida por 1 test (2/12)"),
            ]
            if is_es
            else [
                (PRIMARY, "Passed w/ local Inkling RTX 4080 (4/5)"),
                (NEUTRAL, "Passed directly by Opus via edit (6/7, 0 GPU)"),
                (ALERT, "Failed by 1 test (2/12)"),
            ]
        ),
        source_note=(
            "Fuente: ejecución oficial de homelab-llm sobre HARD-51 (dic. 2026); referencias públicas: Scale AI / LMArena (SWE-bench Pro) y CursorBench (benchmark distinto)."
            if is_es
            else "Source: official homelab-llm run on HARD-51 (Dec 2026); public references: Scale AI / LMArena (SWE-bench Pro) and CursorBench (separate benchmark)."
        ),
        footer_right="IA LOCAL · PARTE 3 · DIC. 2026" if is_es else "LOCAL AI · PART 3 · DEC 2026",
    )

    add_section_header(
        bg, x=0.045, y=0.755, w=0.555,
        heading="A. Coste por tarea (USD) y quién ejecutó el parche" if is_es else "A. Cost per task (USD) and who wrote the patch",
        subheading="Sin GPU (7): 0,74 USD · 3,2m (6/7) · Con Inkling (5): 0,93 USD · 5,6m (4/5)" if is_es else "No GPU (7): 0.74 USD · 3.2m (6/7) · W/ Inkling (5): 0.93 USD · 5.6m (4/5)",
    )

    tasks = [
        ("tutao/tutanota", "TS", 1.77, 8.5, 21, True, "PASS · 21 GPU"),
        ("ansible (d720)", "Py", 1.44, 5.5, 0, True, "PASS · 0 GPU (edit)"),
        ("protonmail/web", "JS", 1.32, 11.6, 65, False, "FAIL 2/3 · 65 GPU"),
        ("openlibrary", "Py", 0.72, 2.1, 0, True, "PASS · 0 GPU (edit)"),
        ("flipt-io/flipt", "Go", 0.70, 3.3, 0, True, "PASS · 0 GPU (edit)"),
        ("teleport", "Go", 0.67, 2.8, 0, True, "PASS · 0 GPU (edit)"),
        ("vuls", "Go", 0.63, 2.9, 6, True, "PASS · 6 GPU"),
        ("NodeBB/NodeBB", "JS", 0.60, 3.2, 0, False, "FAIL 310/311 · 0 GPU"),
        ("navidrome", "Go", 0.59, 2.8, 0, True, "PASS · 0 GPU (edit)"),
        ("element-web", "JS", 0.56, 3.1, 12, True, "PASS · 12 GPU"),
        ("qutebrowser", "Py", 0.49, 2.5, 0, True, "PASS · 0 GPU (edit)"),
        ("ansible (d624)", "Py", 0.38, 1.8, 4, True, "PASS · 4 GPU"),
    ]

    ax1 = fig.add_axes([0.165, 0.145, 0.435, 0.530], frameon=False)
    n = len(tasks)
    ys = np.arange(n)[::-1]

    ax1.set_xlim(0, 3.15)
    ax1.set_ylim(-0.65, n + 0.15)
    ax1.set_xticks([0.5, 1.0, 1.5, 2.0])
    ax1.set_xticklabels(["0,5 $" if is_es else "$0.5", "1,0 $" if is_es else "$1.0", "1,5 $" if is_es else "$1.5", "2,0 $" if is_es else "$2.0"], fontsize=8.0, color=MUTED, fontfamily=MONO)
    ax1.set_yticks(ys)
    ax1.set_yticklabels([f"{t[0]} ({t[1]})" for t in tasks], fontsize=8.3, color=INK)
    ax1.tick_params(axis="both", length=0, pad=6)
    ax1.xaxis.grid(True, linestyle="-", linewidth=0.5, color=RULE_LIGHT, alpha=0.8)
    ax1.set_axisbelow(True)
    for sp in ax1.spines.values():
        sp.set_visible(False)

    ax1.axvline(0.82, color=SUBTLE, linestyle="--", linewidth=0.8, alpha=0.45, zorder=1)
    ax1.text(0.84, n - 0.12, "media 0,82 $" if is_es else "mean $0.82", fontsize=7.3, color=SUBTLE, fontfamily=MONO, va="center", ha="left")

    for y, (repo, lg, cost, mins, gpu, passed, detail) in zip(ys, tasks):
        col = ALERT if not passed else (PRIMARY if gpu > 0 else NEUTRAL)
        ax1.add_patch(Rectangle((0, y - 0.30), cost, 0.60, facecolor=col, edgecolor="none", zorder=3))
        c_str = f"{cost:.2f}".replace(".", ",") + " $" if is_es else f"${cost:.2f}"
        m_str = f"{mins:.1f}".replace(".", ",") + "m" if is_es else f"{mins:.1f}m"
        txt = f"{c_str} · {m_str} · {detail}"
        t_col = ALERT if not passed else (PRIMARY if gpu > 0 else SUBTLE)
        ax1.text(cost + 0.05, y, txt, fontsize=7.5, fontweight="bold" if (not passed or gpu > 0) else "normal", color=t_col, fontfamily=MONO, va="center", ha="left", zorder=4)

    bg.text(
        0.045, 0.095,
        "Python 4/4 · Go 4/4 · TS 1/1 · JS 1/3 (108 peticiones GPU en 5 tareas)."
        if is_es
        else "Python 4/4 · Go 4/4 · TS 1/1 · JS 1/3 (108 GPU requests across 5 tasks).",
        fontsize=8.6, fontweight="bold", color=INK, va="center", ha="left",
    )

    add_section_header(
        bg, x=0.635, y=0.755, w=0.330,
        heading="B. Coste y precisión frente a referencias" if is_es else "B. Cost & accuracy vs. references",
        subheading="USD por tarea (menor coste) · precisión en paréntesis" if is_es else "USD per task (lower cost) · accuracy in parentheses",
    )

    ax2 = fig.add_axes([0.635, 0.145, 0.330, 0.530], frameon=False)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 100)
    ax2.axis("off")

    refs = [
        ("Opus 5.5 Max (CursorBench*, ~165 t)" if is_es else "Opus 5.5 Max (CursorBench*, ~165 t)", 13.43, "13,43 $" if is_es else "$13.43", NEUTRAL),
        ("Opus 5 Pro mediana (98,0 % en 51)" if is_es else "Opus 5 Pro median (98.0% on 51)", 5.60, "4,0–7,2 $" if is_es else "$4.0–7.2", NEUTRAL),
        ("Opus 5.5 Medium (CursorBench*)" if is_es else "Opus 5.5 Medium (CursorBench*)", 2.91, "2,91 $" if is_es else "$2.91", NEUTRAL),
        ("homelab-llm HARD-51 (83,3 % en 12)" if is_es else "homelab-llm HARD-51 (83.3% on 12)", 0.82, "0,82 $" if is_es else "$0.82", PRIMARY),
    ]
    max_c = 15.2
    for idx, (lbl, val, txt, col) in enumerate(refs):
        y0 = 88 - idx * 14.2
        ax2.text(0, y0 + 3.8, lbl, fontsize=7.9, fontweight="bold" if col == PRIMARY else "normal", color=PRIMARY if col == PRIMARY else INK, va="bottom", ha="left")
        bw = (val / max_c) * 73
        ax2.add_patch(Rectangle((0, y0 - 2.2), bw, 5.0, facecolor=col, edgecolor="none", zorder=3))
        ax2.text(bw + 2.2, y0 + 0.3, txt, fontsize=8.1, fontweight="bold" if col == PRIMARY else "normal", color=PRIMARY if col == PRIMARY else SUBTLE, fontfamily=MONO, va="center", ha="left")

    ax2.add_patch(Rectangle((0, 1.5), 100, 33.0, facecolor=ALERT_TINT, edgecolor="none", zorder=1))
    ax2.add_patch(Rectangle((0, 1.5), 1.8, 33.0, facecolor=ALERT, edgecolor="none", zorder=2))
    ax2.text(
        4.6, 30.2,
        "Por qué este 83,3 % NO prueba offload local puro" if is_es else "Why this 83.3% does NOT prove pure GPU offload",
        fontsize=8.2, fontweight="bold", color=ALERT, va="top", ha="left", zorder=3,
    )
    caveat_lines = (
        [
            "• Precisión por debajo de Opus 5 (98 %) y GLM-5.3F (88 %).",
            "• hl-worker edit limitaba 30 líneas por llamada, no por tarea.",
            "• En 7/12 tareas Opus encadenó edits directos (0,74 $ / 3,2m).",
            "• Prueba la eficiencia del harness CLI, no el offload local.",
            "  (*CursorBench es un benchmark distinto, solo ref. de coste.)",
        ]
        if is_es
        else [
            "• Accuracy sits below Opus 5 (98%) and GLM-5.3F (88%).",
            "• hl-worker edit capped 30 lines/call, not per task.",
            "• On 7/12 tasks Opus chained direct edits ($0.74 / 3.2m).",
            "• Proves CLI harness efficiency, not pure local offload.",
            "  (*CursorBench is a separate benchmark, cost ref. only.)",
        ]
    )
    for i, ln in enumerate(caveat_lines):
        ax2.text(4.6, 24.4 - i * 4.2, ln, fontsize=7.25, color=BODY, va="top", ha="left", zorder=3)

    bg.text(
        0.635, 0.095,
        "Auditar trazas evita sacar titulares engañosos." if is_es else "Auditing traces prevents misleading headlines.",
        fontsize=8.6, fontweight="bold", color=INK, va="center", ha="left",
    )

    save_figure(fig, OUT, f"figure-01-swebench-pro-v2-{lang}")


def make_figure_2_tbench(lang: str = "es") -> None:
    is_es = lang == "es"
    fig, bg = create_canvas(
        width_in=12.6,
        height_in=7.6,
        kicker="FIGURA 2 · TERMINAL-BENCH v4.1.0 FRENTE A TBENCH.AI" if is_es else "FIGURE 2 · TERMINAL-BENCH v4.1.0 VS. TBENCH.AI",
        title=(
            "Techo honesto: 1,33 $/tarea con 70,7 % local, pero 33,3 % all-pass (tope 30m)"
            if is_es
            else "Honest ceiling: $1.33/task with 70.7% local tokens, yet 33.3% all-pass (30m cap)"
        ),
        subtitle=(
            "Corte CPU ≤8 GB (12 tareas, n=1, tope 30 min) frente a envíos oficiales tbench.ai (66 × 5 trials, tope 8 h · no comparables a igual tiempo)"
            if is_es
            else "CPU ≤8 GB slice (12 tasks, n=1, 30m cap) vs. official tbench.ai entries (66 × 5 trials, 8 h cap · unequal time budgets)"
        ),
        legend_items=(
            [
                (PRIMARY, "homelab-llm (IC 95 %: 14–61 %) / PASS"),
                (NEUTRAL, "Envíos tbench.ai / fallo parcial"),
                (ALERT, "Cortada a 30m sin aprobar (3; 1 aprobó al límite)"),
            ]
            if is_es
            else [
                (PRIMARY, "homelab-llm (95% CI: 14–61%) / PASS"),
                (NEUTRAL, "tbench.ai entries / partial fail"),
                (ALERT, "Cut at 30m w/o pass (3; 1 passed at cutoff)"),
            ]
        ),
        source_note=(
            "Fuente: Harbor terminal-bench@v4.1.0 (corte seed=42, 12 tareas, Inkling 73K tok/tarea) frente a tbench.ai. Sin react-lead-form: 111/172 sub-checks (64,5 %)."
            if is_es
            else "Source: Harbor terminal-bench@v4.1.0 (seed=42 slice, 12 tasks, Inkling 73K tok/task) vs. tbench.ai. Excluding react-lead-form: 111/172 sub-checks (64.5%)."
        ),
        footer_right="IA LOCAL · PARTE 3 · DIC. 2026" if is_es else "LOCAL AI · PART 3 · DEC 2026",
    )

    add_section_header(
        bg, x=0.045, y=0.755, w=0.475,
        heading="A. Exactitud all-pass vs. coste por tarea (escala log)" if is_es else "A. All-pass accuracy vs. cost per task (log scale)",
        subheading="Envíos de pago de tbench.ai (8 h) frente a homelab-llm (30 min, IC 95 %)" if is_es else "Paid tbench.ai entries (8 h) vs. homelab-llm (30 min, 95% CI)",
    )

    ax1 = fig.add_axes([0.075, 0.165, 0.445, 0.510], frameon=False)
    ax1.set_xscale("log")
    ax1.set_xlim(0.18, 42.0)
    ax1.set_ylim(5, 73)
    ax1.set_xticks([0.25, 0.5, 1, 2, 5, 10, 20, 30])
    ax1.set_xticklabels(["0,25$", "0,5$", "1$", "2$", "5$", "10$", "20$", "30$"] if is_es else ["$0.25", "$0.5", "$1", "$2", "$5", "$10", "$20", "$30"], fontsize=7.8, color=MUTED, fontfamily=MONO)
    ax1.set_yticks([10, 20, 30, 40, 50, 60, 70])
    ax1.set_yticklabels(["10 %", "20 %", "30 %", "40 %", "50 %", "60 %", "70 %"], fontsize=7.8, color=MUTED, fontfamily=MONO)
    ax1.grid(True, linestyle="-", linewidth=0.5, color=RULE_LIGHT, alpha=0.8)
    ax1.set_axisbelow(True)
    for sp in ax1.spines.values():
        sp.set_visible(False)
    ax1.tick_params(axis="both", which="both", length=0, pad=5)

    official = [
        (14.30, 64.8, "Opus 5.5 (64,8% · 14,3 USD)" if is_es else "Opus 5.5 (64.8% · $14.3)", 0.90, 3.2, "right"),
        (22.22, 61.8, "Sonnet 5.5", 1.0, 2.8, "center"),
        (1.92, 58.2, "GPT-6.1 Sol\n(58,2% · 1,92 USD)" if is_es else "GPT-6.1 Sol\n(58.2% · 1.92 USD)", 1.05, 5.2, "left"),
        (18.92, 57.9, "", 1.0, 0, "left"),
        (18.09, 51.8, "Opus 5", 0.92, -3.5, "right"),
        (4.40, 49.4, "GPT-6 Sol", 1.13, 0.5, "left"),
        (22.02, 44.5, "", 1.0, 0, "left"),
        (8.27, 41.8, "GLM-5.3", 1.0, 2.8, "center"),
        (7.70, 37.3, "", 1.0, 0, "left"),
        (0.36, 35.8, "GLM-5.3-Flash\n(35,8% · 0,36 USD)" if is_es else "GLM-5.3-Flash\n(35.8% · $0.36)", 1.0, 3.8, "left"),
        (14.05, 27.0, "Qwen 3.8 Max", 0.95, 2.6, "right"),
        (19.64, 23.6, "Opus 4.8", 1.0, -4.0, "center"),
        (5.25, 21.5, "", 1.0, 0, "left"),
        (10.88, 20.3, "Grok 4.6", 1.0, -3.8, "center"),
        (1.05, 17.3, "", 1.0, 0, "left"),
        (0.22, 16.4, "GPT-6 Luna", 1.08, -3.8, "left"),
        (29.10, 12.4, "Sonnet 5", 0.92, 2.5, "right"),
        (6.35, 12.4, "", 1.0, 0, "left"),
        (3.82, 11.2, "Gemini 3.7F", 1.0, -3.8, "center"),
    ]

    for c, a, lbl, dxf, dy, ha in official:
        ax1.scatter([c], [a], s=40, color=NEUTRAL, edgecolors="#FFFFFF", linewidths=0.7, zorder=3)
        if lbl:
            ax1.text(c * dxf, a + dy, lbl, fontsize=6.9, color=SUBTLE, ha=ha, va="center", zorder=4)

    # Wilson 95% CI vertical bar for R17 (14% to 61%)
    ax1.plot([1.33, 1.33], [14.0, 61.0], color=PRIMARY, linewidth=1.6, alpha=0.45, zorder=5)
    ax1.plot([1.22, 1.45], [14.0, 14.0], color=PRIMARY, linewidth=1.4, alpha=0.55, zorder=5)
    ax1.plot([1.22, 1.45], [61.0, 61.0], color=PRIMARY, linewidth=1.4, alpha=0.55, zorder=5)

    # Highlight R17 Hybrid
    ax1.scatter([1.33], [33.3], s=115, color=PRIMARY, edgecolors="#FFFFFF", linewidths=1.2, zorder=6)
    ax1.text(
        1.33 * 1.18, 30.8,
        "homelab-llm\n33,3 % · 1,33 $\n(IC 14–61 %)" if is_es else "homelab-llm\n33.3% · $1.33\n(CI 14–61%)",
        fontsize=7.8, fontweight="bold", color=PRIMARY, ha="left", va="top", zorder=7,
    )

    ax1.annotate(
        "",
        xy=(1.44, 35.0),
        xytext=(13.1, 63.3),
        arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=1.0, ls="--", connectionstyle="arc3,rad=0.18"),
        zorder=5,
    )
    ax1.text(
        5.5, 58.2,
        "−90,7 % coste\n(tope 30m vs. 8h)" if is_es else "−90.7% cost\n(30m vs. 8h cap)",
        fontsize=7.1, fontweight="bold", color=PRIMARY, ha="center", va="center",
        bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=1.2), zorder=6,
    )

    bg.text(
        0.045, 0.095,
        "Con n=12 (IC 14–61 %), muestra el patrón de coste y techo, no ranking fino."
        if is_es
        else "At n=12 (CI 14–61%), shows cost/ceiling pattern rather than fine ranking.",
        fontsize=8.3, fontweight="bold", color=INK, va="center", ha="left",
    )

    add_section_header(
        bg, x=0.560, y=0.755, w=0.405,
        heading="B. Sub-checks (278/339 = 82 % · 59,4 % media/t)" if is_es else "B. Sub-checks (278/339 = 82% · 59.4% task avg)",
        subheading="Verde: PASS · Rojo: timeout 30m · Gris: fallo parcial (tok GPU)" if is_es else "Green: PASS · Red: 30m timeout · Gray: partial fail (GPU tok)",
    )

    tb_tasks = [
        ("react-lead-form", "SW", 167, 167, "pass", "149K"),
        ("shadow-relay", "Sec", 9, 9, "pass", "32K"),
        ("interleaved-vigenere", "Sec", 6, 6, "pass_cap", "121K"),
        ("ks-solver-cpp", "Sci", 2, 2, "pass", "154K"),
        ("satb-audio-transcr.", "Media", 34, 40, "fail", "121K"),
        ("layout-config-recr.", "Media", 10, 12, "timeout", "11K"),
        ("cargo-flight-disp.", "Ops", 32, 40, "fail", "8K"),
        ("gsea-proteomics", "Sci", 11, 16, "fail", "27K"),
        ("freecad-impeller", "HW", 1, 2, "fail", "80K"),
        ("pretrain-shard-corr.", "ML", 4, 12, "timeout", "41K"),
        ("sglang-qwen-burst", "ML", 1, 13, "fail", "9K"),
        ("production-planning", "Ops", 1, 20, "timeout", "125K"),
    ]

    ax2 = fig.add_axes([0.705, 0.165, 0.260, 0.510], frameon=False)
    n2 = len(tb_tasks)
    ys2 = np.arange(n2)[::-1]
    ax2.set_xlim(0, 162)
    ax2.set_ylim(-0.65, n2 - 0.35)
    ax2.set_xticks([0, 50, 100])
    ax2.set_xticklabels(["0 %", "50 %", "100 %"], fontsize=7.8, color=MUTED, fontfamily=MONO)
    ax2.set_yticks(ys2)
    ax2.set_yticklabels([f"{t[0]} ({t[1]})" for t in tb_tasks], fontsize=7.8, color=INK)
    ax2.tick_params(axis="both", length=0, pad=5)
    ax2.xaxis.grid(True, linestyle="-", linewidth=0.5, color=RULE_LIGHT, alpha=0.8)
    ax2.set_axisbelow(True)
    for sp in ax2.spines.values():
        sp.set_visible(False)

    for y, (name, cat, p, tot, st, gtok) in zip(ys2, tb_tasks):
        pct = p / tot * 100.0
        col = PRIMARY if st in ("pass", "pass_cap") else (ALERT if st == "timeout" else NEUTRAL)
        ax2.add_patch(Rectangle((0, y - 0.30), max(pct, 2.5), 0.60, facecolor=col, edgecolor="none", zorder=3))
        suffix = " (30m)" if st in ("timeout", "pass_cap") else ""
        tag = f"{p}/{tot} · {gtok}{suffix}"
        t_col = PRIMARY if st in ("pass", "pass_cap") else (ALERT if st == "timeout" else SUBTLE)
        ax2.text(max(pct, 2.5) + 3.0, y, tag, fontsize=7.1, fontweight="bold" if st != "fail" else "normal", color=t_col, fontfamily=MONO, va="center", ha="left", zorder=4)

    bg.text(
        0.560, 0.095,
        "4/12 pasan; 3 cortan a 30m y 5 fallan parcial (de 1/13 a 34/40)."
        if is_es
        else "4/12 pass; 3 cut at 30m and 5 fail partially (from 1/13 to 34/40).",
        fontsize=8.3, fontweight="bold", color=INK, va="center", ha="left",
    )

    save_figure(fig, OUT, f"figure-02-terminal-bench-v41-{lang}")


def make_figure_3_travel_ruter(lang: str = "es") -> None:
    is_es = lang == "es"
    fig, bg = create_canvas(
        width_in=12.6,
        height_in=7.2,
        kicker="FIGURA 3 · BENCHMARK 3: PROYECTO REAL EN PRODUCCIÓN (TRAVEL RUTER)" if is_es else "FIGURE 3 · BENCHMARK 3: PRODUCTION REPOSITORY (TRAVEL RUTER)",
        title=(
            "Travel Ruter (9 incidencias): homelab-llm iguala a Opus con −59 % de coste"
            if is_es
            else "Travel Ruter (9 issues): homelab-llm matches Opus at −59% API cost"
        ),
        subtitle=(
            "Mismas 9 incidencias de desarrollo (1 ejecución/brazo) · DeepSeek limpio roza 9/9 por ~1 USD · Inkling solo sufre 3 timeouts"
            if is_es
            else "Same 9 development issues (1 run/arm) · clean DeepSeek nears 9/9 for ~$1 · solo Inkling hits 3 timeouts"
        ),
        legend_items=(
            [
                (PRIMARY, "homelab-llm (Opus + Inkling CLI)"),
                (NEUTRAL, "Referencias (Opus solo · DeepSeek V4.1F limpio)"),
                (ALERT, "Inkling solo (3 timeouts de 45 min sin commit)"),
            ]
            if is_es
            else [
                (PRIMARY, "homelab-llm (Opus + Inkling CLI)"),
                (NEUTRAL, "References (Opus solo · clean DeepSeek V4.1F)"),
                (ALERT, "Solo Inkling (3 timeouts at 45 min w/o commit)"),
            ]
        ),
        source_note=(
            "Fuente: 9 incidencias de Travel Ruter (rel.: 7.953/7.955 Solo · 7.931/7.931 homelab-llm · 7.895/7.895 Inkling). DeepSeek: 0,66/1,32 USD."
            if is_es
            else "Source: 9 Travel Ruter issues (rel.: 7,953/7,955 Solo · 7,931/7,931 homelab-llm · 7,895/7,895 Inkling). DeepSeek: 0.66/1.32 USD."
        ),
        footer_right="IA LOCAL · PARTE 3 · DIC. 2026" if is_es else "LOCAL AI · PART 3 · DEC 2026",
    )

    arms = [
        "Opus 5.5 solo",
        "homelab-llm (CLI)",
        "DeepSeek V4.1 Flash",
        "Inkling solo (pi)",
    ]

    panels = [
        (
            0.045, 0.285,
            "A. Tests ocultos (de 60)" if is_es else "A. Hidden eval tests (/60)",
            "Y commits limpios sobre 9" if is_es else "And clean commits out of 9",
            [60, 60, 59, 49],
            ["60/60 · 9/9 (2 rel. #2323)", "60/60 · 9/9 (0 rel.)", "59/60 · 8/9 (1 timeout)", "49/60 · 6/9 (3 timeouts)"],
            [NEUTRAL, PRIMARY, NEUTRAL, ALERT],
            106,
        ),
        (
            0.365, 0.280,
            "B. Coste equiv. API (USD)" if is_es else "B. API-equiv. cost (USD)",
            "Menor es mejor (9 incidencias)" if is_es else "Lower is better (9 issues)",
            [15.61, 6.46, 0.99, 0.0],
            ["15,61 $ (1,73/t)" if is_es else "15.61 USD (1.73/t)", "6,46 $ (−59 %)" if is_es else "$6.46 (−59%)", "0,66–1,32 $" if is_es else "$0.66–1.32", "0,00 $ (local)" if is_es else "$0.00 (local)"],
            [NEUTRAL, PRIMARY, NEUTRAL, NEUTRAL],
            26.0,
        ),
        (
            0.680, 0.285,
            "C. Tiempo total (minutos)" if is_es else "C. Total wall time (min)",
            "Menor es mejor (9 incidencias)" if is_es else "Lower is better (9 issues)",
            [40.8, 102.3, 137.1, 213.8],
            ["40,8 min (4,5m/t)" if is_es else "40.8 min (4.5m/t)", "102,3 min (11,4m/t)" if is_es else "102.3 min (11.4m/t)", "137,1 min (15,2m/t)" if is_es else "137.1 min (15.2m/t)", "213,8 min (23,8m/t)" if is_es else "213.8 min (23.8m/t)"],
            [NEUTRAL, PRIMARY, NEUTRAL, ALERT],
            345,
        ),
    ]

    for x0, pw, heading, sub, vals, labels, cols, xmax in panels:
        add_section_header(bg, x=x0, y=0.745, w=pw, heading=heading, subheading=sub)
        ax = fig.add_axes([x0, 0.235, pw, 0.420], frameon=False)
        ax.set_xlim(0, xmax)
        ax.set_ylim(-0.55, 3.85)
        ax.axis("off")
        for idx, (arm, val, lbl, col) in enumerate(zip(arms, vals, labels, cols)):
            y = 3 - idx
            ax.text(0, y + 0.34, arm, fontsize=8.4, fontweight="bold" if col == PRIMARY else "normal", color=PRIMARY if col == PRIMARY else INK, va="bottom", ha="left")
            bw = val if val > 0 else xmax * 0.015
            ax.add_patch(Rectangle((0, y - 0.14), bw, 0.36, facecolor=col, edgecolor="none", zorder=3))
            t_col = PRIMARY if col == PRIMARY else (ALERT if col == ALERT else SUBTLE)
            ax.text(bw + xmax * 0.025, y + 0.04, lbl, fontsize=7.8, fontweight="bold" if col != NEUTRAL else "normal", color=t_col, fontfamily=MONO, va="center", ha="left")

    ax_bot = fig.add_axes([0.045, 0.085, 0.920, 0.125], frameon=False)
    ax_bot.set_xlim(0, 100)
    ax_bot.set_ylim(0, 100)
    ax_bot.axis("off")
    ax_bot.add_patch(Rectangle((0, 0), 100, 100, facecolor=SURFACE_TINT, edgecolor="none", zorder=1))
    ax_bot.add_patch(Rectangle((0, 0), 0.7, 100, facecolor=PRIMARY, edgecolor="none", zorder=2))
    ax_bot.text(
        2.0, 77,
        "Más allá de las 9 principales (depuración difícil y 3 incidencias de reserva held-out):"
        if is_es
        else "Beyond the main 9 (hard debugging and 3 frozen held-out issues):",
        fontsize=8.5, fontweight="bold", color=PRIMARY, va="center", ha="left", zorder=3,
    )
    ax_bot.text(
        2.0, 47,
        "• En #2980 (race condition, resultado parcial 1/2), Opus solo gastó 6,03 USD y 9,8 min (140 turnos) frente a 1,05 USD (−83 %) y 6,9 min (−30 %) en homelab-llm."
        if is_es
        else "• On #2980 (race condition, partial 1/2), Opus solo spent 6.03 USD and 9.8 min (140 turns) vs. 1.05 USD (−83%) and 6.9 min (−30%) on homelab-llm.",
        fontsize=7.8, color=BODY, va="center", ha="left", zorder=3,
    )
    ax_bot.text(
        2.0, 19,
        "• En las 3 held-out congeladas (sin línea base de Opus solo): 7/12 tests ocultos, 1.748/1.748 tests relacionados, 0,59 USD/tarea en 5,3 min/tarea."
        if is_es
        else "• On the 3 frozen held-out issues (no Opus-solo baseline): 7/12 hidden tests, 1,748/1,748 related tests, 0.59 USD/task in 5.3 min/task.",
        fontsize=7.8, color=BODY, va="center", ha="left", zorder=3,
    )

    save_figure(fig, OUT, f"figure-03-travel-ruter-comparison-{lang}")


def make_figure_4_economics(lang: str = "es") -> None:
    is_es = lang == "es"
    fig, bg = create_canvas(
        width_in=12.6,
        height_in=7.4,
        kicker="FIGURA 4 · VEREDICTO ECONÓMICO REAL" if is_es else "FIGURE 4 · REAL ECONOMIC VERDICT",
        title=(
            "Un equipo de 2.500 € no se amortiza en 3 años ni pagando API a volumen completo"
            if is_es
            else "A €2,500 rig does not pay back in 3 years even at full pay-as-you-go API volume"
        ),
        subtitle=(
            "Coste acumulado a 36 meses (hardware + electricidad del sistema) frente a DeepSeek pago por uso, suscripciones con cupo y GPU ya amortizada"
            if is_es
            else "36-month cumulative cost (hardware + system electricity) vs. pay-as-you-go DeepSeek, capped flat-rate plans, and an owned GPU"
        ),
        legend_items=(
            [
                (PRIMARY, "GPU ya en casa (solo local, sin Opus)"),
                (NEUTRAL, "Cloud open-weights (pago por uso y suscripciones)"),
                (ALERT, "Equipo nuevo (2.500 €) + luz del sistema"),
            ]
            if is_es
            else [
                (PRIMARY, "Owned GPU (local only, excl. Opus)"),
                (NEUTRAL, "Cloud open-weights (pay-per-use & plans)"),
                (ALERT, "New rig (€2,500) + system power"),
            ]
        ),
        source_note=(
            "Fuente: tiempo GPU en ledger.sqlite (10 días, 15,11 h); potencia estimada (330–400 W activo, 55–80 W reposo) a 0,18 €/kWh; 1 USD ≈ 0,95 €."
            if is_es
            else "Source: GPU time in ledger.sqlite (10 days, 15.11 h); estimated wattage (330–400 W active, 55–80 W idle) at €0.18/kWh; 1 USD ≈ €0.95."
        ),
        footer_right="IA LOCAL · PARTE 3 · DIC. 2026" if is_es else "LOCAL AI · PART 3 · DEC 2026",
    )

    add_section_header(
        bg, x=0.045, y=0.750, w=0.545,
        heading="A. Coste acumulado a 3 años (EUR)" if is_es else "A. 3-year cumulative cost (EUR)",
        subheading="Mismo volumen pesado en API (~35 €/m) vs. equipo nuevo y planes con tope" if is_es else "Same heavy API volume (~€35/mo) vs. new rig and capped plans",
    )

    ax1 = fig.add_axes([0.095, 0.165, 0.480, 0.505], frameon=False)
    months = np.arange(0, 37)

    rig_new = 2500 + months * 12.0       # €2,500 + ~€9 idle + ~€3 active inference
    ds_payg = months * 36.5              # DeepSeek V4.1F PAYG at exact heavy benchmark volume (~€25-48/mo midpoint)
    nanogpt = months * 11.4              # NanoGPT Pro ($12/mo, 60M/wk cap)
    oc_go = months * 9.5                 # OpenCode Go ($10/mo, model budgets)
    already_owned = months * 3.0         # Marginal active electricity only on already-running PC (local only, no Opus)

    ax1.set_xlim(0, 51)
    ax1.set_ylim(-80, 3200)
    ax1.set_xticks([0, 12, 24, 36])
    ax1.set_xticklabels(["0 m", "12 m", "24 m", "36 m"], fontsize=8.0, color=MUTED, fontfamily=MONO)
    ax1.set_yticks([0, 500, 1000, 1500, 2000, 2500, 3000])
    ax1.set_yticklabels(["0 €", "500 €", "1.000 €", "1.500 €", "2.000 €", "2.500 €", "3.000 €"] if is_es else ["€0", "€500", "€1,000", "€1,500", "€2,000", "€2,500", "€3,000"], fontsize=8.0, color=MUTED, fontfamily=MONO)
    ax1.grid(True, axis="y", linestyle="-", linewidth=0.5, color=RULE_LIGHT, alpha=0.8)
    ax1.set_axisbelow(True)
    for sp in ax1.spines.values():
        sp.set_visible(False)
    ax1.tick_params(axis="both", length=0, pad=5)

    ax1.plot(months, rig_new, color=ALERT, linewidth=2.4, zorder=5)
    ax1.plot(months, ds_payg, color=NEUTRAL, linewidth=2.0, linestyle="--", zorder=4)
    ax1.plot(months, nanogpt, color=NEUTRAL, linewidth=1.7, zorder=4)
    ax1.plot(months, oc_go, color="#8B847B", linewidth=1.5, linestyle=":", zorder=4)
    ax1.plot(months, already_owned, color=PRIMARY, linewidth=2.4, zorder=6)

    end_pts = [
        (rig_new[-1], "Equipo nuevo + luz\n~2.932 €" if is_es else "New rig + power\n~€2,932", ALERT, 0),
        (ds_payg[-1], "DeepSeek pago por uso\n~1.314 € (mismo volumen)" if is_es else "DeepSeek PAYG\n~€1,314 (same volume)", SUBTLE, 0),
        (nanogpt[-1], "NanoGPT Pro · ~410 €*" if is_es else "NanoGPT Pro · ~€410*", SUBTLE, 130),
        (oc_go[-1], "OpenCode Go · ~342 €*" if is_es else "OpenCode Go · ~€342*", SUBTLE, -25),
        (already_owned[-1], "GPU ya en casa (sin Opus)\n~108 € (solo luz activa)" if is_es else "Owned GPU (excl. Opus)\n~€108 (active power only)", PRIMARY, -40),
    ]
    for yv, lbl, col, dy in end_pts:
        ax1.scatter([36], [yv], s=32, color=col, zorder=7)
        ax1.text(37.3, yv + dy, lbl, fontsize=7.4, fontweight="bold" if col in (PRIMARY, ALERT) else "normal", color=col, va="center", ha="left")

    # Small note inside Panel A clarifying Opus + caps
    ax1.text(
        1.2, 1980,
        "Nota: homelab-llm añade 0,72–1,33 USD/tarea de Opus arriba\n(72–133 USD/m en 100 tareas). *Planes sujetos a cupo."
        if is_es
        else "Note: homelab-llm adds 0.72–1.33 USD/task for Opus on top\n(72–133 USD/mo at 100 tasks). *Plans have usage caps.",
        fontsize=7.0, color=MUTED, va="top", ha="left",
        bbox=dict(facecolor=SURFACE_TINT, edgecolor="none", pad=3.5), zorder=6,
    )

    bg.text(
        0.045, 0.095,
        "Incluso a volumen pesado de pago por uso, 2.500 € tardan 4–8 años en amortizarse."
        if is_es
        else "Even at heavy pay-as-you-go volume, €2,500 takes 4–8 years to pay back.",
        fontsize=8.3, fontweight="bold", color=INK, va="center", ha="left",
    )

    add_section_header(
        bg, x=0.630, y=0.750, w=0.335,
        heading="B. Electricidad estimada (tiempo real GPU)" if is_es else "B. Estimated power (measured GPU time)",
        subheading="10 días en ledger.sqlite (15,11 h activas = 6 % del tiempo)" if is_es else "10 days in ledger.sqlite (15.11 h active = 6% duty cycle)",
    )

    ax2 = fig.add_axes([0.630, 0.165, 0.335, 0.505], frameon=False)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 100)
    ax2.axis("off")

    ax2.add_patch(Rectangle((0, 56), 100, 42, facecolor=SURFACE_TINT, edgecolor="none", zorder=1))
    ax2.add_patch(Rectangle((0, 56), 1.8, 42, facecolor=PRIMARY, edgecolor="none", zorder=2))
    ax2.text(4.8, 93, "Inferencia activa (10 días · tiempo medido)" if is_es else "Active inference (10 days · measured time)", fontsize=8.3, fontweight="bold", color=PRIMARY, va="top", ha="left", zorder=3)
    active_rows = (
        [
            ("Peticiones RTX 4080", "8.346"),
            ("Tokens entrada / salida", "294,5M / 4,49M"),
            ("Tiempo GPU activa (6 %)", "15,11 h"),
            ("Potencia est. (330–400 W)", "~5,0–6,0 kWh"),
            ("Coste est. (0,18 €/kWh)", "~0,90–1,10 €"),
        ]
        if is_es
        else [
            ("RTX 4080 requests", "8,346"),
            ("Input / output tokens", "294.5M / 4.49M"),
            ("Active GPU time (6%)", "15.11 h"),
            ("Est. draw (330–400 W)", "~5.0–6.0 kWh"),
            ("Est. cost (€0.18/kWh)", "~€0.90–1.10"),
        ]
    )
    for idx, (k, v) in enumerate(active_rows):
        yy = 84.5 - idx * 6.0
        ax2.text(4.8, yy, k, fontsize=7.6, color=BODY, va="center", ha="left", zorder=3)
        ax2.text(96.5, yy, v, fontsize=7.8, fontweight="bold" if idx == 4 else "normal", color=PRIMARY if idx == 4 else INK, fontfamily=MONO, va="center", ha="right", zorder=3)

    ax2.add_patch(Rectangle((0, 4), 100, 46, facecolor=ALERT_TINT, edgecolor="none", zorder=1))
    ax2.add_patch(Rectangle((0, 4), 1.8, 46, facecolor=ALERT, edgecolor="none", zorder=2))
    ax2.text(4.8, 45, "El coste del sistema completo en reposo" if is_es else "Whole-system 24/7 idle cost", fontsize=8.3, fontweight="bold", color=ALERT, va="top", ha="left", zorder=3)
    idle_lines = (
        [
            "• En esos mismos 10 días, el reposo (~225 h × 55–80 W)",
            "  consumió ~12–18 kWh (~2,2–3,2 €), más que la GPU.",
            "• Encendido 24/7: ~40–58 kWh/mes (~7–11 €/mes),",
            "  casi lo mismo que una suscripción entera de 10 USD.",
            "• Solo tiene sentido si el equipo ya estaba encendido",
            "  o se arranca únicamente bajo demanda.",
        ]
        if is_es
        else [
            "• Over those same 10 days, idle (~225 h × 55–80 W)",
            "  drew ~12–18 kWh (~€2.2–3.2), more than the GPU.",
            "• Running 24/7: ~40–58 kWh/mo (~€7–11/mo), almost",
            "  the same as an entire 10 USD/mo subscription.",
            "• Only makes sense if the machine was already on",
            "  or is powered up strictly on demand.",
        ]
    )
    for idx, ln in enumerate(idle_lines):
        ax2.text(4.8, 37.5 - idx * 5.2, ln, fontsize=7.3, color=BODY, va="top", ha="left", zorder=3)

    bg.text(
        0.630, 0.095,
        "La inferencia cuesta céntimos; hardware, idle y Opus pesan más."
        if is_es
        else "Inference costs pennies; hardware, idle, and Opus dominate.",
        fontsize=8.3, fontweight="bold", color=INK, va="center", ha="left",
    )

    save_figure(fig, OUT, f"figure-04-economics-local-vs-subscriptions-{lang}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["es", "en", "both"], default="es")
    args = parser.parse_args()
    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    for lg in langs:
        make_figure_1_swebench(lg)
        make_figure_2_tbench(lg)
        make_figure_3_travel_ruter(lg)
        make_figure_4_economics(lg)
    print(f"Generated Part 3 Style A figures for: {', '.join(langs)}")


if __name__ == "__main__":
    main()
