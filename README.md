# Local LLM Engineering Benchmark (`SYN-WP-2026-01`)

> **Empirical Evaluation of Frontier Cloud vs. Quantized Local Large Language Models Across Reasoning, Systems Engineering, and Constraint-Adherence Tasks**  
> **Author:** Salih Emin (`sali@synergops.gr`) — Owner, **SynergOps** (Thessaloniki, Greece)  
> **Published:** December 18, 2026 · **Document ID:** `SYN-WP-2026-01`

[![English White Paper (PDF)](https://img.shields.io/badge/White%20Paper%20(EN)-PDF%20(10%20pages)-1D4ED8?style=for-the-badge)](reports/SYN-WP-2026-01_EN.pdf)
[![Greek White Paper (PDF)](https://img.shields.io/badge/Λευκή%20Βίβλος%20(EL)-PDF%20(10%20σελίδες)-0F766E?style=for-the-badge)](reports/SYN-WP-2026-01_EL.pdf)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25401066.svg)](https://doi.org/10.5281/zenodo.25401066)
[![License: CC BY 4.0 / MIT](https://img.shields.io/badge/License-CC%20BY%204.0%20%2F%20MIT-475569?style=for-the-badge)](LICENSE)

---

## Executive Summary

Can a compact **Apple Mac mini M4 (16 GB Unified Memory)** running 4-bit MLX open-weight models replace a frontier cloud LLM in everyday terminal-based engineering workflows?

To answer this with verifiable evidence, we ran a controlled **12-task, 60-point benchmark** spanning six practical engineering domains—**Logic & Math**, **Coding & Debugging**, **Linux/Shell & Ops Triage**, **Strict Constraints & JSON**, **Systems Architecture**, and **Compression & Creativity**—comparing one frontier cloud reference ceiling (**Gemini Neon**) against three 4-bit MLX-community models (**Gemma 4 12B 4-bit**, **Qwen 3.5 9B 4-bit**, **Gemma 4 E4B 4-bit**).

### Headline Results

| Rank | Model & Source | Score | % Max | Output Size | Efficiency | Min. Hardware (4-bit, 8K–32K ctx) |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **Gemini Neon** *(Google Cloud Ceiling)* | **60 / 60** | **100.0%** | 22.8 KB | **2.63 pt/KB** | Online API only (0 GB local VRAM/disk) |
| **2** | **[Gemma 4 12B 4-bit](https://huggingface.co/mlx-community/gemma-4-12B-4bit)** *(HF MLX)* | **41 / 60** | **68.3%** | 23.5 KB | **1.74 pt/KB** | 16 GB Unified RAM or 12 GB VRAM GPU (~8–9 GB disk) |
| **3** | **[Qwen 3.5 9B 4-bit](https://huggingface.co/mlx-community/Qwen3.5-9B-4bit)** *(HF MLX)* | **37 / 60** | **61.7%** | 62.3 KB | **0.59 pt/KB** | 16 GB Unified RAM or 8–12 GB VRAM GPU (~6 GB disk) |
| **4** | **[Gemma 4 E4B 4-bit](https://huggingface.co/mlx-community/gemma-4-e4b-4bit)** *(HF MLX)* | **31 / 60** | **51.7%** | 18.5 KB | **1.68 pt/KB** | 8 GB Unified RAM or 6 GB VRAM GPU (~3.5–4 GB disk) |

![12-Test Performance Heatmap](assets/heatmap_12_tests.png)

### Key Findings

1. **Gemma 4 12B 4-bit is the clear local all-rounder (`41/60`):** Concise, well-calibrated, and dramatically safer than Qwen 3.5 9B on identical 16 GB Mac mini M4 hardware.
2. **Verbosity does not equal reliability:** Qwen 3.5 9B generated **2.7× more output** than Gemma 4 12B (`62.3 KB` vs `23.5 KB`; `0.59` vs `1.74 pts/KB`) yet scored lower—and recommended **`vm.panic_on_oom=1`** during incident triage (`T6`), a kernel setting that forces a full-host kernel panic on OOM.
3. **Where local 9B–12B models match frontier cloud:** Deductive logic (`T1`, 5/5), arithmetic/impossibility traps (`T2`, 5/5 across all 4 models), and strict raw JSON extraction (`T8`, 4/5).
4. **Where the frontier reliability cliff persists:** Production NUL-delimited Bash pipelines (`T5`: all local models 1–2/5), multi-log incident triage red herrings (`T6`: all 3 local models missed the benign `nginx proxy_temp` warning), and constraint-bound systems architecture (`T9`–`T10`).

![Overall Score](assets/overall_score.png)
![Verbosity vs Accuracy](assets/verbosity_vs_accuracy.png)
![Six-Domain Capability Profile](assets/category_radar.png)

---

## Decoupled Experimental Architecture

To eliminate cross-hardware variance and prevent client-side processes from competing for Unified Memory:

- **Inference Host:** Dedicated **Apple Mac mini M4** (Apple M4 SoC: 10-core CPU [4P+6E], 10-core GPU, 16-core Neural Engine, **16 GB LPDDR5X Unified Memory**, 120 GB/s bandwidth), serving all three Hugging Face `mlx-community` 4-bit models via **oMLX**:
  - `Gemma 4 12B 4-bit`: [huggingface.co/mlx-community/gemma-4-12B-4bit](https://huggingface.co/mlx-community/gemma-4-12B-4bit)
  - `Qwen 3.5 9B 4-bit`: [huggingface.co/mlx-community/Qwen3.5-9B-4bit](https://huggingface.co/mlx-community/Qwen3.5-9B-4bit)
  - `Gemma 4 E4B 4-bit`: [huggingface.co/mlx-community/gemma-4-e4b-4bit](https://huggingface.co/mlx-community/gemma-4-e4b-4bit)
- **Client Host:** **Lenovo ThinkBook 16p** running the **Hermes** terminal agent harness, connecting to the Mac mini M4 over a private **NetBird** (WireGuard) mesh VPN.
- **Frontier Reference Ceiling:** **Gemini Neon** executed in an isolated blind session without access to the reference answer key, establishing prompt solvability and an upper bound for local model calibration.

---

## Repository Structure

```text
local-llm-engineering-benchmark/
├── README.md
├── CITATION.cff                     # GitHub & Zenodo citation metadata
├── .zenodo.json                     # Zenodo release archival metadata
├── LICENSE                          # Dual: CC BY 4.0 (docs/data) + MIT (scripts)
├── assets/                          # High-DPI PNG charts embedded above
├── benchmark/
│   ├── benchmark_tests.md           # 12 self-contained prompts (T1–T12)
│   └── answer_key.md                # Pre-authored ground-truth rubric
├── reports/
│   ├── SYN-WP-2026-01_EN.pdf        # 10-page English White Paper (incl. Appendices A–C)
│   ├── SYN-WP-2026-01_EL.pdf        # 10-page Greek White Paper (incl. Παραρτήματα Α–Γ)
│   └── benchmark_report.md          # Markdown summary report
├── results/                         # Unedited raw model outputs for full auditability
│   ├── gemini-neon/
│   ├── gemma4-12b-4bit/
│   ├── qwen3.5-9b-4bit/
│   └── gemma4-e4b-4bit/
└── scripts/
    ├── verify_constraints.py        # Deterministic checker for T7 & T8 constraints
    ├── export_readme_charts.py      # Regenerates PNG charts in assets/
    ├── generate_paper_pdf.py        # Rebuilds reports/SYN-WP-2026-01_EN.pdf
    └── generate_paper_pdf_el.py     # Rebuilds reports/SYN-WP-2026-01_EL.pdf
```

---

## Reproducing Checks & PDFs

Run the deterministic constraint verifier (`T7` word/letter/lexicon rules and `T8` raw `json.loads()` + date math):

```bash
python3 scripts/verify_constraints.py
```

Rebuild both 10-page White Paper PDFs and README charts (zero global installs required via `uv`):

```bash
uv run --with weasyprint --with matplotlib --with markdown python3 scripts/generate_paper_pdf.py
uv run --with weasyprint --with matplotlib python3 scripts/generate_paper_pdf_el.py
uv run --with matplotlib --with numpy python3 scripts/export_readme_charts.py
```

---

## Citation

If you reference this benchmark or white paper, please cite:

```bibtex
@techreport{emin2026localllm,
  author      = {Emin, Salih},
  title       = {Empirical Evaluation of Frontier Cloud vs. Quantized Local Large Language Models Across Reasoning, Systems Engineering, and Constraint-Adherence Tasks},
  institution = {SynergOps},
  address     = {Thessaloniki, Greece},
  number      = {SYN-WP-2026-01},
  year        = {2026},
  month       = dec,
  doi         = {10.5281/zenodo.25401067},
  url         = {https://github.com/SynergOps/Local-LLM-Engineering-Benchmark}
}
```

*(Concept DOI always resolving to the latest version: [10.5281/zenodo.25401066](https://doi.org/10.5281/zenodo.25401066) · Version `v1.0` DOI: [10.5281/zenodo.25401067](https://doi.org/10.5281/zenodo.25401067).)*

---

## About the Author & SynergOps

**Salih Emin** (`sali@synergops.gr`) is an IT systems administrator & engineer (SysOps) and owner of **SynergOps**, based in **Thessaloniki, Greece**. SynergOps specializes in resilient infrastructure for business applications, workflow automation, web services, technical support, hands-on engineering training, and software development.

- Organization GitHub: [github.com/synergops](https://github.com/synergops)
- Author GitHub: [github.com/cerebrux](https://github.com/cerebrux)
