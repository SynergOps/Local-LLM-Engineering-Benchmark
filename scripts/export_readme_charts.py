#!/usr/bin/env python3
"""
Export high-DPI PNG charts into assets/ for README.md and social sharing.

Run via:
    uv run --with matplotlib --with numpy python3 scripts/export_readme_charts.py
"""

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

COLORS = {
    "Gemini Neon": "#1D4ED8",
    "Gemma 4 12B 4-bit": "#0F766E",
    "Qwen 3.5 9B": "#B45309",
    "Gemma 4 E4B": "#6D28D9",
}

MODELS = ["Gemini Neon", "Gemma 4 12B 4-bit", "Qwen 3.5 9B", "Gemma 4 E4B"]
SHORT_MODELS = ["Gemini Neon", "Gemma 4 12B", "Qwen 3.5 9B", "Gemma 4 E4B"]
TOTALS = [60, 41, 37, 31]
SIZES_KB = [22.8, 23.5, 62.3, 18.5]

CATEGORIES = [
    "Logic &\nMath",
    "Coding &\nDebug",
    "Linux &\nOps",
    "Constraints\n& JSON",
    "Arch &\nTradeoffs",
    "Compress &\nCreativity",
]

CAT_SCORES = {
    "Gemini Neon":       [10, 10, 10, 10, 10, 10],
    "Gemma 4 12B 4-bit": [10,  7,  5,  7,  5,  7],
    "Qwen 3.5 9B":       [10,  6,  3,  8,  4,  6],
    "Gemma 4 E4B":       [ 6,  6,  4,  2,  6,  7],
}

TESTS = [
    "T1 Logic", "T2 Math Trap", "T3 Bug Hunt", "T4 Algorithm",
    "T5 Bash", "T6 Ops Triage", "T7 5-Rules", "T8 Raw JSON",
    "T9 Sync Arch", "T10 SQLite/PG", "T11 RFC Spec", "T12 Haiku/Style",
]

TEST_MATRIX = np.array([
    [5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5],
    [5, 5, 4, 3, 2, 3, 3, 4, 2, 3, 3, 4],
    [5, 5, 2, 4, 1, 2, 4, 4, 2, 2, 4, 2],
    [1, 5, 3, 3, 1, 3, 2, 0, 3, 3, 2, 5],
])

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#94A3B8"
plt.rcParams["axes.linewidth"] = 0.8


def save_overall_bar():
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    y = np.arange(len(MODELS))[::-1]
    bars = ax.barh(y, TOTALS, height=0.54, color=[COLORS[m] for m in MODELS], zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(SHORT_MODELS, fontsize=10, fontweight="bold", color="#0F172A")
    ax.set_xlim(0, 74)
    ax.set_xlabel("Aggregate Score (max = 60)", fontsize=9, color="#334155")
    ax.set_title("Overall Benchmark Score — Frontier Cloud vs. Local 4-bit MLX (Mac mini M4 16 GB)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10, loc="left")
    ax.grid(axis="x", linestyle="--", alpha=0.45, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar, score in zip(bars, TOTALS):
        ax.text(bar.get_width() + 1.2, bar.get_y() + bar.get_height() / 2,
                f"{score}/60 ({score/60*100:.1f}%)", va="center", ha="left",
                fontsize=9.2, fontweight="bold", color="#0F172A")
    fig.tight_layout()
    fig.savefig(ASSETS_DIR / "overall_score.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def save_radar():
    N = len(CATEGORIES)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist() + [0]
    fig, ax = plt.subplots(figsize=(5.6, 4.6), subplot_kw=dict(polar=True))
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(CATEGORIES, fontsize=8.8, fontweight="bold", color="#1E293B")
    ax.tick_params(axis="x", pad=15)
    ax.set_ylim(0, 10.5)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_yticklabels(["2", "4", "6", "8", "10"], fontsize=7.5, color="#64748B")
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax.xaxis.grid(True, linestyle="-", alpha=0.35, color="#CBD5E1")
    ax.spines["polar"].set_color("#94A3B8")
    for m, short in zip(MODELS, SHORT_MODELS):
        vals = CAT_SCORES[m] + CAT_SCORES[m][:1]
        ls = "--" if m == "Gemini Neon" else "-"
        ax.plot(angles, vals, color=COLORS[m], linewidth=2.0, linestyle=ls, label=short, marker="o", markersize=3.8)
        ax.fill(angles, vals, color=COLORS[m], alpha=0.06 if m == "Gemini Neon" else 0.10)
    ax.set_title("Six-Domain Capability Profile (out of 10)", fontsize=11, fontweight="bold", color="#0F172A", pad=16)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2, frameon=False, fontsize=8.8)
    fig.subplots_adjust(bottom=0.22, top=0.88)
    fig.savefig(ASSETS_DIR / "category_radar.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def save_heatmap():
    fig, ax = plt.subplots(figsize=(10.6, 3.4))
    cmap = LinearSegmentedColormap.from_list(
        "score_cmap", ["#FEE2E2", "#FEF3C7", "#E0F2FE", "#D1FAE5", "#059669"]
    )
    ax.imshow(TEST_MATRIX, cmap=cmap, vmin=0, vmax=5, aspect="auto")
    ax.set_xticks(np.arange(len(TESTS)))
    ax.set_xticklabels(TESTS, fontsize=8.5, fontweight="bold", color="#1E293B", rotation=26, ha="right")
    ax.set_yticks(np.arange(len(SHORT_MODELS)))
    ax.set_yticklabels(SHORT_MODELS, fontsize=9.8, fontweight="bold", color="#0F172A")
    for i in range(TEST_MATRIX.shape[0]):
        for j in range(TEST_MATRIX.shape[1]):
            val = TEST_MATRIX[i, j]
            txt_color = "#FFFFFF" if val == 5 else ("#991B1B" if val <= 1 else "#0F172A")
            ax.text(j, i, str(val), ha="center", va="center", fontsize=10.5, fontweight="bold", color=txt_color)
    ax.set_xticks(np.arange(-0.5, len(TESTS), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(SHORT_MODELS), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=2.2)
    ax.tick_params(which="minor", bottom=False, left=False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title("12-Test Performance Heatmap (0 = Failed  →  5 = Complete)", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10, loc="left")
    fig.tight_layout()
    fig.savefig(ASSETS_DIR / "heatmap_12_tests.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def save_verbosity():
    fig, ax = plt.subplots(figsize=(10.2, 3.1))
    x = np.arange(len(SHORT_MODELS))
    width = 0.34
    bars_score = ax.bar(x - width / 2, TOTALS, width, color=[COLORS[m] for m in MODELS], label="Aggregate Score (/60)", zorder=3)
    ax2 = ax.twinx()
    bars_size = ax2.bar(x + width / 2, SIZES_KB, width, color="#94A3B8", alpha=0.6, hatch="//", edgecolor="#475569", linewidth=0.6, label="Total Output Size (KB)", zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels(SHORT_MODELS, fontsize=9.5, fontweight="bold", color="#0F172A")
    ax.set_ylim(0, 74)
    ax2.set_ylim(0, 78)
    ax.set_ylabel("Score (/60)", fontsize=9, fontweight="bold", color="#1E293B")
    ax2.set_ylabel("Output Size (KB)", fontsize=9, fontweight="bold", color="#475569")
    ax.grid(axis="y", linestyle="--", alpha=0.4, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax2.spines["top"].set_visible(False)
    for b, v in zip(bars_score, TOTALS):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v}/60", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#0F172A")
    for b, v, sc in zip(bars_size, SIZES_KB, TOTALS):
        ax2.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f} KB\n({sc/v:.2f} pt/KB)", ha="center", va="bottom", fontsize=8.0, color="#334155", fontweight="bold")
    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("Verbosity vs. Accuracy — Output Size Does Not Proxy Factual Reliability", fontsize=11, fontweight="bold", color="#0F172A", pad=10, loc="left")
    fig.tight_layout()
    fig.savefig(ASSETS_DIR / "verbosity_vs_accuracy.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    save_overall_bar()
    save_radar()
    save_heatmap()
    save_verbosity()
    print(f"Exported 4 PNG charts to {ASSETS_DIR}")
