#!/usr/bin/env python3
"""Generate Style A (restrained 2-accent + neutral) SVG & PNG figures for Part 1."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[2] / "local-ai-hybrid-study"
sys.path.insert(0, str(STUDY_DIR))

from matplotlib.patches import FancyBboxPatch, Rectangle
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
    PRIMARY_SOFT,
    RULE_FAINT,
    RULE_LIGHT,
    SUBTLE,
    SURFACE_TINT,
    add_section_header,
    create_canvas,
    save_figure,
)

OUT = Path(__file__).parent / "images"


def bar(ax, x0, yc, w, h, color, radius=0.05):
    if w <= 0:
        return
    p = FancyBboxPatch(
        (x0, yc - h / 2), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={radius}",
        facecolor=color, edgecolor="none", zorder=3,
    )
    ax.add_patch(p)


def make_figure_1_hardware(lang: str = "es") -> None:
    is_es = lang == "es"
    fig, bg = create_canvas(
        width_in=12.6,
        height_in=7.5,
        kicker="FIGURA 1 · PANORAMA DE HARDWARE LOCAL" if is_es else "FIGURE 1 · LOCAL HARDWARE LANDSCAPE",
        title=(
            "Capacidad de memoria no equivale a velocidad de generación"
            if is_es
            else "Memory capacity does not equal token generation speed"
        ),
        subtitle=(
            "Ancho de banda en hardware doméstico y estaciones unificadas (dic. 2026) frente a la huella real de modelos abiertos"
            if is_es
            else "Memory bandwidth across consumer GPUs and unified workstations (Dec 2026) versus open-weight model footprints"
        ),
        legend_items=(
            [
                (PRIMARY, "Equipo / configuración elegida"),
                (NEUTRAL, "Otras referencias de mercado"),
                (ALERT, "Cuello de botella / fuera de escala doméstica"),
            ]
            if is_es
            else [
                (PRIMARY, "Chosen setup / this study"),
                (NEUTRAL, "Other market references"),
                (ALERT, "Bandwidth bottleneck / off consumer scale"),
            ]
        ),
        source_note=(
            "Fuentes: especificaciones oficiales NVIDIA, AMD, Intel, Apple y Amazon-FMR/Ergo (dic. 2026); VRAM medida en RTX 4080 con InklingEngine v0.3.0."
            if is_es
            else "Sources: official NVIDIA, AMD, Intel, Apple, and Amazon-FMR/Ergo specs (Dec 2026); VRAM measured on RTX 4080 with InklingEngine v0.3.0."
        ),
        footer_right="IA LOCAL · PARTE 1 · DIC. 2026" if is_es else "LOCAL AI · PART 1 · DEC 2026",
    )

    add_section_header(
        bg, x=0.035, y=0.760, w=0.515,
        heading="A. Ancho de banda de memoria (GB/s)" if is_es else "A. Memory bandwidth (GB/s)",
        subheading="Límite físico que gobierna los tokens/s en generación" if is_es else "Physical ceiling governing single-stream decode speed",
    )

    hw_rows = [
        ("RTX 5090 · 32 GB GDDR7", 1792, NEUTRAL, "4.600–5.500 €+ en calle" if is_es else "5K–6.5K USD street"),
        ("RTX 4080 · 16 GB GDDR6X (equipo de pruebas)" if is_es else "RTX 4080 · 16 GB GDDR6X (test rig)", 717, PRIMARY, "716,8 GB/s GDDR6X" if is_es else "716.8 GB/s GDDR6X"),
        ("Radeon AI PRO R9700 · 32 GB", 640, NEUTRAL, "ROCm 7.2"),
        ("Apple M5 Max · hasta 128 GB" if is_es else "Apple M5 Max · up to 128 GB", 614, NEUTRAL, "MLX + Neural Accel."),
        ("Intel Arc Pro B60 · 24 GB", 456, NEUTRAL, "Ecosistema aún verde" if is_es else "Maturing software"),
        ("NVIDIA DGX Spark · 128 GB unif." if is_es else "NVIDIA DGX Spark · 128 GB unified", 273, ALERT, "Bus LPDDR5x 256-bit" if is_es else "256-bit LPDDR5x bus"),
        ("AMD Ryzen AI Max+ 395 · 128 GB", 256, ALERT, "~215 GB/s sostenidos" if is_es else "~215 GB/s sustained"),
    ]

    ax1 = fig.add_axes([0.035, 0.145, 0.515, 0.538], frameon=False)
    ax1.set_xlim(0, 2220)
    ax1.set_ylim(-0.45, len(hw_rows) - 0.15)
    ax1.invert_yaxis()
    ax1.axis("off")

    for gx in (500, 1000, 1500):
        ax1.plot([gx, gx], [-0.25, len(hw_rows) - 0.35], color=RULE_FAINT, linewidth=0.8, linestyle=":", zorder=1)
        ax1.text(gx, len(hw_rows) - 0.18, f"{gx:,}".replace(",", ".") if is_es else f"{gx:,}", fontsize=7.6, color=SUBTLE, fontfamily=MONO, ha="center", va="top")

    for i, (label, bw, col, note) in enumerate(hw_rows):
        y = i
        is_test = col == PRIMARY
        ax1.text(0, y - 0.22, label, fontsize=9.1, fontweight="bold" if is_test else "normal", color=PRIMARY if is_test else INK, va="bottom", ha="left")
        ax1.text(2200, y - 0.22, note, fontsize=7.9, color=ALERT if col == ALERT else SUBTLE, va="bottom", ha="right")
        bar(ax1, 0, y + 0.14, bw, 0.28, col, radius=0.04)
        val_str = f"{bw:,} GB/s".replace(",", ".") if is_es else f"{bw:,} GB/s"
        ax1.text(
            bw + 32, y + 0.14, val_str,
            fontsize=8.7, fontweight="bold" if col != NEUTRAL else "normal",
            color=col if col != NEUTRAL else BODY,
            fontfamily=MONO, va="center", ha="left",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=1.0), zorder=4,
        )

    bg.text(
        0.035, 0.102,
        "Una RTX 4080 de 2022 supera en más de 2,6× el ancho de banda de DGX Spark y Strix Halo."
        if is_es
        else "A 2022 RTX 4080 delivers >2.6x the memory bandwidth of DGX Spark and Strix Halo.",
        fontsize=9.1, fontweight="bold", color=PRIMARY, va="center", ha="left",
    )

    add_section_header(
        bg, x=0.585, y=0.760, w=0.380,
        heading="B. Pesos abiertos frente a huella en VRAM" if is_es else "B. Open weights vs. VRAM footprint",
        subheading="Memoria necesaria para los pesos (sin caché KV)" if is_es else "Memory needed for weights alone (excluding KV cache)",
    )

    ax2 = fig.add_axes([0.585, 0.145, 0.380, 0.538], frameon=False)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(-0.4, 4.95)
    ax2.invert_yaxis()
    ax2.axis("off")

    ax2.add_patch(Rectangle((0, -0.30), 100, 1.38, facecolor=ALERT_TINT, edgecolor="none", zorder=1))
    ax2.add_patch(Rectangle((0, -0.30), 1.4, 1.38, facecolor=ALERT, edgecolor="none", zorder=2))
    ax2.text(
        4.2, -0.05,
        "Amazon Ergo (1,1T MoE · 55B activos · dic. 2026)" if is_es else "Amazon Ergo (1.1T MoE · 55B active · Dec 2026)",
        fontsize=8.8, fontweight="bold", color=ALERT, va="top", ha="left", zorder=3,
    )
    ax2.text(
        4.2, 0.30,
        "BF16: 2,22 TB · MXFP8: 1,17 TB · MXFP4 (4-bit): 626–658 GB" if is_es
        else "BF16: 2.22 TB · MXFP8: 1.17 TB · MXFP4 (4-bit): 626–658 GB",
        fontsize=7.8, color=BODY, va="top", ha="left", zorder=3,
    )
    bar(ax2, 4.2, 0.76, 92, 0.25, ALERT, radius=0.04)
    ax2.text(
        50, 0.76,
        "~40× una GPU de 16 GiB (fuera de escala doméstica)" if is_es else "~40× a 16 GiB GPU (off consumer scale)",
        fontsize=7.7, fontweight="bold", color="#FFFFFF", va="center", ha="center", zorder=4,
    )

    ax2.text(
        0, 1.46,
        "ESCALA DOMÉSTICA (0 – 32 GiB DE VRAM)" if is_es else "CONSUMER SCALE (0 – 32 GiB VRAM)",
        fontsize=8.0, fontweight="bold", color=MUTED, va="center", ha="left",
    )
    bar_max = 64.0
    x16 = (16.0 / 32.0) * bar_max
    ax2.plot([x16, x16], [1.74, 4.55], color=SUBTLE, linestyle="--", linewidth=1.0, alpha=0.80, zorder=2)
    ax2.text(x16, 4.70, "Límite 16 GiB" if is_es else "16 GiB limit", fontsize=7.9, fontweight="bold", color=SUBTLE, ha="center", va="top")

    models_32 = [
        ("Inkling 2 Mini nativo (NVFP4/MXFP8)" if is_es else "Inkling 2 Mini native (NVFP4/MXFP8)", 21.0, NEUTRAL, "21 GB · rec. 32 GB" if is_es else "21 GB · 32 GB rec."),
        ("Inkling 2 Mini UD-Q4_K_XL (Unsloth)", 18.0, ALERT, "18 GB · derrama a RAM" if is_es else "18 GB · spills to RAM"),
        ("Inkling 2 Mini UD-Q3_K_XL + LoRA", 13.0, PRIMARY, "13,0 + 2,2 KV = 15,2" if is_es else "13.0 + 2.2 KV = 15.2"),
    ]
    for idx, (mlbl, gb, col, note) in enumerate(models_32):
        y = 2.18 + idx * 0.90
        ax2.text(
            0, y - 0.24, mlbl,
            fontsize=8.6, fontweight="bold" if col == PRIMARY else "normal",
            color=PRIMARY if col == PRIMARY else INK, va="bottom", ha="left",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=0.8), zorder=4,
        )
        bw = (gb / 32.0) * bar_max
        bar(ax2, 0, y + 0.08, bw, 0.27, col, radius=0.04)
        if idx == 2:
            kv_w = (2.2 / 32.0) * bar_max
            bar(ax2, bw + 0.5, y + 0.08, kv_w, 0.27, PRIMARY_SOFT, radius=0.03)
        end_x = (bw + (2.2 / 32.0) * bar_max + 2.5) if idx == 2 else (bw + 2.2)
        ax2.text(
            end_x, y + 0.08, note,
            fontsize=7.9, fontweight="bold" if col == PRIMARY else "normal",
            color=col if col != NEUTRAL else MUTED, fontfamily=MONO, va="center", ha="left",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=0.8), zorder=4,
        )

    bg.text(
        0.585, 0.102,
        "626 GB exigen >10.000 €: pesos abiertos no implica IA local."
        if is_es
        else "626 GB demands >€10k: open weights does not mean local AI.",
        fontsize=9.1, fontweight="bold", color=ALERT, va="center", ha="left",
    )

    save_figure(fig, OUT, f"figure-01-hardware-landscape-{lang}")


def make_figure_2_engines(lang: str = "es") -> None:
    is_es = lang == "es"
    fig, bg = create_canvas(
        width_in=12.6,
        height_in=7.5,
        kicker="FIGURA 2 · MOTORES DE INFERENCIA SOBRE RTX 4080 (16 GiB)" if is_es else "FIGURE 2 · INFERENCE ENGINES ON RTX 4080 (16 GiB)",
        title=(
            "Motor a medida + 100 % VRAM: de 33,5 a 124,2 t/s (1,5× puro por motor)"
            if is_es
            else "Custom engine + 100% VRAM: 33.5 to 124.2 t/s (1.5× pure engine gain)"
        ),
        subtitle=(
            "Inkling 2 Mini en prompt real (10,8–12,1K tokens, Timeline.tsx, temp. 1,0) · línea discontinua: objetivo 70 t/s"
            if is_es
            else "Inkling 2 Mini on a real repo prompt (10.8–12.1K tokens, Timeline.tsx, temp 1.0) · dashed line: 70 t/s target"
        ),
        legend_items=(
            [
                (PRIMARY, "Motor elegido (100 % GPU, UD-IQ3_XXS)"),
                (NEUTRAL, "Alternativa funcional o base inicial"),
                (ALERT, "Cuelgue o colapso en contexto largo"),
            ]
            if is_es
            else [
                (PRIMARY, "Chosen engine (100% GPU, UD-IQ3_XXS)"),
                (NEUTRAL, "Working alternative or baseline"),
                (ALERT, "Long-context hang or collapse"),
            ]
        ),
        source_note=(
            "Referencia en la misma RTX 4080: Ornith 1.5 35B-A3B afinado en llama.cpp: 92,0 t/s decode y 2.851 t/s prefill. Tintero y Atomic no arrancaron en CUDA."
            if is_es
            else "Same-GPU reference: tuned Ornith 1.5 35B-A3B on llama.cpp: 92.0 t/s decode and 2,851 t/s prefill. Tintero & Atomic could not run on CUDA."
        ),
        footer_right="IA LOCAL · PARTE 1 · DIC. 2026" if is_es else "LOCAL AI · PART 1 · DEC 2026",
    )

    rows = [
        ("InklingEngine v0.3.0 · UD-IQ3_XXS (128K)", 124.2, 4749, PRIMARY, "100 % GPU · ganador · 97,3 t/s a 122K" if is_es else "100% GPU · winner · 97.3 t/s at 122K", None),
        ("Unsloth llama.cpp b12649 · UD-IQ3_XXS", 83.5, 2200, NEUTRAL, "100 % GPU · misma cuantización (−1,5× vs ganador)" if is_es else "100% GPU · same quant (−1.5× vs winner)", None),
        ("maya-ik2 · Q4_K_XL (RAM anclada)" if is_es else "maya-ik2 · Q4_K_XL (pinned RAM)", 74.3, 1740, NEUTRAL, "Mejor Q4 · caché VRAM · 52,2 t/s a 123K" if is_es else "Best Q4 · VRAM cache · 52.2 t/s at 123K", None),
        ("InklingEngine v0.3.0 · Q4_K_XL (offload)", 65.0, 3337, ALERT, "Se colgó >17 min en prompt de 95,6K" if is_es else "Hung >17 min on 95.6K prompt", None),
        ("llama.cpp b12649 · Q4 (--moe-cache 9,8 GB)" if is_es else "llama.cpp b12649 · Q4 (--moe-cache 9.8 GB)", 63.0, 545, NEUTRAL, "Sin colapso en largo · prefill 300–790 t/s" if is_es else "No long-prompt collapse · prefill 300–790 t/s", "300–790"),
        ("Unsloth llama.cpp b12649 · Q4 (-ot)", 54.7, 1010, ALERT, "Colapsó a 1,06 t/s en prompt de 95,6K" if is_es else "Collapsed to 1.06 t/s at 95.6K", None),
        ("Strata v0.2.19 + parche 219 líneas (SQ-15)" if is_es else "Strata v0.2.19 + 219L patch (SQ-15)", 46.3, 2150, NEUTRAL, "DMA a GPU · versión stock hacía OOM >24K" if is_es else "GPU DMA · stock OOM >24K", None),
        ("Unsloth llama.cpp b12588 · Q4 (--fit)", 33.5, 575, NEUTRAL, "Punto de partida inicial (expertos en RAM)" if is_es else "Initial baseline (experts spilled to RAM)", None),
    ]

    ax = fig.add_axes([0.035, 0.130, 0.930, 0.625], frameon=False)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.65, len(rows) - 0.05)
    ax.invert_yaxis()
    ax.axis("off")

    dec_x0, dec_w = 40.5, 24.5
    pre_x0, pre_w = 71.5, 22.0

    ax.text(0.0, -0.45, "MOTOR Y CONFIGURACIÓN" if is_es else "ENGINE & CONFIGURATION", fontsize=8.4, fontweight="bold", color=MUTED, va="center", ha="left")
    ax.text(dec_x0, -0.45, "GENERACIÓN / DECODE (TOK/S)" if is_es else "DECODE (TOK/S)", fontsize=8.4, fontweight="bold", color=INK, va="center", ha="left")
    ax.text(pre_x0, -0.45, "LECTURA / PREFILL (TOK/S)" if is_es else "PREFILL (TOK/S)", fontsize=8.4, fontweight="bold", color=INK, va="center", ha="left")
    ax.plot([0.0, 100.0], [-0.24, -0.24], color=RULE_LIGHT, linewidth=1.0)

    for tick in (50, 100):
        gx = dec_x0 + (tick / 140.0) * dec_w
        ax.plot([gx, gx], [-0.20, len(rows) - 0.35], color=RULE_FAINT, linewidth=0.8, linestyle=":", zorder=1)
    for tick in (2000, 4000):
        gx = pre_x0 + (tick / 5000.0) * pre_w
        ax.plot([gx, gx], [-0.20, len(rows) - 0.35], color=RULE_FAINT, linewidth=0.8, linestyle=":", zorder=1)

    x70 = dec_x0 + (70.0 / 140.0) * dec_w
    ax.plot([x70, x70], [-0.20, len(rows) - 0.32], color=SUBTLE, linestyle="--", linewidth=1.0, alpha=0.85, zorder=2)
    ax.text(x70, len(rows) - 0.14, "70 t/s objetivo" if is_es else "70 t/s target", fontsize=8.0, fontweight="bold", color=SUBTLE, ha="center", va="top")

    for i, (lbl, tg, pp, col, note, pp_override) in enumerate(rows):
        y = i + 0.16
        if i > 0:
            ax.plot([0.0, 100.0], [y - 0.48, y - 0.48], color=RULE_FAINT, linewidth=0.7, zorder=0)

        ax.text(0.0, y - 0.08, lbl, fontsize=9.1, fontweight="bold" if col == PRIMARY else "normal", color=PRIMARY if col == PRIMARY else INK, va="center", ha="left")
        ax.text(0.0, y + 0.21, note, fontsize=7.9, color=ALERT if col == ALERT else SUBTLE, va="center", ha="left")

        bw_tg = (tg / 140.0) * dec_w
        bar(ax, dec_x0, y, bw_tg, 0.34, col, radius=0.04)
        tg_str = f"{tg:.1f}".replace(".", ",") if is_es else f"{tg:.1f}"
        ax.text(
            dec_x0 + bw_tg + 0.85, y, tg_str,
            fontsize=8.9, fontweight="bold" if col == PRIMARY else "normal",
            color=PRIMARY if col == PRIMARY else (ALERT if col == ALERT else BODY),
            fontfamily=MONO, va="center", ha="left",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=0.8), zorder=4,
        )

        bw_pp = (pp / 5000.0) * pre_w
        bar(ax, pre_x0, y, bw_pp, 0.34, col, radius=0.04)
        pp_str = pp_override if pp_override else (f"{pp:,}".replace(",", ".") if is_es else f"{pp:,}")
        ax.text(
            pre_x0 + bw_pp + 0.85, y, pp_str,
            fontsize=8.9, fontweight="bold" if col == PRIMARY else "normal",
            color=PRIMARY if col == PRIMARY else (ALERT if col == ALERT else BODY),
            fontfamily=MONO, va="center", ha="left",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=0.8), zorder=4,
        )

    bg.text(
        0.035, 0.092,
        "A igual UD-IQ3_XXS en GPU, InklingEngine supera a llama.cpp en ~1,5× decode y ~2,2× prefill."
        if is_es
        else "At identical UD-IQ3_XXS in VRAM, InklingEngine beats llama.cpp by ~1.5× decode and ~2.2× prefill.",
        fontsize=9.1, fontweight="bold", color=PRIMARY, va="center", ha="left",
    )

    save_figure(fig, OUT, f"figure-02-engines-speed-{lang}")


def make_figure_3_parallel_vram(lang: str = "es") -> None:
    is_es = lang == "es"
    fig, bg = create_canvas(
        width_in=12.6,
        height_in=7.1,
        kicker="FIGURA 3 · PARALELISMO Y PRESUPUESTO DE VRAM" if is_es else "FIGURE 3 · PARALLELISM & VRAM BUDGET",
        title=(
            "Un solo carril a 60K vence al paralelismo y evita el frenazo de los 64K"
            if is_es
            else "Single-stream 60K beats parallelism and avoids the 64K slowdown"
        ),
        subtitle=(
            "En banco sintético GPU, 3 en serie (calculado 3×N=1) es 2,2× más rápido que InklingEngine N=3 y 1,4× que llama.cpp; 60K evita spill a CPU"
            if is_es
            else "In GPU-bound bench, 3 serial (3×N=1 est.) beats InklingEngine N=3 by 2.2× and llama.cpp by 1.4×; 60K avoids CPU spill"
        ),
        legend_items=(
            [
                (PRIMARY, "Configuración final elegida"),
                (NEUTRAL, "Alternativa probada"),
                (ALERT, "Degradación / derrame a CPU"),
            ]
            if is_es
            else [
                (PRIMARY, "Final chosen configuration"),
                (NEUTRAL, "Tested alternative"),
                (ALERT, "Degradation / CPU spill"),
            ]
        ),
        source_note=(
            "Fuente: pruebas propias de concurrencia (30 nov. 2026) y medición de VRAM con 64K sin protección frente a 60K con --offload off."
            if is_es
            else "Source: in-house concurrency benchmarks (30 Nov 2026) and VRAM profiling at unprotected 64K vs. 60K with --offload off."
        ),
        footer_right="IA LOCAL · PARTE 1 · DIC. 2026" if is_es else "LOCAL AI · PART 1 · DEC 2026",
    )

    add_section_header(
        bg, x=0.035, y=0.752, w=0.440,
        heading="A. 3 agentes en serie frente a en paralelo" if is_es else "A. 3 agents serial vs. parallel",
        subheading="Tiempo total (menor es mejor) · 20K iniciales + 4 turnos cada uno" if is_es else "Wall time (lower is better) · 20K prompt + 4 turns each",
    )

    par_rows = [
        ("InklingEngine · 3 en serie (3×N=1 est.)" if is_es else "InklingEngine · 3 serial (3×N=1 est.)", 54.6, PRIMARY, "2 s/turno · caché KV caliente" if is_es else "2 s/turn · hot KV cache"),
        ("llama.cpp --parallel 3 · 3 a la vez" if is_es else "llama.cpp --parallel 3 · 3 at once", 77.8, NEUTRAL, "7–14 s/turno · 3 slots divididos" if is_es else "7–14 s/turn · 3 split slots"),
        ("llama.cpp · 3 en serie (3×N=1 est.)" if is_es else "llama.cpp · 3 serial (3×N=1 est.)", 105.9, NEUTRAL, "3,5 s/turno · motor base 2× más lento" if is_es else "3.5 s/turn · 2× slower base"),
        ("InklingEngine · 3 a la vez (N=3)" if is_es else "InklingEngine · 3 at once (N=3)", 119.6, ALERT, "23 s/turno · re-prefill al alternar" if is_es else "23 s/turn · cache thrash"),
    ]

    ax1 = fig.add_axes([0.035, 0.160, 0.440, 0.498], frameon=False)
    ax1.set_xlim(0, 148)
    ax1.set_ylim(-0.4, len(par_rows) - 0.15)
    ax1.invert_yaxis()
    ax1.axis("off")

    for gx in (40, 80, 120):
        ax1.plot([gx, gx], [-0.20, len(par_rows) - 0.35], color=RULE_FAINT, linewidth=0.8, linestyle=":", zorder=1)
        ax1.text(gx, len(par_rows) - 0.15, f"{gx} s", fontsize=7.6, color=SUBTLE, fontfamily=MONO, ha="center", va="top")

    for i, (lbl, sec, col, note) in enumerate(par_rows):
        y = i
        ax1.text(0, y - 0.24, lbl, fontsize=9.1, fontweight="bold" if col == PRIMARY else "normal", color=PRIMARY if col == PRIMARY else INK, va="bottom", ha="left")
        ax1.text(146, y - 0.24, note, fontsize=7.9, color=ALERT if col == ALERT else SUBTLE, va="bottom", ha="right")
        bar(ax1, 0, y + 0.14, sec, 0.29, col, radius=0.05)
        sec_str = f"{sec:.1f} s".replace(".", ",") if is_es else f"{sec:.1f} s"
        ax1.text(
            sec + 2.8, y + 0.14, sec_str,
            fontsize=9.0, fontweight="bold" if col != NEUTRAL else "normal",
            color=col if col != NEUTRAL else BODY, fontfamily=MONO, va="center", ha="left",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=0.8), zorder=4,
        )

    bg.text(
        0.035, 0.105,
        "3 en serie (54,6 s) superan a cualquier opción en paralelo."
        if is_es
        else "3 in series (54.6 s) beat every parallel mode.",
        fontsize=9.1, fontweight="bold", color=PRIMARY, va="center", ha="left",
    )

    add_section_header(
        bg, x=0.515, y=0.752, w=0.450,
        heading="B. La trampa de 64K frente a 60K (--offload off)" if is_es else "B. The 64K trap vs. 60K (--offload off)",
        subheading="Inkling 2 Mini UD-Q3_K_XL + LoRA pi-adapted (13,0 GiB en disco)" if is_es else "Inkling 2 Mini UD-Q3_K_XL + pi-adapted LoRA (13.0 GiB on disk)",
    )

    ax2 = fig.add_axes([0.515, 0.160, 0.450, 0.498], frameon=False)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 100)
    ax2.axis("off")

    ax2.text(0, 93, "Contexto 64K (65.536) sin --offload off · prueba invalidada" if is_es else "64K context (65,536) without --offload off · invalidated run", fontsize=9.0, fontweight="bold", color=ALERT, va="center", ha="left")
    bar(ax2, 0, 79, 76, 13, NEUTRAL, radius=0.9)
    bar(ax2, 76.5, 79, 15.5, 13, SURFACE_TINT, radius=0.6)
    bar(ax2, 92.5, 79, 7.5, 13, ALERT, radius=0.9)
    ax2.text(38, 79, "23/24 capas en VRAM" if is_es else "23/24 layers in VRAM", fontsize=8.4, fontweight="bold", color="#FFFFFF", va="center", ha="center", zorder=4)
    ax2.text(84.2, 79, "KV", fontsize=8.0, fontweight="bold", color=INK, va="center", ha="center", zorder=4)
    ax2.text(96.2, 79, "CPU", fontsize=7.2, fontweight="bold", color="#FFFFFF", va="center", ha="center", zorder=4)
    ax2.text(0, 66.5, "Capa 5 (solo 0,5 GiB) se vuelca a RAM CPU → 5× más lento con CI/tests" if is_es else "Layer 5 (only 0.5 GiB) spills to CPU RAM → 5× slower during CI/tests", fontsize=8.2, color=ALERT, va="center", ha="left")

    ax2.text(0, 50, "Contexto 60K (61.440) con --offload off · configuración final" if is_es else "60K context (61,440) with --offload off · final config", fontsize=9.0, fontweight="bold", color=PRIMARY, va="center", ha="left")
    bar(ax2, 0, 36, 80, 13, PRIMARY, radius=0.9)
    bar(ax2, 80.5, 36, 14.5, 13, PRIMARY_SOFT, radius=0.6)
    ax2.text(40, 36, "24/24 capas en VRAM (13,0 GiB)" if is_es else "24/24 layers in VRAM (13.0 GiB)", fontsize=8.4, fontweight="bold", color="#FFFFFF", va="center", ha="center", zorder=4)
    ax2.text(87.7, 36, "KV q6", fontsize=8.0, fontweight="bold", color=INK, va="center", ha="center", zorder=4)
    ax2.text(0, 23.5, "0 capas en CPU · 15,2 / 16,0 GiB usados · falla rápido ante cualquier desborde" if is_es else "0 CPU layers · 15.2 / 16.0 GiB used · fails fast on any spill", fontsize=8.2, color=PRIMARY, va="center", ha="left")

    ax2.add_patch(Rectangle((0, 1), 100, 13.5, facecolor=SURFACE_TINT, edgecolor="none", zorder=1))
    ax2.add_patch(Rectangle((0, 1), 1.4, 13.5, facecolor=PRIMARY, edgecolor="none", zorder=2))
    ax2.text(
        4.0, 7.8,
        "Fusión LoRA pi-adapted (96 matrices atención → Q8_0): −16 % a −32 % tiempo/paso"
        if is_es
        else "Merged pi-adapted LoRA (96 attn tensors → Q8_0): −16% to −32% time/step",
        fontsize=8.0, fontweight="bold", color=BODY, va="center", ha="left", zorder=3,
    )

    bg.text(
        0.515, 0.105,
        "100 % en VRAM (15,2 / 16,0 GiB): sin derrames ni cuello de botella PCIe."
        if is_es
        else "100% in VRAM (15.2 / 16.0 GiB): zero spills and no PCIe bottleneck.",
        fontsize=9.1, fontweight="bold", color=PRIMARY, va="center", ha="left",
    )

    save_figure(fig, OUT, f"figure-03-parallel-and-vram-{lang}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["es", "en", "both"], default="es")
    args = parser.parse_args()
    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    for lang in langs:
        make_figure_1_hardware(lang)
        make_figure_2_engines(lang)
        make_figure_3_parallel_vram(lang)
    print(f"Generated Part 1 restrained Style A figures for: {', '.join(langs)}")


if __name__ == "__main__":
    main()
