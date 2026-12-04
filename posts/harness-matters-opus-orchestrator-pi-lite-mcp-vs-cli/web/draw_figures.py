#!/usr/bin/env python3
"""Generate Style A (restrained 2-accent + neutral) SVG & PNG figures for Part 2."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[2] / "local-ai-hybrid-study"
sys.path.insert(0, str(STUDY_DIR))

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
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
    RULE_DARK,
    RULE_FAINT,
    RULE_LIGHT,
    SANS,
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


def make_figure_1_solo_vs_r17(lang: str = "es") -> None:
    is_es = lang == "es"
    fig, bg = create_canvas(
        width_in=12.6,
        height_in=7.6,
        kicker="FIGURA 1 · ABLACIÓN SOBRE EL MISMO MODELO LOCAL" if is_es else "FIGURE 1 · SAME-MODEL ABLATION",
        title=(
            "El mismo Inkling 2 Mini: sin harness frente a orquestado con Opus y pi-lite"
            if is_es
            else "The exact same Inkling 2 Mini: vanilla solo vs. Opus + pi-lite"
        ),
        subtitle=(
            "Nueve incidencias reales de Travel Ruter con Inkling 2 Mini final (RTX 4080, 60K, 100 % VRAM) · límite de tiempo por tarea: 45 min"
            if is_es
            else "Nine real Travel Ruter issues on final Inkling 2 Mini (RTX 4080, 60K, 100% VRAM) · per-issue timeout cap: 45 min"
        ),
        legend_items=(
            [
                (PRIMARY, "homelab-llm (Opus + pi-lite + CLI Rust)"),
                (NEUTRAL, "Inkling 2 Mini solo en pi vanilla (aprobado)"),
                (ALERT, "Inkling 2 Mini solo: timeout 45 min sin commit"),
            ]
            if is_es
            else [
                (PRIMARY, "homelab-llm (Opus + pi-lite + Rust CLI)"),
                (NEUTRAL, "Inkling 2 Mini solo on pi vanilla (passed)"),
                (ALERT, "Inkling 2 Mini solo: 45 min timeout, no commit"),
            ]
        ),
        source_note=(
            "Fuente: 9 incidencias principales de Travel Ruter (dic. 2026); mismo modelo Inkling 2 Mini y mismo motor InklingEngine v0.3.0 en ambos brazos."
            if is_es
            else "Source: controlled run over 9 main Travel Ruter issues (Dec 2026); identical GGUF weights and InklingEngine v0.3.0 in both arms."
        ),
        footer_right="IA LOCAL · PARTE 2 · DIC. 2026" if is_es else "LOCAL AI · PART 2 · DEC 2026",
    )

    # Panel A: Per-issue wall time comparison (paired horizontal bars)
    add_section_header(
        bg, x=0.035, y=0.755, w=0.555,
        heading="A. Tiempo por incidencia (minutos, menor es mejor)" if is_es else "A. Wall time per issue (minutes, lower is better)",
        subheading="Barra superior: Inkling solo · barra inferior: orquestado con Opus y CLI" if is_es else "Top bar: solo Inkling · bottom bar: orchestrated with Opus & CLI",
    )

    # (issue, solo_min, r17_min, solo_timeout, solo_note)
    issues = [
        ("#2521", 45.0, 32.4, True, "0/5 · 21 comp."),
        ("#2323", 45.0, 14.8, True, "1/7 · 20 comp."),
        ("#2322", 45.0, 16.7, True, "17/17 sin commit" if is_es else "17/17 no commit"),
        ("#1465", 29.3, 7.4, False, "4/4 · 13 comp."),
        ("#804", 28.1, 13.4, False, "3/3 · 11 comp."),
        ("#1561", 7.3, 6.3, False, "10/10"),
        ("#2321", 4.9, 3.6, False, "4/4"),
        ("#2519", 4.7, 3.6, False, "6/6"),
        ("#2639", 4.4, 4.0, False, "4/4"),
    ]

    ax1 = fig.add_axes([0.095, 0.140, 0.495, 0.545], frameon=False)
    ax1.set_xlim(0, 62)
    ax1.set_ylim(-0.5, len(issues) - 0.15)
    ax1.invert_yaxis()
    ax1.axis("off")

    # Vertical gridlines & 45m cap
    for gx in (15, 30, 45):
        style = "--" if gx == 45 else ":"
        col = SUBTLE if gx == 45 else RULE_FAINT
        ax1.plot([gx, gx], [-0.35, len(issues) - 0.35], color=col, linewidth=0.9 if gx == 45 else 0.75, linestyle=style, zorder=1)
        lbl_t = "45 m (límite)" if (gx == 45 and is_es) else ("45 m (cap)" if gx == 45 else f"{gx} m")
        ax1.text(gx, len(issues) - 0.15, lbl_t, fontsize=7.5, color=SUBTLE, fontfamily=MONO, ha="center", va="top")

    for i, (iss, s_min, r_min, is_to, note) in enumerate(issues):
        y = i
        if i > 0:
            ax1.plot([-7.5, 61], [y - 0.5, y - 0.5], color=RULE_FAINT, linewidth=0.6, zorder=0)
        ax1.text(-1.2, y, iss, fontsize=8.8, fontweight="bold" if is_to else "normal", color=ALERT if is_to else INK, fontfamily=MONO, va="center", ha="right")

        # Solo bar (top)
        scol = ALERT if is_to else NEUTRAL
        bar(ax1, 0, y - 0.16, s_min, 0.24, scol, radius=0.04)
        s_str = f"{s_min:.1f}m".replace(".", ",") if is_es else f"{s_min:.1f}m"
        tail = f"{s_str} ({note})" if is_to else s_str
        ax1.text(
            s_min + 0.9, y - 0.16, tail,
            fontsize=7.6, fontweight="bold" if is_to else "normal",
            color=ALERT if is_to else SUBTLE, fontfamily=MONO, va="center", ha="left",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=0.6), zorder=4,
        )

        # R17 bar (bottom)
        bar(ax1, 0, y + 0.16, r_min, 0.24, PRIMARY, radius=0.04)
        r_str = f"{r_min:.1f}m".replace(".", ",") if is_es else f"{r_min:.1f}m"
        ax1.text(
            r_min + 0.9, y + 0.16, r_str,
            fontsize=7.8, fontweight="bold", color=PRIMARY, fontfamily=MONO, va="center", ha="left",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=0.6), zorder=4,
        )

    bg.text(
        0.035, 0.098,
        "Tiempo total en las 9 tareas: 213,8 min solo frente a 102,3 min orquestado (2,1× más rápido)."
        if is_es
        else "Total wall time across 9 issues: 213.8 min solo vs. 102.3 min orchestrated (2.1× faster).",
        fontsize=9.0, fontweight="bold", color=PRIMARY, va="center", ha="left",
    )

    # Panel B: Aggregate reliability & context health
    add_section_header(
        bg, x=0.625, y=0.755, w=0.340,
        heading="B. Resultado agregado (9 incidencias)" if is_es else "B. Aggregate outcome (9 issues)",
        subheading="Misma RTX 4080 · coste equiv. API híbrido: 0,72 $/tarea" if is_es else "Same RTX 4080 · hybrid API-equiv. cost: $0.72/issue",
    )

    ax2 = fig.add_axes([0.625, 0.155, 0.340, 0.520], frameon=False)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 100)
    ax2.axis("off")

    metrics = [
        ("Tests de evaluación ocultos" if is_es else "Hidden eval tests passed", 49 / 60 * 100, 100.0, "49/60 (81,7 %)" if is_es else "49/60 (81.7%)", "60/60 (100 %)", NEUTRAL),
        ("Incidencias con commit limpio" if is_es else "Issues with clean commit", 6 / 9 * 100, 100.0, "6/9 (3 timeouts)", "9/9 (100 %)", ALERT),
        ("Tiempo total (escala 220 min)" if is_es else "Total time (220 min scale)", 213.8 / 220 * 100, 102.3 / 220 * 100, "213,8 min" if is_es else "213.8 min", "102,3 min" if is_es else "102.3 min", NEUTRAL),
    ]

    for idx, (title_m, v_solo, v_r17, lbl_s, lbl_r, scol) in enumerate(metrics):
        y0 = 88 - idx * 27
        ax2.text(0, y0 + 5, title_m, fontsize=9.0, fontweight="bold", color=INK, va="bottom", ha="left")
        # Solo row
        bar(ax2, 0, y0 - 1.5, v_solo * 0.62, 5.2, scol, radius=0.6)
        ax2.text(v_solo * 0.62 + 2.2, y0 - 1.5, lbl_s, fontsize=8.1, color=ALERT if scol == ALERT else SUBTLE, fontfamily=MONO, va="center", ha="left")
        # R17 row
        bar(ax2, 0, y0 - 8.5, v_r17 * 0.62, 5.2, PRIMARY, radius=0.6)
        ax2.text(v_r17 * 0.62 + 2.2, y0 - 8.5, lbl_r, fontsize=8.3, fontweight="bold", color=PRIMARY, fontfamily=MONO, va="center", ha="left")

    # Context compaction callout at bottom of Panel B
    ax2.add_patch(Rectangle((0, 0), 100, 17, facecolor=ALERT_TINT, edgecolor="none", zorder=1))
    ax2.add_patch(Rectangle((0, 0), 1.6, 17, facecolor=ALERT, edgecolor="none", zorder=2))
    ax2.text(
        4.5, 11.5,
        "88 compactaciones de contexto en pi vanilla" if is_es else "88 context compactions in pi vanilla",
        fontsize=8.6, fontweight="bold", color=ALERT, va="center", ha="left", zorder=3,
    )
    ax2.text(
        4.5, 4.8,
        "Frente a sesiones frescas por paso en pi-lite (pico 15–28K)." if is_es else "Versus fresh per-step sessions in pi-lite (15–28K peak).",
        fontsize=7.9, color=BODY, va="center", ha="left", zorder=3,
    )

    bg.text(
        0.625, 0.098,
        "En tareas acotadas vale solo; en multi-archivo pide harness."
        if is_es
        else "Scoped fixes work solo; multi-file tasks need the harness.",
        fontsize=8.8, fontweight="bold", color=INK, va="center", ha="left",
    )

    save_figure(fig, OUT, f"figure-01-solo-vs-orchestrated-{lang}")


def make_figure_2_architecture(lang: str = "es") -> None:
    is_es = lang == "es"
    fig, bg = create_canvas(
        width_in=12.6,
        height_in=7.6,
        kicker="FIGURA 2 · ARQUITECTURA DE HOMELAB-LLM Y HARNESS PI-LITE" if is_es else "FIGURE 2 · HOMELAB-LLM ARCHITECTURE & PI-LITE HARNESS",
        title=(
            "Cómo envuelve el harness pi-lite al modelo local bajo la dirección de Opus"
            if is_es
            else "How the pi-lite harness wraps the local model under Opus orchestration"
        ),
        subtitle=(
            "Flujo paso a paso desde la incidencia hasta el commit verificado: planificación cloud, transporte Rust y ejecución acotada en 16 GiB"
            if is_es
            else "Step-by-step path from issue to verified commit: cloud planning, Rust CLI transport, and bounded local execution on 16 GiB"
        ),
        legend_items=(
            [
                (NEUTRAL, "Capa cloud (Opus 5.5 + Haiku 5.5)"),
                (PRIMARY, "Harness local pi-lite + RTX 4080 (0 $ API)"),
                (ALERT, "Guardias de retorno (fallo de check o hand-off 90 %)"),
            ]
            if is_es
            else [
                (NEUTRAL, "Cloud layer (Opus 5.5 + Haiku 5.5)"),
                (PRIMARY, "Local pi-lite harness + RTX 4080 ($0 API)"),
                (ALERT, "Safety return paths (check failure or 90% hand-off)"),
            ]
        ),
        source_note=(
            "Arquitectura de homelab-llm (gateway + CLI hl-worker + pi-lite). En Terminal-Bench, el modo contenedor sustituye al sandbox systemd."
            if is_es
            else "homelab-llm architecture (gateway + Rust hl-worker + pi-lite). In Terminal-Bench, container mode replaces the systemd sandbox."
        ),
        footer_right="IA LOCAL · PARTE 2 · DIC. 2026" if is_es else "LOCAL AI · PART 2 · DEC 2026",
    )

    from matplotlib.patches import Ellipse

    ax = fig.add_axes([0.035, 0.100, 0.930, 0.680], frameon=False)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    def step_badge(cx, cy, num, color):
        # Compensate figure aspect ratio (11.72" x 5.17") for true visual circles
        ax.add_patch(Ellipse((cx, cy), width=2.15, height=4.85, facecolor=color, edgecolor="none", zorder=6))
        ax.text(cx, cy - 0.15, str(num), fontsize=7.8, fontweight="bold", color="#FFFFFF", ha="center", va="center", zorder=7)

    def card(x, y, w, h, fill="#FFFFFF", edge=RULE_LIGHT, lw=1.0, ls="-", radius=1.1, z=2):
        p = FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0.0,rounding_size={radius}",
            facecolor=fill, edgecolor=edge, linewidth=lw, linestyle=ls, zorder=z,
        )
        ax.add_patch(p)

    def ortho_arrow(pts, color=SUBTLE, lw=1.35, ls="-"):
        """Draw clean orthogonal polyline with arrowhead on last segment."""
        for (x1, y1), (x2, y2) in zip(pts[:-2], pts[1:-1]):
            ax.plot([x1, x2], [y1, y2], color=color, linewidth=lw, linestyle=ls, zorder=5)
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        arr = FancyArrowPatch(
            (x1, y1), (x2, y2),
            arrowstyle="-|>,head_length=5.5,head_width=3.2",
            color=color, linewidth=lw, linestyle=ls, zorder=5,
        )
        ax.add_patch(arr)

    # ------------------------------------------------------------------
    # TOP FULL-WIDTH INPUT STRIP
    # ------------------------------------------------------------------
    card(0, 90.5, 100, 8.2, fill=SURFACE_TINT, edge=RULE_LIGHT, lw=0.9, radius=0.9)
    ax.text(1.8, 94.6, "ENTRADA AISLADA" if is_es else "ISOLATED INPUT", fontsize=7.8, fontweight="bold", color=MUTED, va="center", ha="left", zorder=4)
    ax.text(
        17.5, 94.6,
        "Incidencia + espejo Git recortado al commit base (per-base mirror, sin historial posterior ni secretos)"
        if is_es
        else "Issue prompt + per-base Git mirror cut at base commit (no future history, no credentials)",
        fontsize=8.8, fontweight="bold", color=INK, va="center", ha="left", zorder=4,
    )

    # ------------------------------------------------------------------
    # LEFT COLUMN: CLOUD ORCHESTRATION (x: 0..31)
    # ------------------------------------------------------------------
    ax.add_patch(Rectangle((0, 82.0), 30.5, 4.6, facecolor=NEUTRAL, edgecolor="none", zorder=2))
    ax.text(1.6, 84.3, "CAPA CLOUD · PLANIFICACIÓN" if is_es else "CLOUD LAYER · PLANNING", fontsize=8.2, fontweight="bold", color="#FFFFFF", va="center", ha="left", zorder=3)

    # Step 1: Opus 5.5
    card(0, 49.5, 30.5, 30.0, fill="#FFFFFF", edge=RULE_LIGHT, lw=1.0)
    step_badge(2.8, 75.5, "1", NEUTRAL)
    ax.text(5.4, 75.5, "Opus 5.5 · Arquitecto" if is_es else "Opus 5.5 · Architect", fontsize=9.4, fontweight="bold", color=INK, va="center", ha="left", zorder=4)
    ax.text(1.8, 70.0, "Claude Code en Code Mode (--tools Bash, 0 MCP)" if is_es else "Claude Code in Code Mode (--tools Bash, 0 MCP)", fontsize=7.8, color=MUTED, va="top", ha="left", zorder=4)
    for idx, line in enumerate(
        [
            "• Define contratos, archivos y pruebas del paso",
            "• Inyecta rangos verbatim (facts_from)",
            "• Compone pipelines shell en el 93 % de llamadas",
            "• Revisa el diff final y decide si cerrar o iterar",
        ]
        if is_es
        else [
            "• Defines step contracts, allowed files & tests",
            "• Injects verbatim ranges (facts_from)",
            "• Composes shell pipelines in 93% of calls",
            "• Reviews final diff and decides next step",
        ]
    ):
        ax.text(1.8, 64.5 - idx * 3.7, line, fontsize=7.9, color=BODY, va="top", ha="left", zorder=4)

    # Step 1b: Haiku 5.5 Scout
    card(0, 21.0, 30.5, 22.0, fill="#FFFFFF", edge=RULE_LIGHT, lw=1.0)
    step_badge(2.8, 39.0, "1b", NEUTRAL)
    ax.text(5.4, 39.0, "Haiku 5.5 · Scout solo lectura" if is_es else "Haiku 5.5 · Read-only Scout", fontsize=9.2, fontweight="bold", color=INK, va="center", ha="left", zorder=4)
    ax.text(1.8, 33.8, "Suscripción Claude (--effort low · 0 € extra)" if is_es else "Claude subscription (--effort low · $0 extra)", fontsize=7.8, color=MUTED, va="top", ha="left", zorder=4)
    for idx, line in enumerate(
        [
            "• Responde preguntas del repo en 5–41 s",
            "• Evita que Opus llene su caché leyendo código",
        ]
        if is_es
        else [
            "• Answers repo lookups in 5–41 s",
            "• Prevents Opus from bloating its prompt cache",
        ]
    ):
        ax.text(1.8, 28.5 - idx * 3.8, line, fontsize=7.9, color=BODY, va="top", ha="left", zorder=4)

    # Arrow from Input strip to Opus
    ortho_arrow([(15.2, 90.5), (15.2, 86.6)], color=SUBTLE, lw=1.2)
    # Bidirectional link Opus <-> Haiku scout
    ortho_arrow([(11.0, 49.5), (11.0, 43.0)], color=SUBTLE, lw=1.15)
    ortho_arrow([(19.5, 43.0), (19.5, 49.5)], color=SUBTLE, lw=1.15)
    ax.text(15.2, 46.2, "hl-worker scout", fontsize=7.3, fontweight="bold", color=MUTED, fontfamily=MONO, ha="center", va="center",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=1.0), zorder=6)

    # ------------------------------------------------------------------
    # CENTER BRIDGE: hl-worker Rust CLI (x: 34.0..46.2)
    # ------------------------------------------------------------------
    card(34.0, 50.0, 12.2, 28.0, fill=SURFACE_TINT, edge=PRIMARY, lw=1.1, radius=0.9)
    ax.text(40.1, 75.5, "hl-worker", fontsize=9.2, fontweight="bold", color=PRIMARY, fontfamily=MONO, ha="center", va="top", zorder=4)
    ax.text(40.1, 71.0, "CLI Rust · 395 KB\n0,9 ms arranque" if is_es else "Rust CLI · 395 KB\n0.9 ms startup", fontsize=7.4, color=BODY, ha="center", va="top", zorder=4)
    ax.plot([35.5, 44.7], [64.2, 64.2], color=RULE_LIGHT, linewidth=0.8, zorder=3)
    ax.text(40.1, 62.2, "start · read\nplan · edit · test" if is_es else "start · read\nplan · edit · test", fontsize=7.2, color=MUTED, fontfamily=MONO, ha="center", va="top", zorder=4)
    ax.text(40.1, 53.6, "Auto-wait interno\n(0 polling)" if is_es else "Internal auto-wait\n(0 polling)", fontsize=7.2, fontweight="bold", color=PRIMARY, ha="center", va="center", zorder=4)

    # Arrows Opus <-> hl-worker <-> Harness
    ortho_arrow([(30.5, 67.5), (34.0, 67.5)], color=INK, lw=1.4)
    ortho_arrow([(46.2, 67.5), (50.0, 67.5)], color=PRIMARY, lw=1.4)
    # Return arrow diff/summary back to Opus
    ortho_arrow([(50.0, 58.0), (46.2, 58.0)], color=PRIMARY, lw=1.3)
    ortho_arrow([(34.0, 58.0), (30.5, 58.0)], color=PRIMARY, lw=1.3)
    ax.text(32.25, 70.0, "Bash", fontsize=7.2, fontweight="bold", color=INK, ha="center", va="bottom", zorder=6)
    ax.text(48.1, 70.0, "Paso" if is_es else "Step", fontsize=7.2, fontweight="bold", color=PRIMARY, ha="center", va="bottom", zorder=6)
    ax.text(48.1, 55.2, "Diff", fontsize=7.2, fontweight="bold", color=PRIMARY, ha="center", va="top", zorder=6)

    # ------------------------------------------------------------------
    # RIGHT COLUMN: NESTED pi-lite HARNESS INSIDE SANDBOX (x: 50..100)
    # ------------------------------------------------------------------
    ax.add_patch(Rectangle((50.0, 82.0), 50.0, 4.6, facecolor=PRIMARY, edgecolor="none", zorder=2))
    ax.text(51.6, 84.3, "HARNESS LOCAL pi-lite · SANDBOX SYSTEMD (SERVIDOR LOCAL · 0 $ API)" if is_es else "LOCAL pi-lite HARNESS · SYSTEMD SANDBOX (LOCAL SERVER · $0 API)", fontsize=8.0, fontweight="bold", color="#FFFFFF", va="center", ha="left", zorder=3)

    # Outer harness enclosure (dashed forest border)
    card(50.0, 21.0, 50.0, 60.5, fill="#F4F6F3", edge=PRIMARY, lw=1.1, ls="--", radius=1.2, z=1)
    ax.text(
        51.6, 79.4,
        "Aislamiento: ProtectHome=tmpfs · sin credenciales · sin socket Docker · guardia NO_DB"
        if is_es
        else "Isolation: ProtectHome=tmpfs · no credentials · no Docker socket · NO_DB guard",
        fontsize=7.4, color=PRIMARY, va="top", ha="left", zorder=3,
    )

    # Step 2: Session + Guardrails (inside harness)
    card(52.0, 52.5, 36.5, 22.8, fill="#FFFFFF", edge=PRIMARY, lw=1.0, z=2)
    step_badge(54.8, 71.5, "2", PRIMARY)
    ax.text(57.4, 71.5, "Sesión fresca por paso (15–28K pico)" if is_es else "Fresh session per step (15–28K peak)", fontsize=8.9, fontweight="bold", color=PRIMARY, va="center", ha="left", zorder=4)
    for idx, line in enumerate(
        [
            "• Solo puede editar los archivos declarados en files",
            "• --clip 300: devuelve outline antes de leer ficheros largos",
            "• Razonamiento preservado (compactación git sin LLM)",
        ]
        if is_es
        else [
            "• Edits strictly restricted to declared files",
            "• --clip 300: returns outline before reading long files",
            "• Reasoning preserved (LLM-free git compaction)",
        ]
    ):
        ax.text(53.8, 66.2 - idx * 4.2, line, fontsize=7.8, color=BODY, va="top", ha="left", zorder=4)

    # Step 3: Local GPU inference (inside harness)
    card(52.0, 24.0, 36.5, 22.5, fill=SURFACE_TINT, edge=PRIMARY, lw=1.0, z=2)
    step_badge(54.8, 42.5, "3", PRIMARY)
    ax.text(57.4, 42.5, "Inkling 2 Mini · RTX 4080 (16 GiB)" if is_es else "Inkling 2 Mini · RTX 4080 (16 GiB)", fontsize=8.9, fontweight="bold", color=PRIMARY, va="center", ha="left", zorder=4)
    for idx, line in enumerate(
        [
            "• InklingEngine v0.3.0 (--network none) · 60K · --offload off",
            "• UD-Q3_K_XL + LoRA pi-adapted (100 % VRAM) · cola única local",
            "• Escribe código, adapta tests y depura hasta report",
        ]
        if is_es
        else [
            "• InklingEngine v0.3.0 (--network none) · 60K · --offload off",
            "• UD-Q3_K_XL + pi-adapted LoRA (100% VRAM) · local single queue",
            "• Writes code, adapts tests & fixes until report",
        ]
    ):
        ax.text(53.8, 37.3 - idx * 4.2, line, fontsize=7.8, color=BODY, va="top", ha="left", zorder=4)

    # Vertical bidirectional loop between Step 2 (pi-lite guardrails) and Step 3 (GPU)
    ortho_arrow([(66.0, 52.5), (66.0, 46.5)], color=PRIMARY, lw=1.3)
    ortho_arrow([(74.5, 46.5), (74.5, 52.5)], color=PRIMARY, lw=1.3)
    ax.text(70.25, 49.5, "bucle tools" if is_es else "tool loop", fontsize=7.3, fontweight="bold", color=PRIMARY, ha="center", va="center",
            bbox=dict(facecolor="#F4F6F3", edgecolor="none", pad=1.0), zorder=6)

    # Right inner rail: 90% Hand-off escape hatch (ALERT rust) routed cleanly below sandbox to hl-worker
    ortho_arrow([(88.5, 64.0), (96.5, 64.0), (96.5, 16.0), (43.5, 16.0), (43.5, 50.0)], color=ALERT, lw=1.15, ls="--")
    ax.text(
        95.2, 41.0,
        "contexto 90 % → HANDOFF.json" if is_es else "90% ctx → HANDOFF.json",
        fontsize=7.3, fontweight="bold", color=ALERT, rotation=90, ha="center", va="center",
        bbox=dict(facecolor="#F4F6F3", edgecolor="none", pad=1.2), zorder=6,
    )

    # ------------------------------------------------------------------
    # BOTTOM FULL-WIDTH DETERMINISTIC EXECUTION BOUNDARY (Step 4)
    # ------------------------------------------------------------------
    card(0, 1.5, 100, 11.5, fill="#FFFFFF", edge=PRIMARY, lw=1.3, radius=1.0)
    step_badge(2.8, 7.25, "4", PRIMARY)
    ax.text(5.4, 9.6, "FRONTERA DETERMINISTA · HERRAMIENTA report" if is_es else "DETERMINISTIC EXECUTION BOUNDARY · report TOOL", fontsize=8.4, fontweight="bold", color=PRIMARY, va="center", ha="left", zorder=4)
    ax.text(
        5.4, 4.7,
        "typecheck + eslint --cache + tests en paralelo  →  comparación contra commit base (sin regresiones)  →  git commit limpio solo si todo está en verde"
        if is_es
        else "Parallel typecheck + eslint --cache + tests  →  base-commit diff (zero regressions)  →  clean git commit only when all green",
        fontsize=8.2, color=INK, va="center", ha="left", zorder=4,
    )

    # Downward arrow from Step 3 (GPU/worker) to Step 4 (report gate)
    ortho_arrow([(70.25, 24.0), (70.25, 13.0)], color=PRIMARY, lw=1.4)
    ax.text(70.25, 20.0, "report", fontsize=7.5, fontweight="bold", color=PRIMARY, fontfamily=MONO, ha="center", va="center",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=0.9), zorder=6)

    # Return loop from Step 4 if check fails -> back into Step 3 (ALERT rust)
    ortho_arrow([(57.0, 13.0), (57.0, 24.0)], color=ALERT, lw=1.25, ls="--")
    ax.text(57.0, 20.0, "si falla" if is_es else "on fail", fontsize=7.2, fontweight="bold", color=ALERT, ha="center", va="center",
            bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=0.9), zorder=6)

    # Verified commit return arrow from Step 4 straight up into hl-worker (x=36.8, zero crossing!)
    ortho_arrow([(36.8, 13.0), (36.8, 50.0)], color=PRIMARY, lw=1.3)
    ax.text(
        35.4, 31.5,
        "commit verificado → diff a Opus" if is_es else "verified commit → diff to Opus",
        fontsize=7.3, fontweight="bold", color=PRIMARY, rotation=90, ha="center", va="center",
        bbox=dict(facecolor=PAPER_BG, edgecolor="none", pad=1.2), zorder=6,
    )

    save_figure(fig, OUT, f"figure-02-architecture-flow-{lang}")


def make_figure_3_mcp_vs_cli(lang: str = "es") -> None:
    is_es = lang == "es"
    fig, bg = create_canvas(
        width_in=12.6,
        height_in=7.5,
        kicker="FIGURA 3 · PRUEBA CONTROLADA A/B/C CON OPUS 5.5" if is_es else "FIGURE 3 · CONTROLLED A/B/C TEST WITH OPUS 5.5",
        title=(
            "CLI en Rust + Code Mode reduce coste, caché, turnos y tiempo frente a MCP"
            if is_es
            else "Rust CLI + Code Mode cuts cost, cache reads, turns, and wall time vs. MCP"
        ),
        subtitle=(
            "Nueve incidencias reales de Travel Ruter · mismo Opus 5.5 y mismo Inkling local · 60/60 tests de evaluación ocultos en los tres brazos"
            if is_es
            else "Nine real Travel Ruter issues · same Opus 5.5 and local Inkling · 60/60 hidden evaluation tests passed in all three arms"
        ),
        legend_items=(
            [
                (PRIMARY, "homelab-llm (CLI Rust + solo Bash)"),
                (NEUTRAL, "Opus 5.5 solo y Opus + Inkling vía MCP"),
            ]
            if is_es
            else [
                (PRIMARY, "homelab-llm (Rust CLI + Bash-only)"),
                (NEUTRAL, "Opus 5.5 solo and Opus + Inkling via MCP"),
            ]
        ),
        source_note=(
            "Fuente: suite principal de 9 incidencias de Travel Ruter (1 ejecución/brazo). Tests relacionados: 7.931/7.931 (CLI) · 7.918/7.920 (MCP) · 7.953/7.955 (Solo)."
            if is_es
            else "Source: 9 main Travel Ruter issues (1 run/arm). Related tests: 7,931/7,931 (CLI) · 7,918/7,920 (MCP) · 7,953/7,955 (Solo)."
        ),
        footer_right="IA LOCAL · PARTE 2 · DIC. 2026" if is_es else "LOCAL AI · PART 2 · DEC 2026",
    )

    panels = [
        (
            0.035, 0.455, 0.445, 0.295,
            "A. Coste total en 9 incidencias (USD)" if is_es else "A. Total API cost across 9 issues (USD)",
            "Menor es mejor · ahorro de −58,6 % vs. solo y −12,6 % vs. MCP" if is_es else "Lower is better · −58.6% vs. solo and −12.6% vs. MCP",
            [
                ("Opus 5.5 solo", 15.61, NEUTRAL, "15,61 $" if is_es else "$15.61"),
                ("Opus + Inkling (MCP)", 7.39, NEUTRAL, "7,39 $" if is_es else "$7.39"),
                ("homelab-llm (CLI Rust)" if is_es else "homelab-llm (Rust CLI)", 6.46, PRIMARY, "6,46 $  (−59 %)" if is_es else "$6.46  (−59%)"),
            ],
            22.0,
        ),
        (
            0.520, 0.455, 0.445, 0.295,
            "B. Lecturas de caché totales (millones de tokens)" if is_es else "B. Total cache reads (million tokens)",
            "Menor es mejor · −84,0 % vs. solo y −33,1 % vs. MCP" if is_es else "Lower is better · −84.0% vs. solo and −33.1% vs. MCP",
            [
                ("Opus 5.5 solo", 27.01, NEUTRAL, "27,01 M" if is_es else "27.01 M"),
                ("Opus + Inkling (MCP)", 6.47, NEUTRAL, "6,47 M" if is_es else "6.47 M"),
                ("homelab-llm (CLI Rust)" if is_es else "homelab-llm (Rust CLI)", 4.32, PRIMARY, "4,32 M  (−84 %)" if is_es else "4.32 M  (−84%)"),
            ],
            38.0,
        ),
        (
            0.035, 0.115, 0.445, 0.295,
            "C. Turnos medios de Opus por incidencia" if is_es else "C. Mean Opus turns per issue",
            "Menor es mejor · cero turnos de polling con auto-wait interno" if is_es else "Lower is better · zero polling turns with internal auto-wait",
            [
                ("Opus 5.5 solo", 54.2, NEUTRAL, "54,2" if is_es else "54.2"),
                ("Opus + Inkling (MCP)", 18.8, NEUTRAL, "18,8" if is_es else "18.8"),
                ("homelab-llm (CLI Rust)" if is_es else "homelab-llm (Rust CLI)", 15.1, PRIMARY, "15,1  (−72 %)" if is_es else "15.1  (−72%)"),
            ],
            76.0,
        ),
        (
            0.520, 0.115, 0.445, 0.295,
            "D. Tiempo total en 9 incidencias (minutos)" if is_es else "D. Total wall time across 9 issues (minutes)",
            "−18,0 % frente a MCP · +2,5× frente a solo por offload a GPU local" if is_es else "−18.0% vs. MCP · +2.5× vs. solo from local GPU offload",
            [
                ("Opus 5.5 solo", 40.8, NEUTRAL, "40,8 min" if is_es else "40.8 min"),
                ("Opus + Inkling (MCP)", 125.5, NEUTRAL, "125,5 min" if is_es else "125.5 min"),
                ("homelab-llm (CLI Rust)" if is_es else "homelab-llm (Rust CLI)", 102.3, PRIMARY, "102,3 min  (−18 % vs MCP)" if is_es else "102.3 min  (−18% vs MCP)"),
            ],
            195.0,
        ),
    ]

    for x, y, w, h, head, sub, rows, xmax in panels:
        add_section_header(bg, x=x, y=y + h, w=w, heading=head, subheading=sub)
        ax = fig.add_axes([x, y + 0.015, w, h - 0.080], frameon=False)
        ax.set_xlim(0, xmax)
        ax.set_ylim(-0.45, len(rows) - 0.25)
        ax.invert_yaxis()
        ax.axis("off")

        for i, (lbl, val, col, val_txt) in enumerate(rows):
            yi = i
            is_win = col == PRIMARY
            ax.text(0, yi - 0.24, lbl, fontsize=8.8, fontweight="bold" if is_win else "normal", color=PRIMARY if is_win else INK, va="bottom", ha="left")
            ax.add_patch(Rectangle((0, yi - 0.02), val, 0.32, facecolor=col, edgecolor="none", zorder=3))
            ax.text(
                val + xmax * 0.02, yi + 0.14, val_txt,
                fontsize=8.6, fontweight="bold" if is_win else "normal",
                color=PRIMARY if is_win else BODY, fontfamily=MONO, va="center", ha="left",
            )

    save_figure(fig, OUT, f"figure-03-mcp-vs-cli-opus-{lang}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["es", "en", "both"], default="es")
    args = parser.parse_args()
    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    for lang in langs:
        make_figure_1_solo_vs_r17(lang)
        make_figure_2_architecture(lang)
        make_figure_3_mcp_vs_cli(lang)
    print(f"Generated Part 2 Style A figures for: {', '.join(langs)}")


if __name__ == "__main__":
    main()
