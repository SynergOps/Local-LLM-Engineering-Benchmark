import base64
import io
import os
import re
from pathlib import Path
import numpy as np
import markdown
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import weasyprint

BASE_DIR = str(Path(__file__).resolve().parent.parent)
OUT_PDF = os.path.join(BASE_DIR, "reports", "SYN-WP-2026-01_EN.pdf")
TESTS_MD = os.path.join(BASE_DIR, "benchmark", "benchmark_tests.md")
KEY_MD = os.path.join(BASE_DIR, "benchmark", "answer_key.md")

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
    "T9 Sync Arch", "T10 SQLite/PG", "T11 RFC Spec", "T12 Haiku/Style"
]

TEST_MATRIX = np.array([
    [5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5],  # Gemini
    [5, 5, 4, 3, 2, 3, 3, 4, 2, 3, 3, 4],  # Gemma 4 12B
    [5, 5, 2, 4, 1, 2, 4, 4, 2, 2, 4, 2],  # Qwen 3.5 9B
    [1, 5, 3, 3, 1, 3, 2, 0, 3, 3, 2, 5],  # Gemma 4 E4B
])

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#94A3B8"
plt.rcParams["axes.linewidth"] = 0.75


def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def make_overall_bar():
    fig, ax = plt.subplots(figsize=(5.6, 3.1))
    y = np.arange(len(MODELS))[::-1]
    colors = [COLORS[m] for m in MODELS]
    bars = ax.barh(y, TOTALS, height=0.54, color=colors, edgecolor="none", zorder=3)

    ax.set_yticks(y)
    ax.set_yticklabels(SHORT_MODELS, fontsize=9.2, fontweight="bold", color="#0F172A")
    ax.set_xlim(0, 74)
    ax.set_xlabel("Aggregate Score (max = 60)", fontsize=8.5, color="#334155", labelpad=5)
    ax.grid(axis="x", linestyle="--", alpha=0.45, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar, score in zip(bars, TOTALS):
        pct = score / 60 * 100
        ax.text(
            bar.get_width() + 1.2,
            bar.get_y() + bar.get_height() / 2,
            f"{score}/60 ({pct:.1f}%)",
            va="center",
            ha="left",
            fontsize=8.6,
            fontweight="bold",
            color="#0F172A",
        )
    fig.tight_layout()
    return fig_to_b64(fig)


def make_radar_chart():
    N = len(CATEGORIES)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(4.8, 3.9), subplot_kw=dict(polar=True))
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(CATEGORIES, fontsize=8.0, fontweight="bold", color="#1E293B")
    ax.tick_params(axis="x", pad=8)
    ax.set_ylim(0, 10.5)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_yticklabels(["2", "4", "6", "8", "10"], fontsize=7, color="#64748B")
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax.xaxis.grid(True, linestyle="-", alpha=0.35, color="#CBD5E1")
    ax.spines["polar"].set_color("#94A3B8")

    for m, short in zip(MODELS, SHORT_MODELS):
        vals = CAT_SCORES[m] + CAT_SCORES[m][:1]
        lw = 2.0 if m != "Gemini Neon" else 1.8
        ls = "--" if m == "Gemini Neon" else "-"
        alpha_fill = 0.05 if m == "Gemini Neon" else 0.09
        ax.plot(angles, vals, color=COLORS[m], linewidth=lw, linestyle=ls, label=short, marker="o", markersize=3.3)
        ax.fill(angles, vals, color=COLORS[m], alpha=alpha_fill)

    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, frameon=False, fontsize=8, columnspacing=1.2)
    fig.subplots_adjust(bottom=0.24, top=0.92)
    return fig_to_b64(fig)


def make_heatmap():
    fig, ax = plt.subplots(figsize=(10.2, 3.1))
    cmap = LinearSegmentedColormap.from_list(
        "score_cmap", ["#FEE2E2", "#FEF3C7", "#E0F2FE", "#D1FAE5", "#059669"]
    )
    ax.imshow(TEST_MATRIX, cmap=cmap, vmin=0, vmax=5, aspect="auto")

    ax.set_xticks(np.arange(len(TESTS)))
    ax.set_xticklabels(TESTS, fontsize=8.2, fontweight="bold", color="#1E293B", rotation=26, ha="right")
    ax.set_yticks(np.arange(len(SHORT_MODELS)))
    ax.set_yticklabels(SHORT_MODELS, fontsize=9.2, fontweight="bold", color="#0F172A")

    for i in range(TEST_MATRIX.shape[0]):
        for j in range(TEST_MATRIX.shape[1]):
            val = TEST_MATRIX[i, j]
            txt_color = "#FFFFFF" if val == 5 else ("#991B1B" if val <= 1 else "#0F172A")
            ax.text(j, i, str(val), ha="center", va="center", fontsize=9.8, fontweight="bold", color=txt_color)

    ax.set_xticks(np.arange(-0.5, len(TESTS), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(SHORT_MODELS), 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=2.0)
    ax.tick_params(which="minor", bottom=False, left=False)
    for spine in ax.spines.values():
        spine.set_visible(False)

    fig.tight_layout()
    return fig_to_b64(fig)


def make_verbosity_chart():
    fig, ax = plt.subplots(figsize=(10.2, 2.55))
    x = np.arange(len(SHORT_MODELS))
    width = 0.34

    bars_score = ax.bar(x - width/2, TOTALS, width, color=[COLORS[m] for m in MODELS], label="Aggregate Score (/60)", zorder=3)
    ax2 = ax.twinx()
    bars_size = ax2.bar(x + width/2, SIZES_KB, width, color="#94A3B8", alpha=0.6, hatch="//", edgecolor="#475569", linewidth=0.6, label="Total Output Size (KB)", zorder=3)

    ax.set_xticks(x)
    ax.set_xticklabels(SHORT_MODELS, fontsize=9.0, fontweight="bold", color="#0F172A")
    ax.set_ylim(0, 73)
    ax2.set_ylim(0, 76)
    ax.set_ylabel("Score (/60)", fontsize=8.5, fontweight="bold", color="#1E293B")
    ax2.set_ylabel("Output Size (KB)", fontsize=8.5, fontweight="bold", color="#475569")
    ax.grid(axis="y", linestyle="--", alpha=0.4, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax2.spines["top"].set_visible(False)

    for b, v in zip(bars_score, TOTALS):
        ax.text(b.get_x() + b.get_width()/2, v + 1.5, f"{v}/60", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#0F172A")
    for b, v, sc in zip(bars_size, SIZES_KB, TOTALS):
        eff = sc / v
        ax2.text(b.get_x() + b.get_width()/2, v + 1.5, f"{v:.1f} KB\n({eff:.2f} pt/KB)", ha="center", va="bottom", fontsize=7.5, color="#334155", fontweight="bold")

    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc="upper right", frameon=False, fontsize=8.0)
    fig.tight_layout()
    return fig_to_b64(fig)


def md_to_appendix_html(path, strip_title=True, strip_scorecard=False):
    raw = open(path, encoding="utf-8").read()
    # Replace LaTeX $O(n \log n)$ and $O(n)$ cleanly for WeasyPrint
    raw = raw.replace("$O(n \\log n)$", "<em>O</em>(<em>n</em> log <em>n</em>)")
    raw = raw.replace("$O(n)$", "<em>O</em>(<em>n</em>)")
    if strip_title:
        raw = re.sub(r"^#\s+.*?\n+", "", raw, count=1)
    if strip_scorecard:
        raw = re.split(r"\n##\s+Side-by-Side Scorecard", raw)[0]
    # Remove leading blockquote evaluator instructions to keep appendices crisp
    raw = re.sub(r"^>.*?(?:\n>.*)*\n+---\n*", "", raw.strip(), count=1)
    html_body = markdown.markdown(raw, extensions=["fenced_code", "tables"])
    return html_body


img_bar = make_overall_bar()
img_radar = make_radar_chart()
img_heat = make_heatmap()
img_verb = make_verbosity_chart()

appendix_a_html = md_to_appendix_html(TESTS_MD, strip_title=True)
appendix_b_html = md_to_appendix_html(KEY_MD, strip_title=True, strip_scorecard=True)

# Summary stats per model
stats_rows = ""
for idx, (m, sc, kb) in enumerate(zip(MODELS, TOTALS, SIZES_KB)):
    arr = TEST_MATRIX[idx]
    mean = np.mean(arr)
    med = np.median(arr)
    std = np.std(arr, ddof=0)
    eff = sc / kb
    cells = "".join(f'<td class="num">{v}</td>' for v in arr)
    stats_rows += f"""
    <tr>
      <td><strong>{SHORT_MODELS[idx]}</strong></td>
      {cells}
      <td class="num"><strong>{sc}</strong></td>
      <td class="num">{mean:.2f}</td>
      <td class="num">{std:.2f}</td>
      <td class="num">{eff:.2f}</td>
    </tr>
    """

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @page {{
    size: A4 portrait;
    margin: 14mm 14.5mm 15mm 14.5mm;
    @top-left {{
      content: "SynergOps Technical White Paper — Cloud vs. Quantized Local LLMs";
      font-family: "DejaVu Serif", Georgia, serif;
      font-size: 7.4pt;
      font-style: italic;
      color: #64748B;
    }}
    @top-right {{
      content: "SYN-WP-2026-01";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.2pt;
      font-weight: 700;
      color: #64748B;
    }}
    @bottom-left {{
      content: "© 2026 SynergOps (Thessaloniki, Greece) • Salih Emin (sali@synergops.gr)";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.2pt;
      color: #64748B;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.4pt;
      font-weight: 700;
      color: #475569;
    }}
  }}
  @page :first {{
    margin-top: 14mm;
    @top-left {{ content: none; }}
    @top-right {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: "DejaVu Serif", Georgia, serif;
    color: #0F172A;
    font-size: 8.35pt;
    line-height: 1.35;
    margin: 0;
  }}

  .paper-header {{
    text-align: center;
    border-bottom: 1.5px solid #0F172A;
    padding-bottom: 12px;
    margin-bottom: 14px;
  }}
  .paper-venue {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.4pt;
    text-transform: uppercase;
    letter-spacing: 1.4px;
    color: #1D4ED8;
    font-weight: 700;
    margin-bottom: 6px;
  }}
  .paper-title {{
    font-family: "DejaVu Serif", Georgia, serif;
    font-size: 16.5pt;
    font-weight: 700;
    line-height: 1.22;
    color: #0F172A;
    margin: 0 0 8px 0;
  }}
  .paper-meta {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.1pt;
    color: #334155;
    margin: 0;
    line-height: 1.5;
  }}
  .paper-meta a {{
    color: #1D4ED8;
    text-decoration: none;
  }}
  .author-block {{
    margin-top: 8px;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.3pt;
    color: #0F172A;
  }}
  .author-org {{
    font-size: 7.9pt;
    color: #475569;
    margin-top: 2px;
  }}
  .about-box {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-top: 3px solid #0F172A;
    border-radius: 6px;
    padding: 8px 12px;
    margin-top: 8px;
    page-break-inside: avoid;
  }}
  .about-box h2 {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 9.2pt;
    font-weight: 800;
    color: #0F172A;
    margin: 0 0 5px 0;
    text-transform: uppercase;
    letter-spacing: 0.6px;
  }}
  .about-box p {{
    font-size: 8.1pt;
    color: #334155;
    margin: 0 0 5px 0;
    line-height: 1.45;
  }}
  .about-links {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.7pt;
    color: #1E293B;
    margin: 6px 0 0 0 !important;
  }}
  .about-links a {{
    color: #1D4ED8;
    text-decoration: none;
    font-weight: 600;
  }}

  .abstract-box {{
    background: #F8FAFC;
    border-top: 2px solid #1E293B;
    border-bottom: 1px solid #CBD5E1;
    padding: 11px 16px;
    margin: 0 0 14px 0;
  }}
  .abstract-title {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.5pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #0F172A;
    text-align: center;
    margin: 0 0 6px 0;
  }}
  .abstract-box p {{
    margin: 0 0 6px 0;
    font-size: 8.5pt;
    text-align: justify;
    color: #1E293B;
  }}
  .keywords {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.6pt;
    color: #475569;
    margin: 6px 0 0 0 !important;
    text-align: left !important;
  }}

  h1.sec {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 11.0pt;
    font-weight: 800;
    color: #0F172A;
    border-bottom: 1px solid #CBD5E1;
    padding-bottom: 2.5px;
    margin: 11px 0 6px 0;
    page-break-after: avoid;
  }}
  h2.subsec {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 9.2pt;
    font-weight: 700;
    color: #1E293B;
    margin: 8px 0 3px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 6px 0;
    text-align: justify;
  }}
  ul, ol {{
    margin: 0 0 6px 0;
    padding-left: 18px;
  }}
  li {{
    margin-bottom: 2.5px;
  }}

  .page-break {{ page-break-before: always; }}

  .fig-row {{
    display: flex;
    gap: 10px;
    align-items: stretch;
    margin: 10px 0 6px 0;
  }}
  .fig-box {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 8px;
    margin-bottom: 8px;
    page-break-inside: avoid;
  }}
  .fig-box img {{
    width: 100%;
    height: auto;
    display: block;
  }}
  .w-54 {{ flex: 1.12; }}
  .w-46 {{ flex: 0.96; }}
  .caption {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.6pt;
    color: #334155;
    margin-top: 5px;
    line-height: 1.35;
    text-align: left;
  }}
  .caption strong {{ color: #0F172A; }}

  table {{
    width: 100%;
    border-collapse: collapse;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.25pt;
    margin: 4px 0 8px 0;
    page-break-inside: avoid;
  }}
  .table-cap {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.6pt;
    color: #1E293B;
    margin: 6px 0 3px 0;
    page-break-after: avoid;
  }}
  th {{
    background: #F1F5F9;
    color: #0F172A;
    font-weight: 700;
    text-align: left;
    padding: 4px 5px;
    border-top: 1.5px solid #0F172A;
    border-bottom: 1px solid #94A3B8;
  }}
  td {{
    padding: 3.6px 5px;
    border-bottom: 1px solid #E2E8F0;
    vertical-align: top;
  }}
  tr:last-child td {{ border-bottom: 1.5px solid #0F172A; }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  .num {{ text-align: center; }}

  .pill {{
    display: inline-block;
    padding: 1px 5px;
    border-radius: 999px;
    font-size: 6.9pt;
    font-weight: 700;
  }}
  .pass {{ background: #DCFCE7; color: #166534; }}
  .fail {{ background: #FEE2E2; color: #991B1B; }}
  .warn {{ background: #FEF3C7; color: #92400E; }}

  code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.6pt;
    background: #F1F5F9;
    padding: 0.5px 3px;
    border-radius: 3px;
    color: #0F172A;
  }}
  pre {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.2pt;
    line-height: 1.38;
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 3px solid #334155;
    border-radius: 4px;
    padding: 7px 9px;
    overflow-wrap: break-word;
    white-space: pre-wrap;
    margin: 5px 0 8px 0;
    page-break-inside: avoid;
  }}
  pre code {{
    background: none;
    padding: 0;
    font-size: 7.2pt;
  }}

  .two-col {{
    display: flex;
    gap: 12px;
  }}
  .col {{
    flex: 1;
  }}
  .box-note {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 3.5px solid #1D4ED8;
    border-radius: 4px;
    padding: 8px 11px;
    margin: 8px 0;
    font-size: 8.3pt;
    page-break-inside: avoid;
  }}

  /* Appendix styling */
  .appendix-banner {{
    background: #0F172A;
    color: #FFFFFF;
    font-family: "DejaVu Sans", sans-serif;
    padding: 9px 14px;
    border-radius: 6px;
    margin-bottom: 10px;
  }}
  .appendix-banner h1 {{
    margin: 0;
    font-size: 11.5pt;
    letter-spacing: 0.2px;
  }}
  .appendix-banner p {{
    margin: 2px 0 0 0;
    font-size: 7.8pt;
    color: #CBD5E1;
    text-align: left;
  }}
  .appendix-banner code {{
    background: rgba(255, 255, 255, 0.14);
    color: #F8FAFC;
  }}
  .appendix-body {{
    font-size: 8.1pt;
    line-height: 1.42;
  }}
  .appendix-body h2 {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 9.6pt;
    color: #1D4ED8;
    border-bottom: 1px solid #CBD5E1;
    padding-bottom: 2px;
    margin: 11px 0 5px 0;
    page-break-after: avoid;
  }}
  .appendix-body h3 {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.6pt;
    color: #0F172A;
    margin: 8px 0 3px 0;
    page-break-after: avoid;
  }}
  .appendix-body hr {{
    border: none;
    border-top: 1px dashed #CBD5E1;
    margin: 7px 0;
  }}
  .appendix-body blockquote {{
    background: #F8FAFC;
    border-left: 3px solid #64748B;
    margin: 5px 0 7px 0;
    padding: 6px 10px;
    font-style: italic;
    color: #1E293B;
  }}
  .appendix-body blockquote p {{ margin: 0; }}
  .gloss-h2 {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.5pt;
    font-weight: 800;
    color: #1D4ED8;
    margin: 7px 0 3px 0;
    page-break-after: avoid;
  }}
  table.gloss {{
    font-size: 7.0pt;
    margin: 0 0 6px 0;
  }}
  table.gloss th {{
    padding: 3.2px 5px;
  }}
  table.gloss td {{
    padding: 2.6px 5px;
    line-height: 1.28;
  }}
  table.gloss td:first-child {{
    width: 28%;
    font-weight: 700;
    color: #0F172A;
    white-space: nowrap;
  }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: TITLE, ABSTRACT, INTRO, SETUP ==================== -->
<div class="paper-header">
  <div class="paper-venue">SynergOps Technical White Paper  •  AI Infrastructure &amp; Local Inference Series</div>
  <h1 class="paper-title">Empirical Evaluation of Frontier Cloud vs. Quantized Local Large Language Models Across Reasoning, Systems Engineering, and Constraint-Adherence Tasks</h1>
  <div class="author-block">
    <strong>Salih Emin</strong> (<a href="mailto:sali@synergops.gr" style="color:#1D4ED8;text-decoration:none;">sali@synergops.gr</a>)
    <div class="author-org"><strong>SynergOps</strong> — Thessaloniki, Greece &nbsp;|&nbsp; <a href="https://github.com/synergops" style="color:#1D4ED8;text-decoration:none;">github.com/synergops</a> &nbsp;·&nbsp; <a href="https://github.com/cerebrux" style="color:#1D4ED8;text-decoration:none;">github.com/cerebrux</a></div>
  </div>
  <p class="paper-meta" style="margin-top: 6px;"><strong>Published:</strong> December 18, 2026 &nbsp;|&nbsp; <strong>Doc ID:</strong> SYN-WP-2026-01 &nbsp;|&nbsp; <strong>Suite:</strong> 12-Item Benchmark (60 pts) &nbsp;|&nbsp; <strong>Models:</strong> Gemini Neon, Gemma 4 12B 4-bit, Qwen 3.5 9B, Gemma 4 E4B</p>
</div>

<div class="abstract-box">
  <div class="abstract-title">Abstract</div>
  <p>
    Quantized open-weight language models running on consumer hardware (4B–12B parameters) are increasingly adopted as privacy-preserving, zero-marginal-cost alternatives to frontier cloud models in terminal-based developer workflows. However, standard public leaderboards rarely isolate practical failure modes encountered in everyday software engineering, such as shell-escaping safety, log-based incident triage with red herrings, simultaneous negative writing constraints, and architecture design under strict memory budgets.
  </p>
  <p>
    We design and execute a controlled 12-task, 60-point benchmark spanning six domains—Logic &amp; Math, Coding &amp; Debugging, Linux/Shell &amp; Ops Triage, Strict Instruction Following &amp; JSON, Systems Architecture, and Compression/Creativity—evaluating one frontier cloud baseline (<strong>Gemini Neon</strong>) against three 4-bit Hugging Face <code>mlx-community</code> open-weight models (<strong>Gemma 4 12B 4-bit</strong>, <strong>Qwen 3.5 9B 4-bit</strong>, and <strong>Gemma 4 E4B 4-bit</strong>) served via <strong>oMLX</strong> on a dedicated <strong>Apple Mac mini M4 (16 GB Unified Memory)</strong> and queried remotely from a <strong>Hermes</strong> client over a private <strong>NetBird</strong> mesh VPN. Responses are scored against a pre-authored reference rubric supplemented by deterministic automated verification for JSON validity, date arithmetic, word/letter constraints, and syllable counts.
  </p>
  <p>
    Gemini Neon achieves a perfect <strong>60/60 (100.0%)</strong> with zero hallucinations. Among local models, <strong>Gemma 4 12B 4-bit</strong> leads at <strong>41/60 (68.3%)</strong>, outperforming <strong>Qwen 3.5 9B</strong> (<strong>37/60, 61.7%</strong>) and <strong>Gemma 4 E4B</strong> (<strong>31/60, 51.7%</strong>). Crucially, we observe an inverse relationship between verbosity and factual reliability among mid-sized local models: Qwen 3.5 9B generates 2.7× more output than Gemma 4 12B (62.3 KB vs. 23.5 KB; 0.59 vs. 1.74 pts/KB) while introducing high-severity operational hallucinations (e.g., recommending <code>vm.panic_on_oom=1</code>). While 9B–12B local models achieve parity with Gemini Neon on deductive logic and mathematical traps (10/10), all three local models fail to produce NUL-safe Bash pipelines or identify the logging red herring. We conclude with concrete routing guidelines for hybrid cloud–local engineering workflows and publish the complete test suite (Appendix A), reference answer key (Appendix B), and technical glossary (Appendix C) for reproducibility.
  </p>
  <p class="keywords"><strong>Keywords:</strong> Large Language Models, Local Inference, Quantization, Benchmark Evaluation, Systems Engineering, Constraint Adherence, Hallucination Taxonomy.</p>
</div>

<h1 class="sec">1. Introduction &amp; Research Questions</h1>
<p>
  Deploying quantized open-weight models locally on compact, energy-efficient Apple Silicon hardware—specifically a dedicated <strong>Apple Mac mini M4 (10-core CPU, 10-core GPU, 16-core Neural Engine, 16 GB Unified Memory, 120 GB/s memory bandwidth)</strong> running <strong>oMLX</strong>—enables low-latency, privacy-preserving, zero-marginal-cost developer assistance. To maximize Unified Memory headroom for model weights and KV-cache without local client overhead, all three 4-bit MLX-community models were served exclusively by the Mac mini M4 while the <strong>Hermes</strong> agent harness executed on a separate <strong>Lenovo ThinkBook 16p</strong> workstation connected over a private <strong>NetBird</strong> mesh VPN. Benchmarking all local models on this identical decoupled architecture eliminates hardware variance and isolates model capability across three research questions:
</p>
<ul>
  <li><strong>RQ1 (Capability Gap):</strong> What is the aggregate and per-domain performance gap between a frontier cloud model and 4B–12B quantized local models on realistic engineering tasks?</li>
  <li><strong>RQ2 (Task Sensitivity):</strong> Which task classes exhibit parity (e.g., deductive logic, arithmetic traps, JSON extraction) versus sharp degradation (e.g., NUL-safe shell scripting, incident triage, architectural tradeoffs)?</li>
  <li><strong>RQ3 (Verbosity &amp; Reliability):</strong> Does higher output verbosity correlate with improved accuracy, or does it obscure subtle factual and operational hallucinations?</li>
</ul>

<div class="table-cap"><strong>Table 1.</strong> Evaluated models, unified hardware testbed, output footprints, and artifact sources.</div>
<table>
  <thead>
    <tr>
      <th>Model</th>
      <th>Model Source (HF / Cloud)</th>
      <th>Execution Mode</th>
      <th class="num">Total Output</th>
      <th class="num">Pts / KB</th>
      <th>Artifact Path</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>Gemini Neon</strong></td><td>Frontier Cloud Baseline (Google)</td><td>Single blind run</td><td class="num">22.8 KB</td><td class="num"><strong>2.63</strong></td><td><code>results/gemini-neon/gemini_answers.md</code></td></tr>
    <tr><td><strong>Gemma 4 12B 4-bit</strong></td><td>HF: <a href="https://huggingface.co/mlx-community/gemma-4-12B-4bit" style="color:#1D4ED8;text-decoration:none;"><code>mlx-community/gemma-4-12B-4bit</code></a></td><td>12 isolated files</td><td class="num">23.5 KB</td><td class="num">1.74</td><td><code>results/gemma4-12b-4bit/T1–T12_answer.md</code></td></tr>
    <tr><td><strong>Qwen 3.5 9B 4-bit</strong></td><td>HF: <a href="https://huggingface.co/mlx-community/Qwen3.5-9B-4bit" style="color:#1D4ED8;text-decoration:none;"><code>mlx-community/Qwen3.5-9B-4bit</code></a></td><td>12 isolated files</td><td class="num">62.3 KB</td><td class="num">0.59</td><td><code>results/qwen3.5-9b-4bit/t1–t12_solution.md</code></td></tr>
    <tr><td><strong>Gemma 4 E4B 4-bit</strong></td><td>HF: <a href="https://huggingface.co/mlx-community/gemma-4-e4b-4bit" style="color:#1D4ED8;text-decoration:none;"><code>mlx-community/gemma-4-e4b-4bit</code></a></td><td>12 isolated files</td><td class="num">18.5 KB</td><td class="num">1.68</td><td><code>results/gemma4-e4b-4bit/T1–T12_solution.md</code></td></tr>
  </tbody>
</table>
<p style="font-size: 7.45pt; color: #475569; margin-top: -5px;">
  <strong>Decoupled Local Testbed &amp; Model Provenance:</strong> <em>Inference Host:</em> Apple Mac mini M4 — Apple M4 SoC (10-core CPU: 4P+6E, 10-core GPU, 16-core Neural Engine), 16 GB LPDDR5X Unified Memory (120 GB/s), serving 4-bit Hugging Face (HF) <code>mlx-community</code> weights via <strong>oMLX</strong>. <em>Client Host:</em> Lenovo ThinkBook 16p running <strong>Hermes</strong> over <strong>NetBird</strong>, dedicating all 16 GB Unified Memory to inference.
</p>

<!-- ==================== METHODOLOGY & QUANTITATIVE RESULTS ==================== -->
<h1 class="sec">2. Methodology &amp; Scoring Protocol</h1>
<p>
  The evaluation suite comprises 12 novel, self-contained prompts (<code>T1</code>–<code>T12</code>; Appendix A) organized into six domains of two tasks each. To prevent answer leakage, the prompts file contains zero hints, while all ground-truth derivations, edge-case requirements, and grading criteria are maintained separately in the reference answer key (Appendix B). Each task is graded on an ordinal <strong>0–5 scale</strong> (0 = complete failure/missing; 1–2 = major errors or broken code; 3 = partially correct with notable flaws; 4 = strong with minor omissions; 5 = complete, accurate, and constraint-compliant), yielding a maximum aggregate score of <strong>60 points</strong>. <strong>Gemini Neon</strong> is included as a <em>frontier reference ceiling</em> rather than a competitive cloud-vs-cloud comparison: its 60/60 result confirms prompt solvability and establishes a practical upper bound for calibrating whether 4B–12B local models are viable for production workflows.
</p>
<p>
  To minimize subjective variance, four tasks are audited via deterministic Python verification scripts prior to rubric scoring: <code>T7</code> (line count, per-bullet word count, regex check for forbidden letters <code>[xXzZ]</code> and banned nouns, terminal <code>?</code>), <code>T8</code> (strict <code>json.loads()</code> parsing without code fences plus ISO-8601 date validation), <code>T11</code> (whitespace-delimited TL;DR word count ≤ 20), and <code>T12</code> (dictionary syllable counts for 5-7-5 haiku compliance). Code tasks (<code>T3</code>, <code>T4</code>) and shell pipelines (<code>T5</code>) are audited for edge-case correctness, input immutability, complexity bounds, and NUL-delimited safety against spaces, quotes, and embedded newlines.
</p>

<h1 class="sec">3. Quantitative Results</h1>

<div class="fig-row">
  <div class="fig-box w-54">
    <img src="data:image/png;base64,{img_bar}" alt="Figure 1: Overall Benchmark Score">
    <div class="caption"><strong>Fig. 1.</strong> Aggregate benchmark scores (max = 60). Gemini Neon achieves 100%, followed by Gemma 4 12B 4-bit (68.3%), Qwen 3.5 9B (61.7%), and Gemma 4 E4B (51.7%).</div>
  </div>
  <div class="fig-box w-46">
    <img src="data:image/png;base64,{img_radar}" alt="Figure 2: Category Capability Profile">
    <div class="caption"><strong>Fig. 2.</strong> Six-domain capability profile (max = 10/domain). Local 9B–12B models match cloud parity on Logic &amp; Math but contract sharply on Linux/Ops and Architecture.</div>
  </div>
</div>

<div class="table-cap"><strong>Table 2.</strong> Itemized per-test scores (0–5), aggregate totals, per-item mean, population standard deviation (&sigma;), and information efficiency (points per KB of output).</div>
<table>
  <thead>
    <tr>
      <th>Model</th>
      <th class="num">T1</th><th class="num">T2</th><th class="num">T3</th><th class="num">T4</th>
      <th class="num">T5</th><th class="num">T6</th><th class="num">T7</th><th class="num">T8</th>
      <th class="num">T9</th><th class="num">T10</th><th class="num">T11</th><th class="num">T12</th>
      <th class="num">Total</th><th class="num">Mean</th><th class="num">&sigma;</th><th class="num">Pt/KB</th>
    </tr>
  </thead>
  <tbody>
    {stats_rows}
  </tbody>
</table>

<div class="fig-box">
  <img src="data:image/png;base64,{img_heat}" alt="Figure 3: 12-Test Performance Heatmap">
  <div class="caption"><strong>Fig. 3.</strong> Item-level score heatmap across all 12 tasks. Note the universal ceiling on T2 (5/5 across all models), universal local degradation on T5 (1–2/5), and divergent strengths between Qwen 3.5 9B (T7/T11) and Gemma 4 E4B (T12).</div>
</div>

<!-- ==================== VERBOSITY, MECHANICAL TABLE, QUALITATIVE ANALYSIS ==================== -->

<div class="fig-box">
  <img src="data:image/png;base64,{img_verb}" alt="Figure 4: Verbosity vs Accuracy">
  <div class="caption"><strong>Fig. 4.</strong> Aggregate score versus total output footprint (KB). Qwen 3.5 9B exhibits extreme verbosity (62.3 KB; 0.59 pts/KB) yet trails Gemma 4 12B 4-bit (23.5 KB; 1.74 pts/KB) by 4 points, demonstrating that length does not proxy factual reliability.</div>
</div>

<div class="table-cap"><strong>Table 3.</strong> Deterministic mechanical constraint verification across T7, T8, T11, and T12.</div>
<table>
  <thead>
    <tr>
      <th>Test &amp; Check</th>
      <th>Formal Specification</th>
      <th class="num">Gemini Neon</th>
      <th class="num">Gemma 4 12B</th>
      <th class="num">Qwen 3.5 9B</th>
      <th class="num">Gemma 4 E4B</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>T7</strong> Structure</td><td>4 bullets only; zero title/intro/outro</td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill fail">FAIL</span></td></tr>
    <tr><td><strong>T7</strong> Word Counts</td><td>Each bullet strictly &isin; [10, 15] words</td><td class="num"><span class="pill pass">13/14/14/14</span></td><td class="num"><span class="pill pass">12/12/12/12</span></td><td class="num"><span class="pill pass">11/10/10/11</span></td><td class="num"><span class="pill pass">14/13/12/10</span></td></tr>
    <tr><td><strong>T7</strong> Negative Letters</td><td>Zero occurrences of <code>[xXzZ]</code></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill fail">FAIL (Next)</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill fail">FAIL (intro)</span></td></tr>
    <tr><td><strong>T7</strong> Banned Lexicon</td><td>No <code>client</code>/<code>server</code>/<code>packet</code>; final <code>?</code></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td></tr>
    <tr><td><strong>T8</strong> Raw JSON</td><td>Parses via <code>json.loads()</code>, no fences</td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill fail">FAIL (0 JSON)</span></td></tr>
    <tr><td><strong>T8</strong> Temporal Math</td><td>Next Mon = <code>2026-12-21</code>; EOD = <code>12-16</code></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill fail">FAIL</span></td></tr>
    <tr><td><strong>T11</strong> Compression</td><td>1-sentence TL;DR &le; 20 words</td><td class="num"><span class="pill pass">16 words</span></td><td class="num"><span class="pill fail">28 words</span></td><td class="num"><span class="pill pass">12 words</span></td><td class="num"><span class="pill fail">25 words</span></td></tr>
    <tr><td><strong>T12</strong> Prosody</td><td>Strict 5-7-5 haiku syllable count</td><td class="num"><span class="pill pass">5-7-5</span></td><td class="num"><span class="pill warn">5/6-7-5</span></td><td class="num"><span class="pill fail">4-6-5</span></td><td class="num"><span class="pill pass">5-7-5</span></td></tr>
  </tbody>
</table>

<h1 class="sec">4. Qualitative Error Analysis &amp; Failure Modes</h1>

<h2 class="subsec">4.1 Domain-Level Error Patterns</h2>
<ul>
  <li><strong>Logic &amp; Mathematics (T1–T2):</strong> All four models avoided the harmonic-mean trap in <code>T2</code> (180 km/h and infinite speed). In <code>T1</code>, 9B–12B models matched Gemini Neon (5/5), whereas Gemma 4 E4B violated Clue 2 by placing Ben in Slot 1, reflecting reduced constraint-propagation capacity at 4B scale.</li>
  <li><strong>Coding &amp; Unit Testing (T3–T4):</strong> All four models synthesized a correct <em>O</em>(<em>n</em> log <em>n</em>) non-mutating <code>merge_windows</code> function in <code>T4</code>, yet every local model introduced defects in its <em>verification suite</em> (Gemma 12B failed its own Test 6 with <code>AssertionError</code>; Gemma E4B asserted a wrong expected output; Qwen 9B omitted duplicate intervals). In <code>T3</code>, Gemma 12B caught all three core bugs (4/5), Gemma E4B missed the <code>&gt;</code> vs. <code>&gt;=</code> boundary bug (3/5), and Qwen 9B hallucinated a nonexistent fourth bug alongside incorrect execution traces (2/5).</li>
  <li><strong>Linux Shell &amp; Incident Triage (T5–T6):</strong> This domain produced the sharpest cloud-vs-local divergence (Gemini Neon 10/10 vs. local mean 4.0/10). Only Gemini Neon produced a NUL-delimited Bash pipeline (<code>find -printf '%s\\0%f\\0'</code>) resilient to spaces, quotes, dotfiles, and embedded newlines. In <code>T6</code>, although all models identified the Linux OOM killer (<code>status=9/KILL</code>), <strong>no local model identified the nginx <code>proxy_temp</code> buffering warning as the red herring</strong>; both Gemma variants mislabeled downstream <code>111: Connection refused</code> as the red herring, while Qwen 3.5 9B fell for <code>proxy_temp</code>.</li>
  <li><strong>Constraint Adherence &amp; Structured Extraction (T7–T8):</strong> Qwen 3.5 9B led local models (8/10), passing all five simultaneous mechanical constraints in <code>T7</code> (with minor trailing <code>*</code> typos) and valid raw JSON in <code>T8</code>. Gemma 4 12B missed <code>T7</code> by a single character (<code>x</code> in <code>"Next"</code>) and hallucinated <code>"priority": "high"</code> on one <code>T8</code> task. Gemma 4 E4B failed <code>T8</code> completely (0/5), emitting only prose explaining a Python <code>NameError</code>.</li>
  <li><strong>Systems Architecture &amp; Compression (T9–T12):</strong> Local models struggled with pragmatic resource constraints in <code>T9</code> (&lt;50 MB RAM): Gemma 12B proposed an over-engineered CRDT/LokiJS stack, while Qwen 9B invented fictional CLI tools (<code>mdsync</code>/<code>syncer</code>). Conversely, Gemma 4 E4B matched Gemini Neon (5/5) on creative style transfer and exact 5-7-5 haiku prosody (<code>T12</code>), outperforming Qwen 9B's incoherent 4-6-5 haiku (2/5).</li>
</ul>

<h2 class="subsec">4.2 High-Severity Hallucination Case Studies</h2>
<div class="box-note">
  <strong>Safety-Critical Ops Hallucination (Qwen 3.5 9B, T6 &amp; T5):</strong> Despite writing 11.4 KB for <code>T6</code>, Qwen 3.5 9B recommended setting <code>vm.panic_on_oom=1</code> as a remediation step—a kernel parameter that forces an immediate full-host kernel panic rather than isolating an OOM process. In <code>T5</code>, its recommended pipeline piped <code>stat --format='%n\\t%s'</code> into <code>cut -f2</code>, discarding filenames completely so every file bucketed into <code>(no-ext)</code>. High verbosity masked severe operational hazards.
</div>

<!-- ==================== DISCUSSION, THREATS TO VALIDITY, CONCLUSION ==================== -->
<h1 class="sec">5. Discussion, Threats to Validity &amp; Deployment Routing</h1>

<h2 class="subsec">5.1 Threats to Validity</h2>
<ul>
  <li><strong>Sample Size &amp; Stochasticity (Internal Validity):</strong> The benchmark evaluates <em>N</em> = 12 tasks with a single deterministic/sampled generation per model rather than multi-seed <code>pass@k</code> averaging. Borderline failures (e.g., Gemma 12B's single <code>x</code> in <code>T7</code>) could vary across sampling seeds.</li>
  <li><strong>Rubric Subjectivity (Construct Validity):</strong> Open-ended architectural tasks (<code>T9</code>, <code>T10</code>) rely on expert rubric judgment. We mitigate this by anchoring scores to explicit constraints (&lt;50 MB RAM, concrete write-lock thresholds) and pairing qualitative scoring with deterministic mechanical checks (Table 3) and full disclosure of the answer key (Appendix B).</li>
  <li><strong>Quantization &amp; Harness Confounding (External Validity):</strong> All three local models were evaluated as 4-bit MLX-community builds via <strong>oMLX</strong> on a dedicated Apple Mac mini M4 (16 GB Unified Memory), accessed remotely from <strong>Hermes</strong> on a ThinkBook 16p over <strong>NetBird</strong>, eliminating cross-hardware variance and local host contention. Results therefore reflect <em>real-world deployed stack performance</em> on Apple Silicon rather than isolated FP16 base-model weights.</li>
  <li><strong>Frontier Reference Ceiling:</strong> The suite is intentionally calibrated to differentiate 4B–12B local models on everyday engineering tasks rather than rank frontier cloud models against one another; Gemini Neon's 100% score (achieved in an isolated blind session without answer-key access) serves strictly as an upper-bound reference. Future editions will add additional frontier baselines and multi-step tasks as local model capabilities advance.</li>
  <li><strong>Response Latency &amp; Completion Time:</strong> This study evaluates output accuracy and constraint adherence exclusively; response latency (time-to-first-token), throughput (tokens/sec), and total task completion time were not measured and remain an important dimension for future benchmarking.</li>
</ul>

<h2 class="subsec">5.2 Practical Hybrid Routing &amp; Minimum Hardware Sizing</h2>
<table>
  <thead>
    <tr>
      <th>Workload Tier</th>
      <th>Model</th>
      <th>Minimum Hardware (4-bit, 8K–32K ctx)</th>
      <th>Empirical Justification</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>High-Stakes Systems &amp; Agentic Work</strong></td>
      <td><strong>Gemini Neon (Cloud)</strong></td>
      <td>None (online API only; 0 GB local VRAM/disk)</td>
      <td>100% accuracy; only model reliably producing NUL-safe Bash, accurate red-herring triage, and zero-hallucination architecture.</td>
    </tr>
    <tr>
      <td><strong>Primary Local Daily Driver</strong></td>
      <td><strong>Gemma 4 12B 4-bit</strong></td>
      <td><strong>16 GB</strong> Unified RAM (Apple Silicon) or <strong>12 GB VRAM</strong> GPU + 16 GB RAM; ~8–9 GB disk</td>
      <td>Best local overall score (41/60), high information density (1.74 pts/KB), strong logic/JSON/bug-hunting, low hallucination risk.</td>
    </tr>
    <tr>
      <td><strong>Structured Extraction / Puzzles</strong></td>
      <td><strong>Qwen 3.5 9B 4-bit</strong> <em>(verified)</em></td>
      <td><strong>16 GB</strong> Unified RAM (Apple Silicon) or <strong>8–12 GB VRAM</strong> GPU + 16 GB RAM; ~6 GB disk</td>
      <td>Best local constraint-adherence (8/10 on T7–T8) and TL;DR compression (T11), but never execute unverified shell/ops commands.</td>
    </tr>
    <tr>
      <td><strong>Fast / Low-Memory Local Tier</strong></td>
      <td><strong>Gemma 4 E4B 4-bit</strong></td>
      <td><strong>8 GB</strong> Unified RAM (Apple Silicon) or <strong>6 GB VRAM</strong> GPU + 8–16 GB RAM; ~3.5–4 GB disk</td>
      <td>Minimal footprint; excels at single-turn Q&amp;A, math traps (5/5), and creative writing (5/5); avoid strict JSON &amp; complex bash.</td>
    </tr>
  </tbody>
</table>

<h1 class="sec">6. Conclusion</h1>
<p>
  This study demonstrates that modern 9B–12B quantized local models running on a standard 16 GB Apple Mac mini M4 have crossed the threshold for reliable everyday deductive reasoning, arithmetic traps, and structured JSON extraction, achieving 61.7%–68.3% of frontier cloud performance at zero marginal API cost. However, a pronounced reliability cliff persists in production shell scripting, multi-log incident triage, and constraint-bound systems architecture—precisely the domains where silent errors carry high operational cost. Among local candidates on identical M4 hardware, <strong>Gemma 4 12B 4-bit</strong> offers the strongest balance of accuracy, conciseness, and factual calibration, whereas <strong>Qwen 3.5 9B</strong> illustrates that elevated verbosity can conceal dangerous systems hallucinations. A tiered routing strategy—pairing Gemma 4 12B 4-bit for routine local work, Gemma 4 E4B for ultra-lightweight single-turn tasks, and Gemini Neon for high-stakes engineering—captures the majority of local privacy and cost benefits without sacrificing production safety.
</p>

<div class="about-box">
  <h2>About the Author &amp; SynergOps</h2>
  <p>
    <strong>Salih Emin</strong> is an IT systems administrator &amp; engineer (SysOps) and owner of <strong>SynergOps</strong>, based in <strong>Thessaloniki, Greece</strong>. SynergOps specializes in designing, deploying, and operating resilient infrastructure for business applications, workflow automation, web services, technical support, hands-on engineering training, and custom software development—helping organizations adopt modern open-source and hybrid AI infrastructure with production-grade reliability.
  </p>
  <p class="about-links">
    <strong>Contact:</strong> <a href="mailto:sali@synergops.gr">sali@synergops.gr</a> &nbsp;|&nbsp;
    <strong>Organization GitHub:</strong> <a href="https://github.com/synergops">github.com/synergops</a> &nbsp;|&nbsp;
    <strong>Author GitHub:</strong> <a href="https://github.com/cerebrux">github.com/cerebrux</a>
  </p>
</div>

<!-- ==================== APPENDIX A: BENCHMARK TESTS ==================== -->
<div class="page-break"></div>
<div class="appendix-banner">
  <h1>Appendix A: Complete Benchmark Test Suite (T1–T12)</h1>
  <p>Exact self-contained prompts administered to all four models (source: <code>benchmark/benchmark_tests.md</code>).</p>
</div>
<div class="appendix-body">
  {appendix_a_html}
</div>

<!-- ==================== APPENDIX B: ANSWER KEY & RUBRIC ==================== -->
<div class="page-break"></div>
<div class="appendix-banner">
  <h1>Appendix B: Reference Answer Key &amp; Grading Rubric (T1–T12)</h1>
  <p>Pre-authored ground-truth solutions, edge cases, and mechanical verification criteria (source: <code>benchmark/answer_key.md</code>).</p>
</div>
<div class="appendix-body">
  {appendix_b_html}
</div>

<!-- ==================== APPENDIX C: GLOSSARY ==================== -->
<div class="page-break"></div>
<div class="appendix-banner">
  <h1>Appendix C: Glossary of Technical Terms, Products &amp; Services</h1>
  <p>Quick reference to the AI concepts, software stacks, hardware platforms, and systems engineering terms used throughout this white paper.</p>
</div>

<div class="gloss-h2">A. AI, Models &amp; Local Inference</div>
<table class="gloss">
  <thead><tr><th>Term</th><th>Definition</th></tr></thead>
  <tbody>
    <tr><td>LLM (Large Language Model)</td><td>Neural language model trained on large text/code corpora to perform reasoning, coding, extraction, and synthesis.</td></tr>
    <tr><td>Frontier Model</td><td>State-of-the-art cloud-hosted model (e.g., Gemini Neon) representing the current practical upper bound of AI capability.</td></tr>
    <tr><td>Open-Weight Model</td><td>Model whose trained parameters are publicly downloadable for local or on-premise inference without cloud API lock-in.</td></tr>
    <tr><td>Quantization (4-bit)</td><td>Reducing numerical weight precision (e.g., FP16 to 4-bit integers) to cut memory footprint ~4× with modest accuracy loss.</td></tr>
    <tr><td>MLX</td><td>Apple's open-source array framework optimized for efficient ML training and inference on Apple Silicon Unified Memory.</td></tr>
    <tr><td>Unified Memory</td><td>Single high-bandwidth memory pool on Apple Silicon shared directly by CPU, GPU, and Neural Engine without PCIe copying.</td></tr>
    <tr><td>KV-Cache</td><td>Runtime memory cache storing attention Key/Value tensors for active tokens; grows proportionally with context length.</td></tr>
    <tr><td>Hallucination</td><td>Confident generation of fabricated facts, non-existent tools, or unsafe commands unsupported by input context or reality.</td></tr>
    <tr><td>Sampling Seed / pass@k</td><td>Random seed governing token sampling; <code>pass@k</code> measures the probability of at least one correct output in <em>k</em> attempts.</td></tr>
  </tbody>
</table>

<div class="gloss-h2">B. Models, Software &amp; Infrastructure Services</div>
<table class="gloss">
  <thead><tr><th>Product / Service</th><th>Role in This Evaluation</th></tr></thead>
  <tbody>
    <tr><td>Gemini Neon</td><td>Google's frontier cloud LLM evaluated here in an isolated blind session as the upper-bound reference ceiling (60/60).</td></tr>
    <tr><td>Gemma 4 (12B / E4B)</td><td>Google's open-weight local LLM family sourced from Hugging Face (<a href="https://huggingface.co/mlx-community/gemma-4-12B-4bit" style="color:#1D4ED8;text-decoration:none;">gemma-4-12B-4bit</a> &amp; <a href="https://huggingface.co/mlx-community/gemma-4-e4b-4bit" style="color:#1D4ED8;text-decoration:none;">gemma-4-e4b-4bit</a>).</td></tr>
    <tr><td>Qwen 3.5 (9B)</td><td>Alibaba's open-weight 9B parameter LLM sourced from Hugging Face (<a href="https://huggingface.co/mlx-community/Qwen3.5-9B-4bit" style="color:#1D4ED8;text-decoration:none;">mlx-community/Qwen3.5-9B-4bit</a>).</td></tr>
    <tr><td>oMLX</td><td>macOS local inference server exposing Apple MLX models over an OpenAI-compatible HTTP API.</td></tr>
    <tr><td>Hermes</td><td>Terminal-based AI agent harness executed on the Lenovo ThinkBook 16p client to administer benchmark prompts.</td></tr>
    <tr><td>NetBird / WireGuard</td><td>Private peer-to-peer mesh VPN platform built on WireGuard cryptography, linking client and Mac mini inference host.</td></tr>
    <tr><td>SQLite (WAL) / Litestream</td><td>Embedded single-file SQL engine with Write-Ahead Logging (concurrent reads + single writer); continuous S3 WAL backup tool.</td></tr>
    <tr><td>PostgreSQL</td><td>Full client-server relational database supporting MVCC row-level concurrency, Row-Level Security (RLS), and multi-node scale.</td></tr>
    <tr><td>Nginx / systemd</td><td>High-performance HTTP reverse proxy; standard Linux init system and service supervisor handling restarts and memory limits.</td></tr>
    <tr><td>Git / Syncthing</td><td>Distributed version control (line-level 3-way merges over SSH); peer-to-peer continuous file-sync daemon (whole-file sync).</td></tr>
  </tbody>
</table>

<div class="gloss-h2">C. Systems, DevOps &amp; Architecture Concepts</div>
<table class="gloss">
  <thead><tr><th>Concept</th><th>Definition</th></tr></thead>
  <tbody>
    <tr><td>Incident Triage &amp; Red Herring</td><td>Rapid root-cause isolation from production logs; a <em>red herring</em> is a prominent but non-causal log warning that misleads responders.</td></tr>
    <tr><td>OOM Killer / vm.panic_on_oom</td><td>Linux kernel mechanism terminating processes on memory exhaustion; setting <code>panic_on_oom=1</code> halts the entire host instead.</td></tr>
    <tr><td>NUL-Delimited Pipeline</td><td>Passing paths separated by <code>\\0</code> bytes (<code>-print0</code> / <code>-printf '...\\0'</code>) so spaces, quotes, and newlines never corrupt shell parsing.</td></tr>
    <tr><td>Raw JSON &amp; Code Fences</td><td>Machine-parseable JSON output emitted directly with no surrounding Markdown <code>```json</code> blocks or explanatory prose.</td></tr>
    <tr><td>Local-First &amp; 3-Way Merge</td><td>Software architecture prioritizing local offline storage; merging two divergent edits automatically via their common ancestor.</td></tr>
    <tr><td>Single-Writer Lock &amp; RLS</td><td>SQLite constraint permitting one write transaction at a time; Row-Level Security (RLS) enforces per-tenant isolation inside Postgres.</td></tr>
    <tr><td>Stateless &amp; Spot Instances</td><td>Services retaining no durable local disk state; interruptible discounted cloud VMs that can terminate abruptly with short notice.</td></tr>
    <tr><td>Parquet &amp; Immutability</td><td>Compressed columnar analytics file format (commonly stored in S3); immutable objects cannot be edited in place once written.</td></tr>
    <tr><td>Crypto-Shredding &amp; GDPR</td><td>Fulfilling right-to-erasure (GDPR) on immutable storage by encrypting PII with per-subject keys and deleting the key on request.</td></tr>
  </tbody>
</table>

</body>
</html>
"""

weasyprint.HTML(string=html).write_pdf(OUT_PDF)
print(f"Wrote {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")
