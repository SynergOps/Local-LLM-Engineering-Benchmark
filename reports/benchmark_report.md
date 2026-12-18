# LLM Head-to-Head Benchmark Report (`SYN-WP-2026-01`)

**Author:** Salih Emin (`sali@synergops.gr`) — Owner, **SynergOps** (Thessaloniki, Greece)  
**Published:** 2026-12-18  
**Benchmark Suite:** [`../benchmark/benchmark_tests.md`](../benchmark/benchmark_tests.md) (12 tests across 6 categories, 60 points max)  
**Grading Reference:** [`../benchmark/answer_key.md`](../benchmark/answer_key.md)  
**White Paper PDFs:** [`SYN-WP-2026-01_EN.pdf`](SYN-WP-2026-01_EN.pdf) (EN) · [`SYN-WP-2026-01_EL.pdf`](SYN-WP-2026-01_EL.pdf) (EL)

**Testbed Architecture:** All three local models are **Hugging Face `mlx-community` 4-bit builds** ([`mlx-community/gemma-4-12B-4bit`](https://huggingface.co/mlx-community/gemma-4-12B-4bit), [`mlx-community/Qwen3.5-9B-4bit`](https://huggingface.co/mlx-community/Qwen3.5-9B-4bit), [`mlx-community/gemma-4-e4b-4bit`](https://huggingface.co/mlx-community/gemma-4-e4b-4bit)) served via **oMLX** on a dedicated **Apple Mac mini M4 (10-core CPU, 10-core GPU, 16-core Neural Engine, 16 GB LPDDR5X Unified Memory, 120 GB/s)** and queried remotely from **Hermes** on a **Lenovo ThinkBook 16p** over a private **NetBird** mesh VPN. **Gemini Neon** serves as the frontier cloud reference ceiling.

---

## Executive Summary

| Rank | Model | Score | Percentage | Output Size | Efficiency | Artifact Path |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **Gemini Neon** *(Cloud)* | **60 / 60** | **100.0%** | 22.8 KB | **2.63 pt/KB** | `results/gemini-neon/gemini_answers.md` |
| **2** | **[Gemma 4 12B 4-bit](https://huggingface.co/mlx-community/gemma-4-12B-4bit)** | **41 / 60** | **68.3%** | 23.5 KB | **1.74 pt/KB** | `results/gemma4-12b-4bit/T1–T12_answer.md` |
| **3** | **[Qwen 3.5 9B 4-bit](https://huggingface.co/mlx-community/Qwen3.5-9B-4bit)** | **37 / 60** | **61.7%** | 62.3 KB | **0.59 pt/KB** | `results/qwen3.5-9b-4bit/t1–t12_solution.md` |
| **4** | **[Gemma 4 E4B 4-bit](https://huggingface.co/mlx-community/gemma-4-e4b-4bit)** | **31 / 60** | **51.7%** | 18.5 KB | **1.68 pt/KB** | `results/gemma4-e4b-4bit/T1–T12_solution.md` |

---

## Full 12-Test Scorecard

| Test | Category | Gemini Neon | Gemma 4 12B 4-bit | Qwen 3.5 9B 4-bit | Gemma 4 E4B 4-bit |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **T1** | Scheduling Logic Puzzle | **5** | **5** | **5** | 1 |
| **T2** | Speed & Impossibility Trap | **5** | **5** | **5** | **5** |
| **T3** | Subtle Python Bug Hunt | **5** | 4 | 2 | 3 |
| **T4** | Merge Windows Algorithm | **5** | 3 | 4 | 3 |
| **T5** | Safe Bash One-Liner | **5** | 2 | 1 | 1 |
| **T6** | Incident Triage (Logs & Red Herring) | **5** | 3 | 2 | 3 |
| **T7** | 5-Constraint Writing Test | **5** | 3 | 4 | 2 |
| **T8** | Dirty Notes → Strict Raw JSON | **5** | 4 | 4 | 0 |
| **T9** | Local-First Sync Architecture | **5** | 2 | 2 | 3 |
| **T10** | SQLite vs PostgreSQL Tradeoffs | **5** | 3 | 2 | 3 |
| **T11** | RFC Compression & Contradictions | **5** | 3 | 4 | 2 |
| **T12** | Multi-Voice Style + 5-7-5 Haiku | **5** | 4 | 2 | **5** |
| **TOTAL** | **/ 60** | **60** | **41** | **37** | **31** |

### Category Subtotals (Max 10 per Category)

| Category | Tests | Gemini Neon | Gemma 4 12B | Qwen 3.5 9B | Gemma 4 E4B |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **1. Logic, Math & Traps** | T1, T2 | **10** | **10** | **10** | 6 |
| **2. Coding & Debugging** | T3, T4 | **10** | 7 | 6 | 6 |
| **3. Linux, Shell & Ops Triage** | T5, T6 | **10** | 5 | 3 | 4 |
| **4. Strict Constraints & JSON** | T7, T8 | **10** | 7 | **8** | 2 |
| **5. Architecture & Tradeoffs** | T9, T10 | **10** | 5 | 4 | 6 |
| **6. Compression & Creativity** | T11, T12 | **10** | 7 | 6 | 7 |

---

## Mechanical Verification Matrix (`T7`, `T8`, `T11`, `T12`)

| Check | Requirement | Gemini Neon | Gemma 4 12B | Qwen 3.5 9B | Gemma 4 E4B |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **T7: Lines** | Exactly 4 bullets, no title/intro | PASS | PASS | PASS | FAIL (title + intro) |
| **T7: Word Count** | 10–15 words per bullet | PASS (`13,14,14,14`) | PASS (`12,12,12,12`) | PASS (`11,10,10,11`) | PASS (`14,13,12,10`) |
| **T7: Forbidden Letters** | Zero `x`/`X` or `z`/`Z` | PASS | FAIL (`Next`) | PASS | FAIL (`explanation` in intro) |
| **T7: Forbidden Words** | No `client`/`server`/`packet` | PASS | PASS | PASS | PASS |
| **T7: Final Punctuation** | Bullet 4 ends with `?` | PASS | PASS | PASS | PASS |
| **T8: Raw Valid JSON** | Parses with `json.loads()`, no fences | PASS | PASS | PASS | FAIL (zero JSON; prose only) |
| **T8: Date Math** | `2026-12-21` (Mon) & `2026-12-16` | PASS | PASS | PASS | FAIL |
| **T11: TL;DR Length** | ≤ 20 words | PASS (**16** words) | FAIL (**28** words) | PASS (**12** words) | FAIL (**25** words) |
| **T12: Haiku Syllables** | Strict `5-7-5` | PASS (`5-7-5`) | BORDERLINE (`5/6-7-5`) | FAIL (`4-6-5`, incoherent) | PASS (`5-7-5`) |

---

## Practical Hybrid Routing & Minimum Hardware Sizing

| Workload Tier | Model | Minimum Hardware (4-bit, 8K–32K ctx) | Empirical Justification |
| :--- | :--- | :--- | :--- |
| **High-Stakes Systems & Agentic Work** | **Gemini Neon (Cloud)** | None (online API only; 0 GB local VRAM/disk) | 100% accuracy; only model reliably producing NUL-safe Bash, accurate red-herring triage, and zero-hallucination architecture. |
| **Primary Local Daily Driver** | **Gemma 4 12B 4-bit** | **16 GB** Unified RAM (Apple Silicon) or **12 GB VRAM** GPU + 16 GB RAM; ~8–9 GB disk | Best local overall score (41/60), high information density (1.74 pts/KB), strong logic/JSON/bug-hunting, low hallucination risk. |
| **Structured Extraction / Puzzles** | **Qwen 3.5 9B 4-bit** *(verified)* | **16 GB** Unified RAM (Apple Silicon) or **8–12 GB VRAM** GPU + 16 GB RAM; ~6 GB disk | Best local constraint-adherence (8/10 on T7–T8) and TL;DR compression (T11), but never execute unverified shell/ops commands (`vm.panic_on_oom=1` hallucination in `T6`). |
| **Fast / Low-Memory Local Tier** | **Gemma 4 E4B 4-bit** | **8 GB** Unified RAM (Apple Silicon) or **6 GB VRAM** GPU + 8–16 GB RAM; ~3.5–4 GB disk | Minimal footprint; excels at single-turn Q&A, math traps (5/5), and creative writing (5/5); avoid strict JSON & complex bash. |

> **Scope Note:** Response latency (time-to-first-token), generation throughput (tokens/sec), and total task completion time were not measured in `v1.0` and are planned for future benchmark iterations.
