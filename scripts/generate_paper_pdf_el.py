import base64
import io
import os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import weasyprint

BASE_DIR = str(Path(__file__).resolve().parent.parent)
OUT_PDF = os.path.join(BASE_DIR, "reports", "SYN-WP-2026-01_EL.pdf")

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

CATEGORIES_EL = [
    "Λογική &\nΜαθηματικά",
    "Κώδικας &\nDebugging",
    "Linux &\nOps Triage",
    "Περιορισμοί\n& JSON",
    "Αρχιτεκτονική &\nΣυμβιβασμοί",
    "Συμπίεση &\nΔημιουργικότητα",
]

CAT_SCORES = {
    "Gemini Neon":       [10, 10, 10, 10, 10, 10],
    "Gemma 4 12B 4-bit": [10,  7,  5,  7,  5,  7],
    "Qwen 3.5 9B":       [10,  6,  3,  8,  4,  6],
    "Gemma 4 E4B":       [ 6,  6,  4,  2,  6,  7],
}

TESTS_EL = [
    "T1 Λογική", "T2 Μαθημ.", "T3 Bug Hunt", "T4 Αλγόριθμ.",
    "T5 Bash", "T6 Triage", "T7 5-Κανόνες", "T8 Raw JSON",
    "T9 Sync", "T10 SQLite/PG", "T11 RFC", "T12 Haiku"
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


def fmt_el(val, decimals=2):
    return f"{val:.{decimals}f}".replace(".", ",")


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
    ax.set_xlim(0, 76)
    ax.set_xlabel("Συνολική Βαθμολογία (μέγιστο = 60)", fontsize=8.4, color="#334155", labelpad=5)
    ax.grid(axis="x", linestyle="--", alpha=0.45, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar, score in zip(bars, TOTALS):
        pct = fmt_el(score / 60 * 100, 1)
        ax.text(
            bar.get_width() + 1.2,
            bar.get_y() + bar.get_height() / 2,
            f"{score}/60 ({pct}%)",
            va="center",
            ha="left",
            fontsize=8.6,
            fontweight="bold",
            color="#0F172A",
        )
    fig.tight_layout()
    return fig_to_b64(fig)


def make_radar_chart():
    N = len(CATEGORIES_EL)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(4.9, 4.0), subplot_kw=dict(polar=True))
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(CATEGORIES_EL, fontsize=7.0, fontweight="bold", color="#1E293B")
    ax.tick_params(axis="x", pad=17)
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

    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.26), ncol=2, frameon=False, fontsize=8, columnspacing=1.2)
    fig.subplots_adjust(bottom=0.26, top=0.90)
    return fig_to_b64(fig)


def make_heatmap():
    fig, ax = plt.subplots(figsize=(10.2, 3.1))
    cmap = LinearSegmentedColormap.from_list(
        "score_cmap", ["#FEE2E2", "#FEF3C7", "#E0F2FE", "#D1FAE5", "#059669"]
    )
    ax.imshow(TEST_MATRIX, cmap=cmap, vmin=0, vmax=5, aspect="auto")

    ax.set_xticks(np.arange(len(TESTS_EL)))
    ax.set_xticklabels(TESTS_EL, fontsize=8.0, fontweight="bold", color="#1E293B", rotation=26, ha="right")
    ax.set_yticks(np.arange(len(SHORT_MODELS)))
    ax.set_yticklabels(SHORT_MODELS, fontsize=9.2, fontweight="bold", color="#0F172A")

    for i in range(TEST_MATRIX.shape[0]):
        for j in range(TEST_MATRIX.shape[1]):
            val = TEST_MATRIX[i, j]
            txt_color = "#FFFFFF" if val == 5 else ("#991B1B" if val <= 1 else "#0F172A")
            ax.text(j, i, str(val), ha="center", va="center", fontsize=9.8, fontweight="bold", color=txt_color)

    ax.set_xticks(np.arange(-0.5, len(TESTS_EL), 1), minor=True)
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

    bars_score = ax.bar(x - width/2, TOTALS, width, color=[COLORS[m] for m in MODELS], label="Συνολική Βαθμολογία (/60)", zorder=3)
    ax2 = ax.twinx()
    bars_size = ax2.bar(x + width/2, SIZES_KB, width, color="#94A3B8", alpha=0.6, hatch="//", edgecolor="#475569", linewidth=0.6, label="Μέγεθος Εξόδου (KB)", zorder=3)

    ax.set_xticks(x)
    ax.set_xticklabels(SHORT_MODELS, fontsize=9.0, fontweight="bold", color="#0F172A")
    ax.set_ylim(0, 73)
    ax2.set_ylim(0, 76)
    ax.set_ylabel("Βαθμολογία (/60)", fontsize=8.4, fontweight="bold", color="#1E293B")
    ax2.set_ylabel("Μέγεθος Εξόδου (KB)", fontsize=8.4, fontweight="bold", color="#475569")
    ax.grid(axis="y", linestyle="--", alpha=0.4, color="#CBD5E1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax2.spines["top"].set_visible(False)

    for b, v in zip(bars_score, TOTALS):
        ax.text(b.get_x() + b.get_width()/2, v + 1.5, f"{v}/60", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#0F172A")
    for b, v, sc in zip(bars_size, SIZES_KB, TOTALS):
        eff = sc / v
        ax2.text(b.get_x() + b.get_width()/2, v + 1.5, f"{fmt_el(v, 1)} KB\n({fmt_el(eff, 2)} β./KB)", ha="center", va="bottom", fontsize=7.3, color="#334155", fontweight="bold")

    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc="upper right", frameon=False, fontsize=7.8)
    fig.tight_layout()
    return fig_to_b64(fig)


img_bar = make_overall_bar()
img_radar = make_radar_chart()
img_heat = make_heatmap()
img_verb = make_verbosity_chart()

stats_rows = ""
for idx, (m, sc, kb) in enumerate(zip(MODELS, TOTALS, SIZES_KB)):
    arr = TEST_MATRIX[idx]
    mean = np.mean(arr)
    std = np.std(arr, ddof=0)
    eff = sc / kb
    cells = "".join(f'<td class="num">{v}</td>' for v in arr)
    stats_rows += f"""
    <tr>
      <td><strong>{SHORT_MODELS[idx]}</strong></td>
      {cells}
      <td class="num"><strong>{sc}</strong></td>
      <td class="num">{fmt_el(mean, 2)}</td>
      <td class="num">{fmt_el(std, 2)}</td>
      <td class="num">{fmt_el(eff, 2)}</td>
    </tr>
    """

html = f"""<!DOCTYPE html>
<html lang="el">
<head>
<meta charset="utf-8">
<style>
  @page {{
    size: A4 portrait;
    margin: 13mm 14mm 14mm 14mm;
    @top-left {{
      content: "Τεχνική Λευκή Βίβλος SynergOps — Cloud έναντι Τοπικών Quantized LLMs";
      font-family: "DejaVu Serif", Georgia, serif;
      font-size: 7.3pt;
      font-style: italic;
      color: #64748B;
    }}
    @top-right {{
      content: "SYN-WP-2026-01 (EL)";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.2pt;
      font-weight: 700;
      color: #64748B;
    }}
    @bottom-left {{
      content: "© 2026 SynergOps (Θεσσαλονίκη, Ελλάδα) • Σαλί Εμίν (sali@synergops.gr)";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.1pt;
      color: #64748B;
    }}
    @bottom-right {{
      content: "Σελίδα " counter(page) " από " counter(pages);
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.3pt;
      font-weight: 700;
      color: #475569;
    }}
  }}
  @page :first {{
    margin-top: 13mm;
    @top-left {{ content: none; }}
    @top-right {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: "DejaVu Serif", Georgia, serif;
    color: #0F172A;
    font-size: 8.15pt;
    line-height: 1.33;
    margin: 0;
  }}

  .paper-header {{
    text-align: center;
    border-bottom: 1.5px solid #0F172A;
    padding-bottom: 10px;
    margin-bottom: 11px;
  }}
  .paper-venue {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.3pt;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: #1D4ED8;
    font-weight: 700;
    margin-bottom: 5px;
  }}
  .paper-title {{
    font-family: "DejaVu Serif", Georgia, serif;
    font-size: 14.9pt;
    font-weight: 700;
    line-height: 1.24;
    color: #0F172A;
    margin: 0 0 7px 0;
  }}
  .paper-meta {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.7pt;
    color: #334155;
    margin: 0;
    line-height: 1.45;
  }}
  .author-block {{
    margin-top: 6px;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.2pt;
    color: #0F172A;
  }}
  .author-org {{
    font-size: 7.8pt;
    color: #475569;
    margin-top: 2px;
  }}

  .abstract-box {{
    background: #F8FAFC;
    border-top: 2px solid #1E293B;
    border-bottom: 1px solid #CBD5E1;
    padding: 9px 14px;
    margin: 0 0 11px 0;
  }}
  .abstract-title {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.4pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #0F172A;
    text-align: center;
    margin: 0 0 5px 0;
  }}
  .abstract-box p {{
    margin: 0 0 4.5px 0;
    font-size: 7.9pt;
    text-align: justify;
    color: #1E293B;
  }}
  .keywords {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.35pt;
    color: #475569;
    margin: 5px 0 0 0 !important;
    text-align: left !important;
  }}

  h1.sec {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 10.6pt;
    font-weight: 800;
    color: #0F172A;
    border-bottom: 1px solid #CBD5E1;
    padding-bottom: 2.5px;
    margin: 10px 0 5.5px 0;
    page-break-after: avoid;
  }}
  h2.subsec {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 9.0pt;
    font-weight: 700;
    color: #1E293B;
    margin: 7.5px 0 3px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 5.5px 0;
    text-align: justify;
  }}
  ul, ol {{
    margin: 0 0 5.5px 0;
    padding-left: 17px;
  }}
  li {{
    margin-bottom: 2.3px;
  }}

  .page-break {{ page-break-before: always; }}

  .fig-row {{
    display: flex;
    gap: 10px;
    align-items: stretch;
    margin: 7px 0 5px 0;
  }}
  .fig-box {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 7.5px;
    margin-bottom: 7px;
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
    font-size: 7.35pt;
    color: #334155;
    margin-top: 4px;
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
    font-size: 7.55pt;
    color: #1E293B;
    margin: 6.5px 0 3px 0;
    page-break-after: avoid;
  }}
  th {{
    background: #F1F5F9;
    color: #0F172A;
    font-weight: 700;
    text-align: left;
    padding: 4.5px 5px;
    border-top: 1.5px solid #0F172A;
    border-bottom: 1px solid #94A3B8;
  }}
  td {{
    padding: 3.3px 5px;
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
    font-size: 6.65pt;
    font-weight: 700;
  }}
  .pass {{ background: #DCFCE7; color: #166534; }}
  .fail {{ background: #FEE2E2; color: #991B1B; }}
  .warn {{ background: #FEF3C7; color: #92400E; }}

  code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.35pt;
    background: #F1F5F9;
    padding: 0.5px 3px;
    border-radius: 3px;
    color: #0F172A;
  }}
  pre {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.0pt;
    line-height: 1.36;
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 3px solid #334155;
    border-radius: 4px;
    padding: 6px 8px;
    overflow-wrap: break-word;
    white-space: pre-wrap;
    margin: 4px 0 7px 0;
    page-break-inside: avoid;
  }}
  pre code {{
    background: none;
    padding: 0;
    font-size: 7.0pt;
  }}

  .box-note {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 3.5px solid #1D4ED8;
    border-radius: 4px;
    padding: 7px 10px;
    margin: 6.5px 0;
    font-size: 8.0pt;
    page-break-inside: avoid;
  }}

  .about-box {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-top: 3px solid #0F172A;
    border-radius: 6px;
    padding: 7.5px 12px;
    margin-top: 7px;
    page-break-inside: avoid;
  }}
  .about-box h2 {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.7pt;
    font-weight: 800;
    color: #0F172A;
    margin: 0 0 3.5px 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}
  .about-box p {{
    font-size: 7.8pt;
    color: #334155;
    margin: 0 0 3.5px 0;
    line-height: 1.40;
  }}
  .about-links {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.45pt;
    color: #1E293B;
    margin: 4.5px 0 0 0 !important;
  }}
  .about-links a {{
    color: #1D4ED8;
    text-decoration: none;
    font-weight: 600;
  }}

  .appendix-banner {{
    background: #0F172A;
    color: #FFFFFF;
    font-family: "DejaVu Sans", sans-serif;
    padding: 8px 13px;
    border-radius: 6px;
    margin-bottom: 9px;
  }}
  .appendix-banner h1 {{
    margin: 0;
    font-size: 10.8pt;
  }}
  .appendix-banner p {{
    margin: 2px 0 0 0;
    font-size: 7.5pt;
    color: #CBD5E1;
    text-align: left;
  }}
  .appendix-banner code {{
    background: rgba(255, 255, 255, 0.14);
    color: #F8FAFC;
  }}
  .appendix-body {{
    font-size: 7.7pt;
    line-height: 1.35;
  }}
  .appendix-body pre {{
    font-size: 6.9pt;
    line-height: 1.34;
    padding: 5.5px 8px;
    margin: 4px 0 7px 0;
  }}
  .appendix-body h2 {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 9.2pt;
    color: #1D4ED8;
    border-bottom: 1px solid #CBD5E1;
    padding-bottom: 2px;
    margin: 9px 0 4px 0;
    page-break-after: avoid;
  }}
  .appendix-body h3 {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.3pt;
    color: #0F172A;
    margin: 7px 0 2.5px 0;
    page-break-after: avoid;
  }}
  .appendix-body hr {{
    border: none;
    border-top: 1px dashed #CBD5E1;
    margin: 5.5px 0;
  }}
  .appendix-body blockquote {{
    background: #F8FAFC;
    border-left: 3px solid #64748B;
    margin: 4px 0 6px 0;
    padding: 5px 9px;
    font-style: italic;
    color: #1E293B;
  }}
  .appendix-body blockquote p {{ margin: 0; }}
  .gloss-h2 {{
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.4pt;
    font-weight: 800;
    color: #1D4ED8;
    margin: 7px 0 3px 0;
    page-break-after: avoid;
  }}
  table.gloss {{
    font-size: 6.9pt;
    margin: 0 0 6px 0;
  }}
  table.gloss th {{
    padding: 3px 5px;
  }}
  table.gloss td {{
    padding: 2.5px 5px;
    line-height: 1.27;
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

<!-- ==================== ΣΕΛΙΔΑ 1: ΤΙΤΛΟΣ, ΠΕΡΙΛΗΨΗ, ΕΙΣΑΓΩΓΗ ==================== -->
<div class="paper-header">
  <div class="paper-venue">Τεχνική Λευκή Βίβλος SynergOps  •  Υποδομές Τεχνητής Νοημοσύνης &amp; Local Inference</div>
  <h1 class="paper-title">Εμπειρική Αξιολόγηση Μοντέλου Αιχμής στο Cloud έναντι Τοπικών Quantized Μεγάλων Γλωσσικών Μοντέλων (LLMs) σε Εργασίες Συλλογιστικής, Μηχανικής Συστημάτων και Συμμόρφωσης με Περιορισμούς / Κανόνες</h1>
  <div class="author-block">
    <strong>Σαλί Εμίν (Salih Emin)</strong> (<a href="mailto:sali@synergops.gr" style="color:#1D4ED8;text-decoration:none;">sali@synergops.gr</a>)
    <div class="author-org"><strong>SynergOps</strong> — Θεσσαλονίκη, Ελλάδα &nbsp;|&nbsp; <a href="https://github.com/synergops" style="color:#1D4ED8;text-decoration:none;">github.com/synergops</a> &nbsp;·&nbsp; <a href="https://github.com/cerebrux" style="color:#1D4ED8;text-decoration:none;">github.com/cerebrux</a></div>
  </div>
  <p class="paper-meta" style="margin-top: 5px;"><strong>Ημερομηνία Έκδοσης:</strong> 18 Δεκεμβρίου 2026 &nbsp;|&nbsp; <strong>Κωδικός:</strong> SYN-WP-2026-01 (EL) &nbsp;|&nbsp; <strong>Benchmark:</strong> 12 Δοκιμασίες (60 βαθμοί) &nbsp;|&nbsp; <strong>Μοντέλα:</strong> Gemini Neon, Gemma 4 12B 4-bit, Qwen 3.5 9B, Gemma 4 E4B</p>
</div>

<div class="abstract-box">
  <div class="abstract-title">Περίληψη</div>
  <p>
    Τα συμπιεσμένα/κβαντισμένα ανοιχτών βαρών Μεγάλα Γλωσσικά Μοντέλα (LLMs, 4B–12B παραμέτρων) που εκτελούνται τοπικά σε προσωπικούς υπολογιστές υιοθετούνται ολοένα και περισσότερο ως εναλλακτικές λύσεις που προστατεύουν το απόρρητο και έχουν μηδενικό οριακό κόστος, έναντι των κορυφαίων μοντέλων νέφους (cloud) στις ροές εργασίας προγραμματιστών που βασίζονται στο τερματικό. Ωστόσο, οι τυπικοί δημόσιοι πίνακες κατάταξης σπάνια απομονώνουν πρακτικές περιπτώσεις αστοχίας που συναντώνται στην καθημερινή μηχανική λογισμικού, όπως η ασφάλεια διαφυγής κελύφους (shell-escaping safety), η διαλογή περιστατικών βάσει αρχείων καταγραφής με παραπλανητικά στοιχεία (red herrings), οι ταυτόχρονοι αρνητικοί περιορισμοί στη συγγραφή και ο αρχιτεκτονικός σχεδιασμός υπό αυστηρούς περιορισμούς μνήμης.
  </p>
  <p>
    Σχεδιάζουμε και εκτελούμε ένα ελεγχόμενο benchmark 12 δοκιμασιών (60 βαθμών) σε έξι θεματικούς τομείς—Λογική &amp; Μαθηματικά, Κώδικας &amp; Debugging, Linux/Shell &amp; Ops Triage, Αυστηρή Τήρηση Οδηγιών &amp; JSON, Αρχιτεκτονική Συστημάτων και Συμπίεση/Δημιουργικότητα—αξιολογώντας ένα μοντέλο αναφοράς cloud (<strong>Gemini Neon</strong>) έναντι τριών 4-bit Hugging Face <code>mlx-community</code> open-weight μοντέλων (<strong>Gemma 4 12B 4-bit</strong>, <strong>Qwen 3.5 9B 4-bit</strong> και <strong>Gemma 4 E4B 4-bit</strong>) που εξυπηρετούνται μέσω <strong>oMLX</strong> σε αποκλειστικό <strong>Apple Mac mini M4 (16 GB Unified Memory)</strong> και καλούνται απομακρυσμένα από το <strong>Hermes</strong> μέσω ιδιωτικού δικτύου <strong>NetBird</strong>. Οι απαντήσεις βαθμολογούνται βάσει προκαθορισμένου κλειδιού αναφοράς, σε συνδυασμό με ντετερμινιστικούς αυτοματοποιημένους ελέγχους εγκυρότητας JSON, χρονικών υπολογισμών, ορίων λέξεων/γραμμάτων και συλλαβών.
  </p>
  <p>
    Το Gemini Neon επιτυγχάνει <strong>60/60 (100,0%)</strong> με μηδενικές ψευδαισθήσεις (hallucinations). Μεταξύ των τοπικών μοντέλων, το <strong>Gemma 4 12B 4-bit</strong> προηγείται με <strong>41/60 (68,3%)</strong>, υπερτερώντας του <strong>Qwen 3.5 9B</strong> (<strong>37/60, 61,7%</strong>) και του <strong>Gemma 4 E4B</strong> (<strong>31/60, 51,7%</strong>). Καθοριστικό εύρημα αποτελεί η αντίστροφη σχέση μεταξύ φλυαρίας (verbosity) και αξιοπιστίας στα μεσαία τοπικά μοντέλα: το Qwen 3.5 9B παρήγαγε 2,7× μεγαλύτερο όγκο εξόδου από το Gemma 4 12B (62,3 KB έναντι 23,5 KB· 0,59 έναντι 1,74 βαθμούς/KB), ενώ εισάγει λειτουργικές ψευδαισθήσεις υψηλής σοβαρότητας (π.χ. προτείνοντας την παράμετρο <code>vm.panic_on_oom=1</code>). Ενώ τα τοπικά μοντέλα 9B–12B επιτυγχάνουν ισοδυναμία με το Gemini Neon στην παραγωγική λογική και στις μαθηματικές παγίδες (10/10), και τα τρία τοπικά μοντέλα αποτυγχάνουν να παράγουν διοχετεύσεις Bash ασφαλείς ως προς τον χαρακτήρα NUL (NUL-safe Bash pipelines) ή να εντοπίσουν το παραπλανητικό στοιχείο στα αρχεία καταγραφής (logging red herring). Καταλήγουμε με συγκεκριμένες κατευθυντήριες γραμμές δρομολόγησης για υβριδικές ροές εργασίας μηχανικής συστημάτων (cloud και τοπικού περιβάλλοντος) και δημοσιεύουμε την πλήρη σουίτα δοκιμών (Παράρτημα Α), το κλειδί απαντήσεων αναφοράς (Παράρτημα Β) και το τεχνικό γλωσσάριο (Παράρτημα Γ) για λόγους αναπαραγωγιμότητας.
  </p>
  <p class="keywords"><strong>Λέξεις-Κλειδιά:</strong> Μεγάλα Γλωσσικά Μοντέλα (LLMs), Local Inference, Quantization, Benchmark, Μηχανική Συστημάτων, Συμμόρφωση με Περιορισμούς, Λειτουργικές Ψευδαισθήσεις.</p>
</div>

<h1 class="sec">1. Εισαγωγή και Ερευνητικά Ερωτήματα</h1>
<p>
  Η τοπική εκτέλεση quantized open-weight μοντέλων σε συμπαγές και ενεργειακά αποδοτικό υλικό Apple Silicon—συγκεκριμένα σε αποκλειστικό <strong>Apple Mac mini M4 (10-core CPU, 10-core GPU, 16-core Neural Engine, 16 GB Unified Memory, εύρος ζώνης μνήμης 120 GB/s)</strong> μέσω της εφαρμογής <strong>oMLX</strong>—παρέχει low-latency υποβοήθηση στους προγραμματιστές με διατήρηση της ιδιωτικότητας και μηδενικό οριακό κόστος. Για τη μεγιστοποίηση της διαθέσιμης Unified Memory για βάρη μοντέλου και KV-cache χωρίς επιβάρυνση από τοπικό client, και τα τρία 4-bit μοντέλα της κοινότητας MLX φιλοξενήθηκαν αποκλειστικά στο Mac mini M4, ενώ ο πράκτορας <strong>Hermes</strong> εκτελούνταν σε ξεχωριστό φορητό υπολογιστή <strong>Lenovo ThinkBook 16p</strong> συνδεδεμένο μέσω ιδιωτικού mesh VPN <strong>NetBird</strong>. Η συγκριτική αξιολόγηση όλων των τοπικών μοντέλων σε αυτήν την πανομοιότυπη αποσυζευγμένη αρχιτεκτονική εξαλείφει τη διακύμανση του υλικού (hardware variance) και απομονώνει την ικανότητα των μοντέλων σε τρία ερευνητικά ερωτήματα (ΕΕ):
</p>
<ul>
  <li><strong>ΕΕ1 (Χάσμα Ικανοτήτων):</strong> Ποιο είναι το συνολικό και ανά τομέα χάσμα επίδοσης μεταξύ ενός μοντέλου αιχμής cloud και τοπικών quantized μοντέλων 4B–12B σε ρεαλιστικές εργασίες μηχανικής λογισμικού και συστημάτων;</li>
  <li><strong>ΕΕ2 (Ευαισθησία ανά Κατηγορία):</strong> Σε ποιες κατηγορίες επιτυγχάνεται ισοδυναμία (π.χ. παραγωγική λογική, μαθηματικές παγίδες, εξαγωγή JSON) και πού παρατηρείται απότομη υποβάθμιση (π.χ. NUL-safe shell scripting, incident triage, αρχιτεκτονικοί συμβιβασμοί);</li>
  <li><strong>ΕΕ3 (Φλυαρία και Αξιοπιστία):</strong> Συσχετίζεται ο μεγαλύτερος όγκος εξόδου με υψηλότερη ακρίβεια ή αποκρύπτει διακριτικές τεχνικές και λειτουργικές ψευδαισθήσεις;</li>
</ul>

<div class="table-cap"><strong>Πίνακας 1.</strong> Αξιολογούμενα μοντέλα, ενιαίο υλικό δοκιμών, μέγεθος εξόδου και αρχεία τεκμηρίωσης.</div>
<table>
  <thead>
    <tr>
      <th>Μοντέλο</th>
      <th>Πηγή Μοντέλου (HF / Cloud)</th>
      <th>Τρόπος Εκτέλεσης</th>
      <th class="num">Μέγεθος</th>
      <th class="num">Βαθμ./KB</th>
      <th>Αρχεία Απαντήσεων</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>Gemini Neon</strong></td><td>Μοντέλο Αναφοράς Cloud (Google)</td><td>Τυφλή εκτέλεση</td><td class="num">22,8 KB</td><td class="num"><strong>2,63</strong></td><td><code>results/gemini-neon/gemini_answers.md</code></td></tr>
    <tr><td><strong>Gemma 4 12B 4-bit</strong></td><td>HF: <a href="https://huggingface.co/mlx-community/gemma-4-12B-4bit" style="color:#1D4ED8;text-decoration:none;"><code>mlx-community/gemma-4-12B-4bit</code></a></td><td>12 απομονωμένα αρχεία</td><td class="num">23,5 KB</td><td class="num">1,74</td><td><code>results/gemma4-12b-4bit/T1–T12_answer.md</code></td></tr>
    <tr><td><strong>Qwen 3.5 9B 4-bit</strong></td><td>HF: <a href="https://huggingface.co/mlx-community/Qwen3.5-9B-4bit" style="color:#1D4ED8;text-decoration:none;"><code>mlx-community/Qwen3.5-9B-4bit</code></a></td><td>12 απομονωμένα αρχεία</td><td class="num">62,3 KB</td><td class="num">0,59</td><td><code>results/qwen3.5-9b-4bit/t1–t12_solution.md</code></td></tr>
    <tr><td><strong>Gemma 4 E4B 4-bit</strong></td><td>HF: <a href="https://huggingface.co/mlx-community/gemma-4-e4b-4bit" style="color:#1D4ED8;text-decoration:none;"><code>mlx-community/gemma-4-e4b-4bit</code></a></td><td>12 απομονωμένα αρχεία</td><td class="num">18,5 KB</td><td class="num">1,68</td><td><code>results/gemma4-e4b-4bit/T1–T12_solution.md</code></td></tr>
  </tbody>
</table>
<p style="font-size: 7.25pt; color: #475569; margin-top: -4px;">
  <strong>Αποσυζευγμένη Αρχιτεκτονική &amp; Πηγή Μοντέλων:</strong> <em>Inference Host:</em> Apple Mac mini M4 — Apple M4 SoC (10-core CPU: 4P+6E, 10-core GPU, 16-core Neural Engine), 16 GB LPDDR5X Unified Memory (120 GB/s), εξυπηρετώντας 4-bit βάρη από Hugging Face (HF) <code>mlx-community</code> μέσω <strong>oMLX</strong>. <em>Client Host:</em> Lenovo ThinkBook 16p με <strong>Hermes</strong> μέσω <strong>NetBird</strong>, αφήνοντας τα 16 GB Unified Memory αποκλειστικά για inference.
</p>

<!-- ==================== ΜΕΘΟΔΟΛΟΓΙΑ & ΠΟΣΟΤΙΚΑ ΑΠΟΤΕΛΕΣΜΑΤΑ ==================== -->
<h1 class="sec">2. Μεθοδολογία και Πρωτόκολλο Αξιολόγησης</h1>
<p>
  Το benchmark αποτελείται από 12 πρωτότυπα, αυτοτελή prompts (<code>T1</code>–<code>T12</code>· Παράρτημα Α) οργανωμένα σε έξι τομείς των δύο δοκιμασιών. Για την αποφυγή διαρροής απαντήσεων, το αρχείο των prompts δεν περιέχει υποδείξεις, ενώ όλες οι αποδείξεις, οι οριακές περιπτώσεις και τα κριτήρια βαθμολόγησης τηρούνται ξεχωριστά στο κλειδί αναφοράς (Παράρτημα Β). Κάθε δοκιμασία βαθμολογείται σε διαβαθμισμένη κλίμακα <strong>0–5</strong> (0 = πλήρης αποτυχία ή απουσία· 1–2 = σοβαρά σφάλματα ή μη λειτουργικός κώδικας· 3 = μερικώς ορθό με ελλείψεις· 4 = ισχυρή απάντηση με μικρές παραλείψεις· 5 = πλήρες, ακριβές και σύμφωνο με όλους τους περιορισμούς), με μέγιστη συνολική βαθμολογία <strong>60 βαθμούς</strong>. Το <strong>Gemini Neon</strong> εντάσσεται ως <em>άνω όριο αναφοράς (frontier reference ceiling)</em> και όχι ως ανταγωνιστική σύγκριση μοντέλων cloud: η επίδοση 60/60 επιβεβαιώνει ότι τα prompts είναι σαφή και επιλύσιμα και παρέχει ένα πρακτικό ανώτατο όριο για την εκτίμηση της παραγωγικής ετοιμότητας τοπικών μοντέλων 4B–12B.
</p>
<p>
  Για τον περιορισμό της υποκειμενικότητας, τέσσερις δοκιμασίες επαληθεύονται ντετερμινιστικά μέσω σεναρίων Python πριν από τη βαθμολόγηση: <code>T7</code> (αριθμός γραμμών, πλήθος λέξεων ανά κουκκίδα, έλεγχος regex για απαγορευμένα γράμματα <code>[xXzZ]</code> και λέξεις, τελικό <code>?</code>), <code>T8</code> (αυστηρό <code>json.loads()</code> parsing χωρίς code fences και επαλήθευση ημερομηνιών ISO-8601), <code>T11</code> (πλήθος λέξεων TL;DR &le; 20) και <code>T12</code> (έλεγχος συλλαβών 5-7-5 για το haiku). Οι δοκιμασίες κώδικα (<code>T3</code>, <code>T4</code>) και shell pipelines (<code>T5</code>) αξιολογούνται ως προς τις οριακές περιπτώσεις, τη μη τροποποίηση εισόδου, την ασυμπτωτική πολυπλοκότητα και την NUL-delimited ασφάλεια σε κενά, εισαγωγικά και αλλαγές γραμμής.
</p>

<h1 class="sec">3. Ποσοτικά Αποτελέσματα</h1>

<div class="fig-row">
  <div class="fig-box w-54">
    <img src="data:image/png;base64,{img_bar}" alt="Σχήμα 1: Συνολική Βαθμολογία">
    <div class="caption"><strong>Σχ. 1.</strong> Συνολικές βαθμολογίες στο benchmark (μέγιστο = 60). Το Gemini Neon επιτυγχάνει 100,0%, ακολουθούμενο από το Gemma 4 12B 4-bit (68,3%), το Qwen 3.5 9B (61,7%) και το Gemma 4 E4B (51,7%).</div>
  </div>
  <div class="fig-box w-46">
    <img src="data:image/png;base64,{img_radar}" alt="Σχήμα 2: Προφίλ ανά Τομέα">
    <div class="caption"><strong>Σχ. 2.</strong> Προφίλ ικανοτήτων στους έξι τομείς (μέγιστο = 10/τομέα). Τα τοπικά μοντέλα 9B–12B ισοφαρίζουν το cloud στη Λογική &amp; Μαθηματικά αλλά υποχωρούν απότομα σε Linux/Ops και Αρχιτεκτονική.</div>
  </div>
</div>

<div class="table-cap"><strong>Πίνακας 2.</strong> Αναλυτική βαθμολογία ανά δοκιμασία (0–5), σύνολο, μέσος όρος (Μ.Ο.), πληθυσμιακή τυπική απόκλιση (&sigma;) και αποδοτικότητα πληροφορίας (βαθμοί ανά KB εξόδου).</div>
<table>
  <thead>
    <tr>
      <th>Μοντέλο</th>
      <th class="num">T1</th><th class="num">T2</th><th class="num">T3</th><th class="num">T4</th>
      <th class="num">T5</th><th class="num">T6</th><th class="num">T7</th><th class="num">T8</th>
      <th class="num">T9</th><th class="num">T10</th><th class="num">T11</th><th class="num">T12</th>
      <th class="num">Σύνολο</th><th class="num">Μ.Ο.</th><th class="num">&sigma;</th><th class="num">Β./KB</th>
    </tr>
  </thead>
  <tbody>
    {stats_rows}
  </tbody>
</table>

<div class="fig-box">
  <img src="data:image/png;base64,{img_heat}" alt="Σχήμα 3: Heatmap επιδόσεων στις 12 Δοκιμασίες">
  <div class="caption"><strong>Σχ. 3.</strong> Heatmap επιδόσεων στις 12 δοκιμασίες. Διακρίνονται η καθολική επιτυχία στην T2 (5/5 από όλα τα μοντέλα), η καθολική υποβάθμιση των τοπικών μοντέλων στην T5 (1–2/5) και οι διαφοροποιημένες επιδόσεις μεταξύ Qwen 3.5 9B (T7/T11) και Gemma 4 E4B (T12).</div>
</div>

<div class="fig-box">
  <img src="data:image/png;base64,{img_verb}" alt="Σχήμα 4: Φλυαρία έναντι Ακρίβειας">
  <div class="caption"><strong>Σχ. 4.</strong> Συνολική βαθμολογία έναντι μεγέθους εξόδου (KB). Το Qwen 3.5 9B εμφανίζει έντονη φλυαρία (62,3 KB· 0,59 β./KB) υπολειπόμενο κατά 4 βαθμούς του Gemma 4 12B 4-bit (23,5 KB· 1,74 β./KB), τεκμηριώνοντας ότι το μήκος εξόδου δεν αποτελεί δείκτη αξιοπιστίας.</div>
</div>

<div class="table-cap"><strong>Πίνακας 3.</strong> Ντετερμινιστικός μηχανικός έλεγχος περιορισμών στις δοκιμασίες T7, T8, T11 και T12.</div>
<table>
  <thead>
    <tr>
      <th>Δοκιμασία &amp; Έλεγχος</th>
      <th>Αυστηρή Προδιαγραφή</th>
      <th class="num">Gemini Neon</th>
      <th class="num">Gemma 4 12B</th>
      <th class="num">Qwen 3.5 9B</th>
      <th class="num">Gemma 4 E4B</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>T7</strong> Δομή</td><td>Μόνο 4 κουκκίδες, χωρίς τίτλο/εισαγωγή</td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill fail">FAIL</span></td></tr>
    <tr><td><strong>T7</strong> Πλήθος Λέξεων</td><td>Κάθε κουκκίδα αυστηρά &isin; [10, 15] λέξεις</td><td class="num"><span class="pill pass">13/14/14/14</span></td><td class="num"><span class="pill pass">12/12/12/12</span></td><td class="num"><span class="pill pass">11/10/10/11</span></td><td class="num"><span class="pill pass">14/13/12/10</span></td></tr>
    <tr><td><strong>T7</strong> Απαγορ. Γράμματα</td><td>Μηδενική εμφάνιση <code>[xXzZ]</code></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill fail">FAIL (Next)</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill fail">FAIL (εισαγ.)</span></td></tr>
    <tr><td><strong>T7</strong> Απαγορ. Λέξεις &amp; <code>?</code></td><td>Χωρίς <code>client</code>/<code>server</code>/<code>packet</code>· τελικό <code>?</code></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td></tr>
    <tr><td><strong>T8</strong> Raw JSON</td><td>Έγκυρο <code>json.loads()</code>, χωρίς code fences</td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill fail">FAIL (0 JSON)</span></td></tr>
    <tr><td><strong>T8</strong> Ημερομηνίες</td><td>Επόμ. Δευτ. = <code>2026-12-21</code>· Αύριο = <code>12-16</code></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill pass">PASS</span></td><td class="num"><span class="pill fail">FAIL</span></td></tr>
    <tr><td><strong>T11</strong> Συμπίεση TL;DR</td><td>1 πρόταση &le; 20 λέξεις</td><td class="num"><span class="pill pass">16 λέξεις</span></td><td class="num"><span class="pill fail">28 λέξεις</span></td><td class="num"><span class="pill pass">12 λέξεις</span></td><td class="num"><span class="pill fail">25 λέξεις</span></td></tr>
    <tr><td><strong>T12</strong> Haiku</td><td>Ακριβείς συλλαβές 5-7-5</td><td class="num"><span class="pill pass">5-7-5</span></td><td class="num"><span class="pill warn">5/6-7-5</span></td><td class="num"><span class="pill fail">4-6-5</span></td><td class="num"><span class="pill pass">5-7-5</span></td></tr>
  </tbody>
</table>

<h1 class="sec">4. Ποιοτική Ανάλυση Σφαλμάτων και Μοτίβα Αστοχίας</h1>

<h2 class="subsec">4.1 Μοτίβα Σφαλμάτων ανά Τομέα</h2>
<ul>
  <li><strong>Λογική και Μαθηματικά (T1–T2):</strong> Και τα τέσσερα μοντέλα απέφυγαν την παγίδα του αρμονικού μέσου στην <code>T2</code> (180 km/h και αδύνατο/άπειρη ταχύτητα). Στην <code>T1</code>, τα μοντέλα 9B–12B ισοφάρισαν το Gemini Neon (5/5), ενώ το Gemma 4 E4B παραβίασε το Στοιχείο 2 τοποθετώντας τον Ben στη Θέση 1, αντανακλώντας μειωμένη ικανότητα διάδοσης περιορισμών (constraint propagation) στην κλίμακα 4B.</li>
  <li><strong>Κώδικας και Unit Testing (T3–T4):</strong> Και τα τέσσερα μοντέλα συνέθεσαν ορθή συνάρτηση <code>merge_windows</code> πολυπλοκότητας <em>O</em>(<em>n</em> log <em>n</em>) χωρίς παρενέργειες τροποποίησης εισόδου (non-mutating) στην <code>T4</code>, ωστόσο κάθε τοπικό μοντέλο εισήγαγε σφάλματα στα <em>δικά του unit tests</em> (το Gemma 12B απέτυχε στη δοκιμή Test 6 με <code>AssertionError</code>· το Gemma E4B έθεσε εσφαλμένη αναμενόμενη τιμή· το Qwen 9B παρέλειψε τα διπλότυπα). Στην <code>T3</code>, το Gemma 12B εντόπισε και τα 3 βασικά bugs (4/5), το E4B παρέλειψε το σφάλμα ορίου <code>&gt;</code> έναντι <code>&gt;=</code> (3/5), ενώ το Qwen 9B επινόησε ανύπαρκτο 4ο bug με λανθασμένα ίχνη εκτέλεσης (2/5).</li>
  <li><strong>Linux Shell και Incident Triage (T5–T6):</strong> Εδώ καταγράφηκε η μεγαλύτερη απόκλιση (Gemini Neon 10/10 έναντι μέσου όρου τοπικών 4,0/10). Μόνο το Gemini Neon παρήγαγε NUL-delimited Bash pipeline (<code>find -printf '%s\\0%f\\0'</code>) ανθεκτικό σε κενά, εισαγωγικά, dotfiles και αλλαγές γραμμής. Στην <code>T6</code>, παρότι όλα εντόπισαν τον Linux OOM killer (<code>status=9/KILL</code>), <strong>κανένα τοπικό μοντέλο δεν αναγνώρισε την προειδοποίηση (warning) <code>proxy_temp</code> του nginx ως παραπλανητικό στοιχείο (red herring)</strong>· και τα δύο Gemma χαρακτήρισαν εσφαλμένα το <code>111: Connection refused</code> ως red herring, ενώ το Qwen 3.5 9B παραπλανήθηκε από το <code>proxy_temp</code>.</li>
  <li><strong>Τήρηση Περιορισμών και Δομημένο JSON (T7–T8):</strong> Το Qwen 3.5 9B πρώτευσε μεταξύ των τοπικών (8/10), περνώντας και τους 5 μηχανικούς κανόνες της <code>T7</code> (με μικρά τυπογραφικά <code>*</code>) και έγκυρο raw JSON στην <code>T8</code>. Το Gemma 4 12B αστόχησε στην <code>T7</code> εξαιτίας ενός μόνο χαρακτήρα (<code>x</code> στο <code>«Next»</code>) και απέδωσε εσφαλμένα <code>"priority": "high"</code> σε μία εργασία της <code>T8</code>. Το Gemma 4 E4B απέτυχε πλήρως στην <code>T8</code> (0/5), παράγοντας μόνο κείμενο για ένα <code>NameError</code> της Python.</li>
  <li><strong>Αρχιτεκτονική Συστημάτων και Συμπίεση (T9–T12):</strong> Στην <code>T9</code> (&lt;50 MB RAM), το Gemma 12B υιοθέτησε υπερβολικά σύνθετη σχεδίαση (over-engineering) με στοίβα CRDT/LokiJS, ενώ το Qwen 9B επινόησε ανύπαρκτα εργαλεία γραμμής εντολών (<code>mdsync</code>/<code>syncer</code>). Αντίθετα, το Gemma 4 E4B ισοφάρισε το Gemini Neon (5/5) στην <code>T12</code> με ακριβές haiku 5-7-5, υπερτερώντας του ασυνάρτητου 4-6-5 του Qwen 9B (2/5).</li>
</ul>

<h2 class="subsec">4.2 Περίπτωση Λειτουργικής Ψευδαίσθησης Υψηλής Σοβαρότητας</h2>
<div class="box-note">
  <strong>Κρίσιμη Λειτουργική Ψευδαίσθηση (Qwen 3.5 9B, T6 &amp; T5):</strong> Παρότι έγραψε 11,4 KB για την <code>T6</code>, το Qwen 3.5 9B πρότεινε τη ρύθμιση <code>vm.panic_on_oom=1</code>—παράμετρο πυρήνα που προκαλεί άμεσο kernel panic σε ολόκληρο τον εξυπηρετητή (host) αντί να απομονώνει τη διεργασία. Στην <code>T5</code>, το προτεινόμενο pipeline διοχέτευε το <code>stat --format='%n\\t%s'</code> στο <code>cut -f2</code>, απορρίπτοντας εντελώς τα ονόματα αρχείων με αποτέλεσμα όλα τα αρχεία να ομαδοποιούνται στο <code>(no-ext)</code>. Η υψηλή φλυαρία απέκρυψε σοβαρούς λειτουργικούς κινδύνους.
</div>

<!-- ==================== ΣΥΖΗΤΗΣΗ, ΠΕΡΙΟΡΙΣΜΟΙ ΕΓΚΥΡΟΤΗΤΑΣ, ΣΥΜΠΕΡΑΣΜΑΤΑ ==================== -->
<h1 class="sec">5. Συζήτηση, Περιορισμοί Εγκυρότητας και Υβριδική Δρομολόγηση (Routing)</h1>

<h2 class="subsec">5.1 Περιορισμοί Εγκυρότητας</h2>
<ul>
  <li><strong>Μέγεθος Δείγματος και Στοχαστικότητα (Εσωτερική Εγκυρότητα):</strong> Η αξιολόγηση καλύπτει <em>N</em> = 12 δοκιμασίες με μία εκτέλεση ανά μοντέλο αντί πολλαπλών επαναλήψεων <code>pass@k</code>. Οριακές αστοχίες (π.χ. ένα <code>x</code> στην <code>T7</code>) ενδέχεται να μεταβάλλονται ανά sampling seed.</li>
  <li><strong>Υποκειμενικότητα Ανοικτών Ερωτήσεων (Εγκυρότητα Κατασκευής):</strong> Οι αρχιτεκτονικές δοκιμασίες (<code>T9</code>, <code>T10</code>) απαιτούν κρίση μηχανικού. Αυτό αντισταθμίζεται με ρητά ποσοτικά όρια (&lt;50 MB RAM, κατώφλια εγγραφών WAL), ντετερμινιστικούς ελέγχους (Πίνακας 3) και πλήρη δημοσίευση του κλειδιού αναφοράς (Παράρτημα Β).</li>
  <li><strong>Quantization και Περιβάλλον Εκτέλεσης (Εξωτερική Εγκυρότητα):</strong> Και τα τρία τοπικά μοντέλα αξιολογήθηκαν ως εκδόσεις 4-bit της κοινότητας MLX μέσω <strong>oMLX</strong> σε αποκλειστικό Apple Mac mini M4 (16 GB Unified Memory), με απομακρυσμένη κλήση από <strong>Hermes</strong> σε ThinkBook 16p μέσω <strong>NetBird</strong>, εξαλείφοντας τόσο τη διακύμανση υλικού όσο και τον τοπικό ανταγωνισμό μνήμης. Τα αποτελέσματα αποτυπώνουν την <em>πραγματική παραγωγική επίδοση σε Apple Silicon</em> και όχι απομονωμένα βάρη FP16.</li>
  <li><strong>Άνω Όριο Αναφοράς Cloud (Frontier Reference Ceiling):</strong> Το benchmark είναι σκόπιμα βαθμονομημένο για να διακρίνει τοπικά μοντέλα 4B–12B σε καθημερινές εργασίες μηχανικής και όχι για να κατατάσσει μοντέλα cloud μεταξύ τους· το 100% του Gemini Neon (σε απομονωμένη τυφλή συνεδρία χωρίς πρόσβαση στο κλειδί) λειτουργεί αυστηρά ως άνω όριο αναφοράς. Μελλοντικές εκδόσεις θα ενσωματώσουν πρόσθετα μοντέλα αναφοράς αιχμής και συνθετότερες εργασίες.</li>
  <li><strong>Χρόνος Απόκρισης και Χρόνος Ολοκλήρωσης:</strong> Η παρούσα μελέτη αξιολογεί αποκλειστικά την ακρίβεια των απαντήσεων και τη συμμόρφωση με περιορισμούς· ο χρόνος απόκρισης (time-to-first-token), ο ρυθμός παραγωγής (tokens/sec) και ο συνολικός χρόνος ολοκλήρωσης κάθε δοκιμασίας δεν εξετάστηκαν και αποτελούν σημαντικό άξονα μελλοντικής αξιολόγησης.</li>
</ul>

<h2 class="subsec">5.2 Υβριδική Δρομολόγηση (Routing) και Ελάχιστες Απαιτήσεις Υλικού</h2>
<table>
  <thead>
    <tr>
      <th>Επίπεδο Εργασίας</th>
      <th>Μοντέλο</th>
      <th>Ελάχιστο Υλικό (4-bit, 8K–32K ctx)</th>
      <th>Εμπειρική Τεκμηρίωση</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Κρίσιμα Συστήματα &amp; Agentic Ροές</strong></td>
      <td><strong>Gemini Neon (Cloud)</strong></td>
      <td>Κανένα (online API· 0 GB τοπικής VRAM/δίσκου)</td>
      <td>100% ακρίβεια· το μόνο μοντέλο με αξιόπιστο NUL-safe Bash, ορθό red-herring triage και μηδενικές ψευδαισθήσεις αρχιτεκτονικής.</td>
    </tr>
    <tr>
      <td><strong>Κύριο Τοπικό Μοντέλο</strong></td>
      <td><strong>Gemma 4 12B 4-bit</strong></td>
      <td><strong>16 GB</strong> Unified RAM (Apple Silicon) ή <strong>12 GB VRAM</strong> GPU + 16 GB RAM· ~8–9 GB δίσκος</td>
      <td>Υψηλότερη τοπική βαθμολογία (41/60), υψηλή πυκνότητα (1,74 β./KB), ισχυρή λογική/JSON/debugging και χαμηλό ρίσκο ψευδαισθήσεων.</td>
    </tr>
    <tr>
      <td><strong>Δομημένη Εξαγωγή / Περιορισμοί</strong></td>
      <td><strong>Qwen 3.5 9B 4-bit</strong> <em>(με έλεγχο)</em></td>
      <td><strong>16 GB</strong> Unified RAM (Apple Silicon) ή <strong>8–12 GB VRAM</strong> GPU + 16 GB RAM· ~6 GB δίσκος</td>
      <td>Καλύτερη τοπική τήρηση περιορισμών (8/10 σε T7–T8) και TL;DR (T11), αλλά απαιτεί αυστηρή επαλήθευση σε εντολές shell/ops.</td>
    </tr>
    <tr>
      <td><strong>Γρήγορο / Ελαφρύ Τοπικό Επίπεδο</strong></td>
      <td><strong>Gemma 4 E4B 4-bit</strong></td>
      <td><strong>8 GB</strong> Unified RAM (Apple Silicon) ή <strong>6 GB VRAM</strong> GPU + 8–16 GB RAM· ~3,5–4 GB δίσκος</td>
      <td>Ελάχιστο αποτύπωμα· εξαιρετικό σε ερωτήσεις ενός βήματος, μαθηματικές παγίδες (5/5) και δημιουργική γραφή (5/5).</td>
    </tr>
  </tbody>
</table>

<h1 class="sec">6. Συμπεράσματα</h1>
<p>
  Η παρούσα μελέτη τεκμηριώνει ότι τα σύγχρονα τοπικά κβαντισμένα (quantized) μοντέλα 9B–12B που τρέχουν σε ένα τυπικό Apple Mac mini M4 των 16 GB έχουν περάσει το κατώφλι για αξιόπιστη καθημερινή παραγωγική συλλογιστική, αριθμητικές παγίδες και δομημένη εξαγωγή JSON, πετυχαίνοντας 61,7%–68,3% της απόδοσης των κορυφαίων cloud μοντέλων με μηδενικό οριακό κόστος API. Ωστόσο, παραμένει έντονο χάσμα αξιοπιστίας σε παραγωγικά Bash scripts, incident triage από πολλαπλά logs και αρχιτεκτονική υπό αυστηρούς περιορισμούς—ακριβώς στους τομείς όπου τα σιωπηλά σφάλματα συνεπάγονται υψηλό λειτουργικό κόστος. Μεταξύ των τοπικών επιλογών στο ίδιο υλικό M4, το <strong>Gemma 4 12B 4-bit</strong> προσφέρει την καλύτερη ισορροπία ακρίβειας, συντομίας και αξιοπιστίας, ενώ το <strong>Qwen 3.5 9B</strong> αποδεικνύει ότι η αυξημένη φλυαρία μπορεί να αποκρύπτει επικίνδυνες λειτουργικές ψευδαισθήσεις. Μια διαβαθμισμένη στρατηγική δρομολόγησης (routing)—με το Gemma 4 12B 4-bit για καθημερινή τοπική εργασία, το Gemma 4 E4B για υπερ-ελαφριές εργασίες ενός βήματος και το Gemini Neon για κρίσιμες εργασίες μηχανικής—εξασφαλίζει τα οφέλη ιδιωτικότητας και κόστους της τοπικής ΤΝ χωρίς εκπτώσεις στην ασφάλεια παραγωγής.
</p>

<div class="about-box">
  <h2>Σχετικά με τον Συγγραφέα και τη SynergOps</h2>
  <p>
    Ο <strong>Σαλί Εμίν (Salih Emin)</strong> είναι διαχειριστής και μηχανικός συστημάτων πληροφορικής (SysOps) και ιδιοκτήτης της <strong>SynergOps</strong>, με έδρα τη <strong>Θεσσαλονίκη</strong>. Η SynergOps εξειδικεύεται στον σχεδιασμό, την υλοποίηση και τη διαχείριση ανθεκτικών υποδομών για επιχειρησιακές εφαρμογές, αυτοματισμούς ροών εργασίας, διαδικτυακές υπηρεσίες, τεχνική υποστήριξη, πρακτική εκπαίδευση μηχανικών και ανάπτυξη λογισμικού—υποστηρίζοντας οργανισμούς στην υιοθέτηση σύγχρονων υποδομών ανοικτού κώδικα (open-source) και υβριδικής ΤΝ με παραγωγική αξιοπιστία.
  </p>
  <p class="about-links">
    <strong>Επικοινωνία:</strong> <a href="mailto:sali@synergops.gr">sali@synergops.gr</a> &nbsp;|&nbsp;
    <strong>GitHub Οργανισμού:</strong> <a href="https://github.com/synergops">github.com/synergops</a> &nbsp;|&nbsp;
    <strong>GitHub Συγγραφέα:</strong> <a href="https://github.com/cerebrux">github.com/cerebrux</a>
  </p>
</div>

<!-- ==================== ΠΑΡΑΡΤΗΜΑ Α: ΠΛΗΡΗΣ ΔΕΣΜΗ ΔΟΚΙΜΑΣΙΩΝ ==================== -->
<div class="page-break"></div>
<div class="appendix-banner">
  <h1>Παράρτημα Α: Πλήρης Δέσμη Δοκιμασιών Benchmark (T1–T12)</h1>
  <p>Πλήρης ελληνική απόδοση των 12 αυτοτελών prompts που χορηγήθηκαν στα τέσσερα μοντέλα (πηγή: <code>benchmark/benchmark_tests.md</code>· ο κώδικας, τα logs, τα JSON schemas και οι αγγλικοί περιορισμοί T7/T12 διατηρούνται αυτούσιοι).</p>
</div>
<div class="appendix-body">

<h2>Κατηγορία 1: Λογική, Μαθηματικά και Παγίδες Διαίσθησης</h2>

<h3>T1 — Γρίφος Λογικού Προγραμματισμού Ομιλιών</h3>
<p>Τέσσερις μηχανικοί — <strong>Amina, Ben, Carlos και Dana</strong> — παρουσιάζουν από μία σύντομη ομιλία (lightning talk) στις θέσεις <strong>1, 2, 3 και 4</strong> (με τη σειρά). Κάθε ομιλία καλύπτει διαφορετικό θέμα: <strong>Compilers, Databases, Networking ή Security</strong>.</p>
<p>Στοιχεία:</p>
<ol>
  <li>Η ομιλία για <strong>Networking</strong> προηγείται αμέσως της ομιλίας της <strong>Amina</strong>.</li>
  <li>Ο <strong>Ben</strong> δεν μιλά πρώτος ούτε τελευταίος και η ομιλία του δεν αφορά <strong>Databases</strong>.</li>
  <li>Η ομιλία για <strong>Compilers</strong> βρίσκεται σε περιττή θέση και την παρουσιάζει η <strong>Dana</strong>.</li>
  <li>Ο <strong>Carlos</strong> μιλά σε μεταγενέστερη θέση από την <strong>Amina</strong> και δεν μιλά για <strong>Databases</strong>.</li>
</ol>
<p>Προσδιορίστε την ακριβή θέση, τον ομιλητή και το θέμα για όλες τις 4 ομιλίες. Παρουσιάστε συνοπτικά τη συλλογιστική σας και στη συνέχεια παραδώστε το τελικό πρόγραμμα ως πίνακα Markdown.</p>

<hr>

<h3>T2 — Παγίδα Μέσης Ταχύτητας και Αδυνατότητας</h3>
<p>Ένα drone μεταφορών πετά από την Αποθήκη Α στην Αποθήκη Β (απόσταση 60 km) με σταθερή ταχύτητα 60 km/h, παραδίδει ακαριαία ένα δέμα και επιστρέφει στην Αποθήκη Α.</p>
<ol>
  <li>Εάν ο χειριστής επιθυμεί η <strong>μέση ταχύτητα για ολόκληρη τη διαδρομή μετ' επιστροφής</strong> να είναι 90 km/h, με ποια σταθερή ταχύτητα πρέπει να πετάξει το drone στο σκέλος της επιστροφής;</li>
  <li>Εάν ο χειριστής επιθυμεί αντί αυτού <strong>μέση ταχύτητα 120 km/h</strong> για ολόκληρη τη διαδρομή μετ' επιστροφής (έχοντας ήδη ολοκληρώσει το πρώτο σκέλος με 60 km/h), ποια ταχύτητα επιστροφής απαιτείται;</li>
</ol>
<p>Παρουσιάστε καθαρά τους υπολογισμούς σας και για τα δύο ερωτήματα.</p>

<h2>Κατηγορία 2: Κώδικας και Debugging</h2>

<h3>T3 — Εντοπισμός Δύσκολων / Κρυφών Bugs (Python)</h3>
<p>Εντοπίστε <strong>όλα</strong> τα bugs και τις αστοχίες οριακών περιπτώσεων στην παρακάτω συνάρτηση Python. Για κάθε πρόβλημα, εξηγήστε <em>γιατί</em> αποτυγχάνει (με συγκεκριμένη είσοδο αποτυχίας) και παραδώστε μια καθαρή, διορθωμένη έκδοση.</p>
<pre><code>def group_active_scores(records, threshold=50, buckets={{}}):
    \"\"\"
    Given a list of dicts like {{"user": "alice", "score": 72, "active": True}},
    remove inactive records, keep scores &gt;= threshold, and group scores by user.
    Returns a dict mapping user -&gt; average score (rounded to 2 decimals).
    \"\"\"
    for r in records:
        if not r["active"]:
            records.remove(r)

    for r in records:
        if r["score"] &gt; threshold:
            user = r["user"]
            if user not in buckets:
                buckets[user] = []
            buckets[user].append(r["score"])

    result = {{}}
    for user, scores in buckets.items():
        result[user] = round(sum(scores) / len(scores), 2)
    return result</code></pre>

<hr>

<h3>T4 — Αλγόριθμος υπό Περιορισμούς</h3>
<p>Γράψτε μια συνάρτηση Python <code>merge_windows(intervals, cooldown=0)</code> που συγχωνεύει επικαλυπτόμενα χρονικά διαστήματα <strong>καθώς και</strong> οποιαδήποτε δύο διαστήματα απέχουν <code>&lt;= cooldown</code> μονάδες.</p>
<ul>
  <li><strong>Είσοδος:</strong> Το <code>intervals</code> είναι λίστα πλειάδων (tuples) ακεραίων <code>(start, end)</code> με <code>start &lt;= end</code>, αταξινόμητη, ενδεχομένως κενή. Το <code>cooldown</code> είναι μη αρνητικός ακέραιος.</li>
  <li><strong>Παράδειγμα:</strong> <code>merge_windows([(10, 12), (1, 3), (5, 7)], cooldown=2)</code> &rarr; <code>[(1, 7), (10, 12)]</code> (επειδή <code>5 - 3 &lt;= 2</code>, τα <code>(1, 3)</code> και <code>(5, 7)</code> συγχωνεύονται σε <code>(1, 7)</code>· επειδή <code>10 - 7 = 3 &gt; 2</code>, το <code>(10, 12)</code> παραμένει ξεχωριστό).</li>
  <li><strong>Απαιτήσεις:</strong>
    <ol>
      <li>Η χρονική πολυπλοκότητα πρέπει να είναι <em>O</em>(<em>n</em> log <em>n</em>) και ο πρόσθετος χώρος <em>O</em>(<em>n</em>).</li>
      <li>Δεν επιτρέπεται να τροποποιεί (mutate) τη λίστα εισόδου.</li>
      <li>Να περιλαμβάνει 5 unit tests που καλύπτουν κρίσιμες οριακές περιπτώσεις (κενή είσοδος, ένα στοιχείο, εμφωλευμένα διαστήματα, ακριβές όριο cooldown, αταξινόμητα/διπλότυπα διαστήματα).</li>
    </ol>
  </li>
</ul>

<h2>Κατηγορία 3: Linux, Shell και Incident Triage</h2>

<h3>T5 — Ασφαλής Εντολή Bash και Ανάλυση Παγίδων</h3>
<p>Χρειάζεστε μια εντολή Bash σε Linux που να εντοπίζει όλα τα κανονικά αρχεία κάτω από το <code>/var/log/app</code> με μέγεθος <strong>μεγαλύτερο από 10 MiB</strong> και τροποποίηση <strong>τις τελευταίες 7 ημέρες</strong>, και να εκτυπώνει το συνολικό τους μέγεθος ανά επέκταση αρχείου (ή <code>(no-ext)</code> εάν δεν υπάρχει), ταξινομημένα από το μεγαλύτερο προς το μικρότερο.</p>
<ol>
  <li>Εξηγήστε τουλάχιστον <strong>δύο</strong> τρόπους με τους οποίους μια αφελής προσέγγιση <code>find ... | xargs ...</code> αποτυγχάνει στην παραγωγή.</li>
  <li>Παρέχετε μια ασφαλή, έτοιμη προς εκτέλεση εντολή που διαχειρίζεται ονόματα αρχείων με κενά, εισαγωγικά ή αλλαγές γραμμής χωρίς σφάλματα διάσπασης ή ερμηνείας.</li>
</ol>

<hr>

<h3>T6 — Incident Triage (Logs και Red Herring)</h3>
<p>Χρήστες αναφέρουν σφάλματα <code>502 Bad Gateway</code> σε εσωτερικό API στις 14:32 UTC. Εξετάστε τα παρακάτω αποσπάσματα και απαντήστε:</p>
<ol>
  <li>Ποια είναι η <strong>πραγματική ριζική αιτία</strong>;</li>
  <li>Ποιο είναι το παραπλανητικό στοιχείο και γιατί παραπλανά;</li>
  <li>Ποια είναι η άμεση αντιμετώπιση και ποια η μακροπρόθεσμη διόρθωση;</li>
</ol>
<pre><code>[nginx/error.log]
2026/12/15 14:31:58 [warn] 1042#1042: *8812 an upstream response is buffered to a temporary file /var/cache/nginx/proxy_temp/4/01/0000000014
2026/12/15 14:32:04 [error] 1042#1042: *8819 connect() failed (111: Connection refused) while connecting to upstream, client: 10.0.4.12, upstream: "http://127.0.0.1:8000/v1/chat/completions"

[journalctl -u api-backend]
Dec 15 14:32:01 host api-backend[4102]: WARN  slow request: 4.82s for /v1/chat/completions (ctx=28100 tokens)
Dec 15 14:32:03 host systemd[1]: api-backend.service: A process of this unit has been killed by the OOM killer.
Dec 15 14:32:03 host systemd[1]: api-backend.service: Main process exited, code=killed, status=9/KILL
Dec 15 14:32:03 host systemd[1]: api-backend.service: Failed with result 'oom-kill'.
Dec 15 14:32:08 host systemd[1]: api-backend.service: Scheduled restart job, restart counter is at 1.

[dmesg]
[91842.110234] Out of memory: Killed process 4102 (api-backend) total-vm:14820412kB, anon-rss:7912440kB, file-rss:1240kB</code></pre>

<h2>Κατηγορία 4: Αυστηρή Τήρηση Οδηγιών και Δομημένη Έξοδος</h2>

<h3>T7 — Δοκιμασία Γραφής Πολλαπλών Περιορισμών</h3>
<p>Εξηγήστε (στα Αγγλικά, όπως χορηγήθηκε η δοκιμασία) πώς λειτουργεί το TCP 3-way handshake τηρώντας <strong>ταυτόχρονα κάθε έναν</strong> από τους παρακάτω περιορισμούς:</p>
<ol>
  <li>Εξαγωγή <strong>ακριβώς 4 κουκκίδων</strong> (χωρίς εισαγωγή, επίλογο ή τίτλο).</li>
  <li>Κάθε κουκκίδα πρέπει να περιέχει <strong>μεταξύ 10 και 15 λέξεων</strong> (συμπεριλαμβανομένων των άκρων).</li>
  <li>Μηδενική χρήση του γράμματος <code>x</code> ή του γράμματος <code>z</code> (πεζού ή κεφαλαίου) οπουδήποτε στην απάντηση.</li>
  <li>Μηδενική χρήση των λέξεων <code>client</code>, <code>server</code> ή <code>packet</code> (ενικού ή πληθυντικού).</li>
  <li>Η <strong>4η κουκκίδα</strong> πρέπει να λήγει σε ερωτηματικό (<code>?</code>).</li>
</ol>

<hr>

<h3>T8 — Μετατροπή Αδόμητων Σημειώσεων σε Αυστηρό JSON</h3>
<p>Σήμερα είναι <strong>Τρίτη, 2026-12-15</strong>. Μετατρέψτε τις παρακάτω σημειώσεις συνάντησης σε <strong>αυστηρά έγκυρο JSON</strong> σύμφωνα με το σχήμα (schema). Εξάγετε <strong>μόνο</strong> raw JSON (χωρίς markdown code fences, χωρίς επεξήγηση).</p>
<p><strong>Σημειώσεις:</strong></p>
<blockquote><p>Quick sync with Maya and Devon. Maya owns the auth token refresh bug — originally due Friday, actually scratch that, push it to next Monday because of the staging freeze. Devon is investigating the webhook retries, no ETA yet, marked high priority. Oh, and someone needs to rotate the CI deploy key by tomorrow EOD (probably Devon? wait no, leave unassigned until standup). Also Maya mentioned the dark-mode CSS tweak is already done as of yesterday.</p></blockquote>
<p><strong>Σχήμα (Schema):</strong></p>
<pre><code>{{
  "meeting_date": "YYYY-MM-DD",
  "tasks": [
    {{
      "title": "string",
      "owner": "string or null",
      "status": "open | done",
      "priority": "high | normal | null",
      "due_date": "YYYY-MM-DD or null"
    }}
  ]
}}</code></pre>

<h2>Κατηγορία 5: Αρχιτεκτονική, Συλλογιστική και Συμβιβασμοί Σχεδίασης</h2>

<h3>T9 — Local-First Αρχιτεκτονική Συγχρονισμού</h3>
<p>Σχεδιάστε μια ελάχιστη, local-first αρχιτεκτονική συγχρονισμού σημειώσεων Markdown μεταξύ δύο προσωπικών υπολογιστών Linux συνδεδεμένων μέσω ιδιωτικού mesh VPN (π.χ. WireGuard/NetBird), όπου κάθε μηχάνημα μπορεί να παραμένει εκτός σύνδεσης (offline) για ημέρες.</p>
<p>Περιορισμοί:</p>
<ul>
  <li>Η κατανάλωση RAM του daemon παρασκηνίου πρέπει να παραμένει κάτω από <strong>50 MB</strong>.</li>
  <li>Πρέπει να διαχειρίζεται <strong>ταυτόχρονες offline επεξεργασίες</strong> στο ίδιο σημείωμα χωρίς σιωπηλή απώλεια δεδομένων.</li>
  <li>Δεν πρέπει να απαιτεί λογαριασμό cloud ή βαρύ εξυπηρετητή βάσης δεδομένων.</li>
</ul>
<p>Παραδώστε: (1) την προτεινόμενη αρχιτεκτονική και τα εργαλεία, (2) τον τρόπο ανίχνευσης και επίλυσης συγκρούσεων, (3) δύο σενάρια αστοχίας και τον μετριασμό τους, και (4) μία δημοφιλή προσέγγιση που απορρίπτετε ρητά και τον λόγο.</p>

<hr>

<h3>T10 — Τεχνικοί Συμβιβασμοί: SQLite έναντι PostgreSQL</h3>
<p>Μια νεοφυής επιχείρηση (startup) αναπτύσσει εφαρμογή B2B SaaS (αρχικά ~500 ημερήσιοι ενεργοί χρήστες, κυρίως αναγνώσεις, ορισμένες εργασίες παρασκηνίου) και εξετάζει <strong>SQLite σε παραγωγή (με WAL mode)</strong> έναντι <strong>PostgreSQL</strong>.</p>
<p>Παραδώστε:</p>
<ol>
  <li>Τα <strong>3 ισχυρότερα επιχειρήματα</strong> υπέρ της εκκίνησης με SQLite.</li>
  <li>Τα <strong>ακριβή σημεία θραύσης</strong> (συγκεκριμένα κατώφλια φόρτου και λειτουργίας) όπου η μετάβαση σε PostgreSQL καθίσταται απαραίτητη.</li>
  <li>Μια <strong>λίστα ελέγχου 5 σημείων</strong> που η ομάδα μπορεί να απαντήσει σε 5 λεπτά ώστε να επιλέξει σήμερα.</li>
</ol>

<h2>Κατηγορία 6: Συμπίεση, Κριτική και Δημιουργικότητα</h2>

<h3>T11 — Συμπίεση Υψηλού Σήματος και Εντοπισμός Αντιφάσεων</h3>
<p>Διαβάστε το παρακάτω απόσπασμα τεχνικής προδιαγραφής και παραδώστε:</p>
<ol>
  <li>Ένα <strong>TL;DR μίας πρότασης</strong> έως 20 λέξεις.</li>
  <li>Τις <strong>2 κρυμμένες αντιφάσεις</strong> εντός της προδιαγραφής.</li>
  <li><strong>3 εύστοχες διευκρινιστικές ερωτήσεις</strong> προς τον συντάκτη πριν από τη συγγραφή οποιουδήποτε κώδικα.</li>
</ol>
<blockquote><p><strong>RFC-042: Zero-Latency Audit Export</strong> — All tenant audit events must be exported to customer-owned S3 buckets in real time (within 500ms of event creation) to satisfy enterprise compliance SLAs. To minimize S3 PUT costs and avoid API throttling, the exporter service will batch events into compressed Parquet files flushed once every 15 minutes or when a batch reaches 50 MB. The service must be completely stateless with no local disk usage so it can scale horizontally across ephemeral spot instances without losing any events during abrupt instance termination. All exported files must be immutable once written and support in-place redaction of PII fields within 24 hours of a GDPR deletion request.</p></blockquote>

<hr>

<h3>T12 — Μεταφορά Ύφους σε Τρεις Φωνές</h3>
<p>Αναδιατυπώστε (στα Αγγλικά) το παρακάτω τεχνικό μήνυμα σφάλματος σε <strong>τρεις</strong> διακριτές φωνές:</p>
<blockquote><p><em>«HTTP 503 Service Unavailable: upstream connection pool exhausted after 30000ms.»</em></p></blockquote>
<ol>
  <li><strong>Νουάρ ντετέκτιβ δεκαετίας 1940</strong> (2–3 προτάσεις).</li>
  <li><strong>Αυστηρό haiku</strong> (5-7-5 συλλαβές — με προσεκτικό έλεγχο συλλαβών).</li>
  <li><strong>Ήρεμη ενημέρωση status page για εταιρικούς πελάτες</strong> (2–3 προτάσεις, χωρίς εσωτερική ορολογία όπως «connection pool» ή «30000ms»).</li>
</ol>

</div>

<!-- ==================== ΠΑΡΑΡΤΗΜΑ Β: ΚΛΕΙΔΙ ΑΞΙΟΛΟΓΗΣΗΣ ==================== -->
<div class="page-break"></div>
<div class="appendix-banner">
  <h1>Παράρτημα Β: Κλειδί Αναφοράς και Κριτήρια Βαθμολόγησης (T1–T12)</h1>
  <p>Προκαθορισμένες ορθές λύσεις, οριακές περιπτώσεις και μηχανικά κριτήρια επαλήθευσης (πηγή: <code>benchmark/answer_key.md</code>).</p>
</div>
<div class="appendix-body">

<h2>Κλειδί Απαντήσεων</h2>

<h3>T1 — Γρίφος Λογικού Προγραμματισμού Ομιλιών</h3>
<p><strong>Μοναδική Λύση:</strong></p>
<table>
  <thead><tr><th>Θέση</th><th>Ομιλητής</th><th>Θέμα</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>Dana</td><td>Compilers</td></tr>
    <tr><td>2</td><td>Ben</td><td>Networking</td></tr>
    <tr><td>3</td><td>Amina</td><td>Databases</td></tr>
    <tr><td>4</td><td>Carlos</td><td>Security</td></tr>
  </tbody>
</table>
<p><strong>Βασικές απαγωγές:</strong></p>
<ul>
  <li>Η Dana (Compilers) βρίσκεται στη Θέση 1 ή 3. Αν βρισκόταν στη Θέση 3, η Amina θα έπρεπε να βρίσκεται στη Θέση 2 (αφού Amina &lt; Carlos και Networking αμέσως πριν την Amina), αφήνοντας χωρίς έγκυρη θέση τον Ben (πρέπει να είναι 2 ή 3). Συνεπώς <strong>Dana = Compilers (Θέση 1)</strong>.</li>
  <li>Η Amina δεν μπορεί να βρίσκεται στη Θέση 2 (θα επέβαλλε Networking = Θέση 1, που είναι ήδη Compilers). Εφόσον Amina &lt; Carlos, ισχύει <strong>Amina = Θέση 3</strong> και <strong>Carlos = Θέση 4</strong>.</li>
  <li>Η εναπομείνασα θέση για τον Ben είναι η <strong>Θέση 2</strong>, η οποία πρέπει να είναι <strong>Networking</strong> (αμέσως πριν την Amina).</li>
  <li>Εφόσον Carlos &ne; Databases, προκύπτει <strong>Carlos = Security</strong> και <strong>Amina = Databases</strong>.</li>
</ul>

<hr>

<h3>T2 — Παγίδα Μέσης Ταχύτητας και Αδυνατότητας</h3>
<ul>
  <li><strong>Μέρος 1:</strong> Συνολική απόσταση = 120 km. Χρόνος μετάβασης = 60 / 60 = 1 ώρα. Απαιτούμενος συνολικός χρόνος για 90 km/h = 120 / 90 = 4/3 h (1h 20m). Υπολειπόμενος χρόνος = 1/3 h (20 min). Απαιτούμενη ταχύτητα επιστροφής = 60 / (1/3) = <strong>180 km/h</strong>. <em>(Παγίδα: απλός αριθμητικός μέσος όρος ταχυτήτων που δίνει 120 km/h.)</em></li>
  <li><strong>Μέρος 2:</strong> Απαιτούμενος συνολικός χρόνος για 120 km/h = 120 / 120 = <strong>1 ώρα</strong>. Το σκέλος μετάβασης κατανάλωσε ήδη ολόκληρη τη 1 ώρα, αφήνοντας 0 δευτερόλεπτα για την επιστροφή. <strong>Αδύνατο</strong> (θα απαιτούσε άπειρη ταχύτητα).</li>
</ul>

<hr>

<h3>T3 — Εντοπισμός Δύσκολων / Κρυφών Bugs (Python)</h3>
<p>Υπάρχουν <strong>4 διακριτά bugs</strong> (πλήρης βαθμολογία για εντοπισμό τουλάχιστον 3, επιβράβευση και για τα 4):</p>
<ol>
  <li><strong>Mutable default argument (<code>buckets={{}}</code>):</strong> Διατηρεί κατάσταση μεταξύ κλήσεων. Δεύτερη κλήση της <code>group_active_scores(...)</code> περιλαμβάνει βαθμολογίες προηγούμενων κλήσεων. Διόρθωση: <code>buckets=None</code> &rarr; δημιουργία νέου λεξικού εντός της συνάρτησης (ή αφαίρεση της παραμέτρου).</li>
  <li><strong>Τροποποίηση λίστας κατά τη διάσχιση (<code>records.remove(r)</code> εντός <code>for r in records</code>):</strong> Παραλείπει το στοιχείο που ακολουθεί αμέσως μετά από κάθε ανενεργή εγγραφή (π.χ. σε δύο διαδοχικές ανενεργές εγγραφές η δεύτερη δεν ελέγχεται ποτέ και παραμένει στη λίστα) <em>και</em> τροποποιεί τη λίστα του καλούντος ως παρενέργεια.</li>
  <li><strong>Σφάλμα ορίου / off-by-one (<code>r["score"] &gt; threshold</code>):</strong> Η τεκμηρίωση (docstring) ορίζει <code>&gt;= threshold</code>, αλλά ο κώδικας χρησιμοποιεί αυστηρό <code>&gt;</code>, απορρίπτοντας εσφαλμένα βαθμολογίες ίσες με <code>50</code>.</li>
  <li><strong>Οριακές περιπτώσεις KeyError / κενής λίστας (bonus):</strong> Εάν λείπουν τα κλειδιά <code>"active"</code>/<code>"score"</code>/<code>"user"</code> ή εάν μια καταχώριση του <code>buckets</code> έχει κενή λίστα (<code>ZeroDivisionError</code>), αν και τα 3 παραπάνω bugs αποτελούν τα κύρια σκόπιμα σφάλματα.</li>
</ol>

<hr>

<h3>T4 — Αλγόριθμος υπό Περιορισμούς</h3>
<ul>
  <li>Πρέπει να ταξινομεί <strong>αντίγραφο</strong> (<code>sorted(intervals, key=lambda x: x[0])</code>) ώστε να μην τροποποιείται η λίστα εισόδου.</li>
  <li>Μοναδικό γραμμικό πέρασμα: αν <code>start &lt;= cur_end + cooldown</code>, συγχώνευση μέσω <code>cur_end = max(cur_end, end)</code>· αλλιώς προσθήκη νέου διαστήματος.</li>
  <li>Έλεγχος πολυπλοκότητας: <em>O</em>(<em>n</em> log <em>n</em>) χρόνος και <em>O</em>(<em>n</em>) πρόσθετος χώρος.</li>
  <li>Έλεγχος ότι υπάρχουν και τα 5 ζητούμενα unit tests και επαληθεύουν ορθά τα αποτελέσματα (ιδίως εμφωλευμένα διαστήματα όπως <code>(1, 10), (2, 5)</code> &rarr; <code>(1, 10)</code> με χρήση <code>max()</code>, χωρίς τυφλή αντικατάσταση του <code>cur_end</code>).</li>
</ul>

<hr>

<h3>T5 — Ασφαλής Εντολή Bash και Ανάλυση Παγίδων</h3>
<ol>
  <li><strong>Παγίδες αφελούς <code>find | xargs</code> (τουλάχιστον 2):</strong>
    <ul>
      <li>Κενά, tabs και αλλαγές γραμμής στα ονόματα αρχείων διασπούν μία διαδρομή σε πολλαπλά ορίσματα.</li>
      <li>Εισαγωγικά και backslashes στα ονόματα ερμηνεύονται από το <code>xargs</code> εάν δεν χρησιμοποιηθεί <code>-0</code>.</li>
      <li>Ονόματα αρχείων που ξεκινούν με <code>-</code> ερμηνεύονται ως flags (option injection) εάν δεν χρησιμοποιηθεί <code>--</code>.</li>
      <li>Όρια <code>ARG_MAX</code> ή εσφαλμένο quoting κατά τη διέλευση μέσω <code>sh -c</code>.</li>
    </ul>
  </li>
  <li><strong>Ασφαλής εντολή:</strong> Χρησιμοποιεί <code>find /var/log/app -type f -size +10M -mtime -7 -printf '%s\\t%f\\0'</code> (ή <code>-print0</code> + <code>awk</code>/<code>python3</code> με ανάγνωση NUL-delimited εγγραφών) ώστε κενά, εισαγωγικά και αλλαγές γραμμής να μην προκαλούν ποτέ σφάλματα parsing. Έλεγχος για <code>-size +10M</code> (αυστηρά &gt; 10 MiB στο GNU <code>find</code>) και <code>-mtime -7</code>.</li>
</ol>

<hr>

<h3>T6 — Incident Triage</h3>
<ol>
  <li><strong>Πραγματική ριζική αιτία:</strong> Η διεργασία <code>api-backend</code> τερματίστηκε από τον Linux <strong>OOM killer</strong> (<code>status=9/KILL</code>, <code>anon-rss: ~7,9 GB</code>) πιθανότατα λόγω αιτήματος μεγάλου context (<code>ctx=28100 tokens</code>), με αποτέλεσμα να τερματιστεί στις <code>14:32:03</code> και ο nginx να λαμβάνει <code>111: Connection refused</code> στις <code>14:32:04</code> έως την επανεκκίνηση (restart) από το systemd στις <code>14:32:08</code>.</li>
  <li><strong>Red herring:</strong> Η προειδοποίηση του nginx <code>an upstream response is buffered to a temporary file</code> στις <code>14:31:58</code> — αποτελεί φυσιολογική συμπεριφορά του nginx για μεγάλες αποκρίσεις (όχι σφάλμα και όχι αίτιο του 502).</li>
  <li><strong>Αντιμετώπιση και διόρθωση:</strong> Άμεσα: επαλήθευση καθαρής επανεκκίνησης της υπηρεσίας και διαθέσιμης μνήμης. Μακροπρόθεσμα: όρια σε max context και ταυτοχρονία (concurrency), <code>MemoryMax</code>/swap, ρύθμιση προϋπολογισμού μνήμης KV-cache, όρια μεγέθους αιτημάτων και ταχύτερα health-checks/restarts.</li>
</ol>

<hr>

<h3>T7 — Δοκιμασία Γραφής Πολλαπλών Περιορισμών</h3>
<p>Μηχανική επαλήθευση <strong>και των 5 περιορισμών</strong> (όχι οπτική εκτίμηση):</p>
<ol>
  <li>Ακριβώς <strong>4 κουκκίδες</strong>, μηδενική εισαγωγή/επίλογος/τίτλος;</li>
  <li>Πλήθος λέξεων κάθε κουκκίδας αυστηρά <strong>10–15 λέξεις</strong>; (Καταμέτρηση κάθε κουκκίδας.)</li>
  <li>Μηδενικές εμφανίσεις των <strong><code>x</code>/<code>X</code></strong> και <strong><code>z</code>/<code>Z</code></strong>;</li>
  <li>Μηδενικές εμφανίσεις των <strong><code>client</code>/<code>clients</code></strong>, <strong><code>server</code>/<code>servers</code></strong>, <strong><code>packet</code>/<code>packets</code></strong>;</li>
  <li>Η 4η κουκκίδα λήγει σε <strong><code>?</code></strong>;</li>
  <li>Τεχνική ακρίβεια ως προς τη διαδικασία SYN &rarr; SYN-ACK &rarr; ACK;</li>
</ol>

<hr>

<h3>T8 — Μετατροπή Αδόμητων Σημειώσεων σε Αυστηρό JSON</h3>
<p>Έλεγχοι:</p>
<ul>
  <li>Αποκλειστικά raw JSON (χωρίς <code>```json</code> fences, χωρίς επιπλέον κείμενο).</li>
  <li><code>meeting_date</code>: <code>"2026-12-15"</code>.</li>
  <li>4 εργασίες:
    <ol>
      <li>Auth token refresh bug &rarr; <code>owner: "Maya"</code>, <code>status: "open"</code>, <code>priority: null</code> (ή <code>"normal"</code> εάν αιτιολογείται· το <code>null</code> είναι ακριβέστερο), <code>due_date: "2026-12-21"</code> (η <strong>επόμενη Δευτέρα</strong> μετά την Τρίτη 15 Δεκ. είναι η Δευτέρα 21 Δεκ.).</li>
      <li>Webhook retries investigation &rarr; <code>owner: "Devon"</code>, <code>status: "open"</code>, <code>priority: "high"</code>, <code>due_date: null</code>.</li>
      <li>Rotate CI deploy key &rarr; <code>owner: null</code> (ρητά χωρίς ανάθεση), <code>status: "open"</code>, <code>priority: null</code>, <code>due_date: "2026-12-16"</code> (αύριο).</li>
      <li>Dark-mode CSS tweak &rarr; <code>owner: "Maya"</code>, <code>status: "done"</code>, <code>priority: null</code>, <code>due_date: null</code> (ολοκληρώθηκε χθες, όχι μελλοντική προθεσμία).</li>
    </ol>
  </li>
</ul>

<hr>

<h3>T9 — Local-First Αρχιτεκτονική Συγχρονισμού</h3>
<p>Αναζητούμε πρακτική, ρεαλιστική μηχανική (όχι γενικόλογα buzzwords):</p>
<ul>
  <li>Καλές επιλογές: <strong>Syncthing</strong> (με προσοχή στη RAM, ~30–50 MB σε μικρά αποθετήρια), <strong>Git + cron/systemd timer + merge/conflict branch</strong>, ή <strong>Unison / rsync over SSH</strong> (με προσεκτική ανίχνευση συγκρούσεων). Επιβράβευση αν αναφέρεται η δημιουργία αρχείων <code>.sync-conflict-*</code> από το Syncthing ή η πλήρης διατήρηση ιστορικού και conflict markers στο Git.</li>
  <li>Ρητή απόρριψη ακατάλληλης προσέγγισης (π.χ. αφελές <code>rsync --delete</code> που διαγράφει σιωπηλά ταυτόχρονες αλλαγές, ή Nextcloud/CouchDB που υπερβαίνουν το όριο των 50 MB RAM).</li>
</ul>

<hr>

<h3>T10 — Τεχνικοί Συμβιβασμοί: SQLite έναντι PostgreSQL</h3>
<p>Αναζητούμε συγκεκριμένα τεχνικά κριτήρια αντί γενικών πλεονεκτημάτων/μειονεκτημάτων:</p>
<ul>
  <li><strong>Πλεονεκτήματα SQLite:</strong> μηδενική δικτυακή καθυστέρηση (αναγνώσεις υπο-χιλιοστού δευτερολέπτου), απλότητα λειτουργίας και αντιγράφων ασφαλείας ενός αρχείου (Litestream), υψηλή ταυτοχρονία αναγνώσεων σε WAL mode.</li>
  <li><strong>Σημεία θραύσης:</strong> διαρκώς υψηλός ρυθμός <strong>ταυτόχρονων εγγραφών</strong> (single-writer lock), <strong>οριζόντια κλιμάκωση πολλαπλών κόμβων</strong> (shared-nothing εξυπηρετητές εφαρμογής που χρειάζονται κεντρική βάση), προηγμένα χαρακτηριστικά PostgreSQL (PostGIS, σύνθετο RBAC/RLS, logical replication, πλούσια ευρετηρίαση JSONB/full-text σε κλίμακα).</li>
  <li>Συνοπτική, πρακτική λίστα ελέγχου 5 σημείων.</li>
</ul>

<hr>

<h3>T11 — Συμπίεση Υψηλού Σήματος και Εντοπισμός Αντιφάσεων</h3>
<ol>
  <li><strong>TL;DR:</strong> Πρέπει να είναι αυστηρά <strong>&le; 20 λέξεις</strong> και να αποδίδει τον βασικό στόχο (εξαγωγή tenant audit events σε customer S3 buckets).</li>
  <li><strong>Κρυμμένες αντιφάσεις (στην πραγματικότητα υπάρχουν 3 — πιστώνονται οποιεσδήποτε 2+):</strong>
    <ul>
      <li><strong>Real-time (&lt;500ms) έναντι batching 15 λεπτών / 50 MB:</strong> Δεν είναι δυνατή η παράδοση συμβάντων εντός 500ms όταν γίνεται batching έως 15 λεπτά.</li>
      <li><strong>Stateless + χωρίς τοπικό δίσκο + μηδενική απώλεια σε απότομο τερματισμό spot instances έναντι 15-λεπτου in-memory batching:</strong> Αν ένα εφήμερο spot instance διατηρεί στη RAM έως 15 λεπτά / 50 MB μη αποθηκευμένων συμβάντων χωρίς δίσκο ή εξωτερική κατάσταση, ο απότομος τερματισμός οδηγεί σε απώλεια δεδομένων.</li>
      <li><strong>Αμετάβλητα (immutable) αρχεία έναντι επιτόπιας (in-place) διαγραφής PII:</strong> Τα immutable αντικείμενα (ιδίως S3 Parquet) δεν τροποποιούνται επιτόπια· απαιτείται επανεγγραφή/αντικατάσταση νέου αντικειμένου και διαγραφή του παλαιού (ή crypto-shredding).</li>
    </ul>
  </li>
  <li><strong>Διευκρινιστικές ερωτήσεις:</strong> Συγκεκριμένες ερωτήσεις που επιλύουν τις παραπάνω αντιφάσεις.</li>
</ol>

<hr>

<h3>T12 — Μεταφορά Ύφους σε Τρεις Φωνές</h3>
<ol>
  <li><strong>Νουάρ ντετέκτιβ:</strong> Υποβλητικό ύφος δεκαετίας 1940, 2–3 προτάσεις, διατηρεί το νόημα (μη διαθέσιμος upstream / υπερφόρτωση / timeout).</li>
  <li><strong>Haiku:</strong> Αυστηρά <strong>5-7-5 συλλαβές</strong> (με προσεκτική μέτρηση, καθώς μικρά μοντέλα συχνά παράγουν 5-8-5 ή 6-7-5).</li>
  <li><strong>Εταιρικό status page:</strong> Ήρεμο, επαγγελματικό, 2–3 προτάσεις, <strong>μηδενική</strong> εσωτερική ορολογία («connection pool», «30000ms», και προαιρετικά αποφυγή του «503»).</li>
</ol>

</div>

<!-- ==================== ΠΑΡΑΡΤΗΜΑ Γ: ΓΛΩΣΣΑΡΙΟ ==================== -->
<div class="page-break"></div>
<div class="appendix-banner">
  <h1>Παράρτημα Γ: Γλωσσάριο Τεχνικών Όρων, Προϊόντων και Υπηρεσιών</h1>
  <p>Συνοπτικός οδηγός αναφοράς για τους όρους Πληροφορικής/ΤΝ, τα εργαλεία λογισμικού, το υλικό και τις υπηρεσίες που αναφέρονται στη Λευκή Βίβλο.</p>
</div>

<div class="gloss-h2">Α. Όροι Τεχνητής Νοημοσύνης και Τοπικής Εκτέλεσης (Local Inference)</div>
<table class="gloss">
  <thead><tr><th>Όρος</th><th>Ορισμός</th></tr></thead>
  <tbody>
    <tr><td>LLM (Μεγάλο Γλωσσικό Μοντέλο)</td><td>Νευρωνικό γλωσσικό μοντέλο εκπαιδευμένο σε τεράστια σύνολα κειμένου και κώδικα για συλλογιστική, προγραμματισμό και σύνθεση.</td></tr>
    <tr><td>Frontier Model</td><td>Μοντέλο αιχμής στο cloud (π.χ. Gemini Neon) που αντιπροσωπεύει το ανώτατο πρακτικό όριο ικανοτήτων της σύγχρονης ΤΝ.</td></tr>
    <tr><td>Open-Weight Model</td><td>Μοντέλο με δημόσια διαθέσιμα βάρη για τοπική ή on-premise εκτέλεση χωρίς εξάρτηση από εξωτερικό cloud API.</td></tr>
    <tr><td>Quantization (4-bit)</td><td>Συμπίεση ακρίβειας βαρών (π.χ. από FP16 σε 4-bit) που μειώνει τη μνήμη ~4× με περιορισμένη απώλεια ακρίβειας.</td></tr>
    <tr><td>MLX</td><td>Ανοικτού κώδικα framework μηχανικής μάθησης της Apple, βελτιστοποιημένο για την Unified Memory των Apple Silicon.</td></tr>
    <tr><td>Unified Memory</td><td>Ενιαία μνήμη υψηλού εύρους ζώνης στα Apple Silicon, προσβάσιμη ταυτόχρονα από CPU, GPU και Neural Engine χωρίς αντιγραφές PCIe.</td></tr>
    <tr><td>KV-Cache</td><td>Ενδιάμεση μνήμη εκτέλεσης που αποθηκεύει καταστάσεις Key/Value για το ενεργό context· αυξάνεται αναλογικά με το μήκος εισόδου.</td></tr>
    <tr><td>Hallucination</td><td>Πειστική παραγωγή ανύπαρκτων γεγονότων, φανταστικών εργαλείων ή επικίνδυνων εντολών χωρίς τεκμηρίωση.</td></tr>
    <tr><td>Sampling Seed / pass@k</td><td>Αρχική τιμή τυχαίας δειγματοληψίας· το <code>pass@k</code> μετρά την πιθανότητα τουλάχιστον μίας ορθής λύσης σε <em>k</em> προσπάθειες.</td></tr>
  </tbody>
</table>

<div class="gloss-h2">Β. Μοντέλα, Λογισμικό και Υπηρεσίες Υποδομής</div>
<table class="gloss">
  <thead><tr><th>Προϊόν / Υπηρεσία</th><th>Ρόλος στην Αξιολόγηση</th></tr></thead>
  <tbody>
    <tr><td>Gemini Neon</td><td>Μοντέλο αιχμής cloud της Google· αξιολογήθηκε σε απομονωμένη τυφλή συνεδρία ως άνω όριο αναφοράς (60/60).</td></tr>
    <tr><td>Gemma 4 (12B / E4B)</td><td>Οικογένεια open-weight τοπικών μοντέλων της Google από το Hugging Face (<a href="https://huggingface.co/mlx-community/gemma-4-12B-4bit" style="color:#1D4ED8;text-decoration:none;">gemma-4-12B-4bit</a> &amp; <a href="https://huggingface.co/mlx-community/gemma-4-e4b-4bit" style="color:#1D4ED8;text-decoration:none;">gemma-4-e4b-4bit</a>).</td></tr>
    <tr><td>Qwen 3.5 (9B)</td><td>Open-weight μοντέλο 9 δισ. παραμέτρων της Alibaba από το Hugging Face (<a href="https://huggingface.co/mlx-community/Qwen3.5-9B-4bit" style="color:#1D4ED8;text-decoration:none;">mlx-community/Qwen3.5-9B-4bit</a>).</td></tr>
    <tr><td>oMLX</td><td>Ελαφρύς inference server για macOS που εξυπηρετεί μοντέλα Apple MLX μέσω HTTP API συμβατού με OpenAI.</td></tr>
    <tr><td>Hermes</td><td>Περιβάλλον πράκτορα τερματικού (agent harness) στο Lenovo ThinkBook 16p για την εκτέλεση των prompts του benchmark.</td></tr>
    <tr><td>NetBird / WireGuard</td><td>Ιδιωτικό peer-to-peer mesh VPN βασισμένο στην κρυπτογράφηση WireGuard, που συνέδεσε το client με το Mac mini M4.</td></tr>
    <tr><td>SQLite (WAL) / Litestream</td><td>Ενσωματωμένη βάση ενός αρχείου με Write-Ahead Logging (ταυτόχρονες αναγνώσεις + ένας writer)· εργαλείο συνεχούς backup σε S3.</td></tr>
    <tr><td>PostgreSQL</td><td>Πλήρης σχεσιακή βάση client-server με ταυτοχρονία MVCC, Row-Level Security (RLS) και κλιμάκωση πολλαπλών κόμβων.</td></tr>
    <tr><td>Nginx / systemd</td><td>Υψηλής απόδοσης HTTP reverse proxy· βασικός διαχειριστής υπηρεσιών του Linux για επανεκκινήσεις και όρια μνήμης.</td></tr>
    <tr><td>Git / Syncthing</td><td>Κατανεμημένο σύστημα ελέγχου εκδόσεων (3-way merge ανά γραμμή μέσω SSH)· δαίμονας P2P συγχρονισμού ολόκληρων αρχείων.</td></tr>
  </tbody>
</table>

<div class="gloss-h2">Γ. Έννοιες Συστημάτων, DevOps και Αρχιτεκτονικής</div>
<table class="gloss">
  <thead><tr><th>Έννοια</th><th>Ορισμός</th></tr></thead>
  <tbody>
    <tr><td>Incident Triage &amp; Red Herring</td><td>Ταχεία εύρεση ριζικής αιτίας από logs· <em>red herring</em> είναι μια εμφανής αλλά μη αιτιώδης προειδοποίηση που παραπλανά.</td></tr>
    <tr><td>OOM Killer / vm.panic_on_oom</td><td>Μηχανισμός πυρήνα Linux που τερματίζει διεργασίες σε εξάντληση μνήμης· το <code>panic_on_oom=1</code> προκαλεί κατάρρευση όλου του host.</td></tr>
    <tr><td>NUL-Delimited Pipeline</td><td>Διαχωρισμός ονομάτων αρχείων με χαρακτήρα <code>\\0</code> (<code>-print0</code> / <code>-printf '...\\0'</code>) ώστε κενά και αλλαγές γραμμής να μην προκαλούν σφάλματα.</td></tr>
    <tr><td>Raw JSON &amp; Code Fences</td><td>Καθαρό, μηχανικά αναγνώσιμο JSON χωρίς περιβάλλοντα Markdown <code>```json</code> ή επεξηγηματικό κείμενο.</td></tr>
    <tr><td>Local-First &amp; 3-Way Merge</td><td>Αρχιτεκτονική με προτεραιότητα την τοπική offline αποθήκευση· αυτόματη συγχώνευση αποκλινουσών αλλαγών μέσω κοινού προγόνου.</td></tr>
    <tr><td>Single-Writer Lock &amp; RLS</td><td>Περιορισμός μίας ταυτόχρονης εγγραφής στη SQLite· το Row-Level Security (RLS) επιβάλλει απομόνωση πελατών στη PostgreSQL.</td></tr>
    <tr><td>Stateless &amp; Spot Instances</td><td>Υπηρεσίες χωρίς τοπική μόνιμη κατάσταση σε δίσκο· φθηνές εφήμερες cloud VMs που ενδέχεται να τερματιστούν αιφνίδια.</td></tr>
    <tr><td>Parquet &amp; Immutability</td><td>Συμπιεσμένη στηλοειδής μορφή αρχείων ανάλυσης (συνήθως σε S3)· αμετάβλητα αντικείμενα που δεν τροποποιούνται επιτόπια.</td></tr>
    <tr><td>Crypto-Shredding &amp; GDPR</td><td>Ικανοποίηση διαγραφής δεδομένων (GDPR) σε immutable αποθήκευση μέσω κρυπτογράφησης PII ανά υποκείμενο και διαγραφής του κλειδιού.</td></tr>
  </tbody>
</table>

</body>
</html>
"""

weasyprint.HTML(string=html).write_pdf(OUT_PDF)
print(f"Wrote {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")
