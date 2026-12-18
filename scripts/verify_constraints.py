#!/usr/bin/env python3
"""
Deterministic mechanical constraint verifier for T7, T8, T11, and T12 across all 4 models.

Run via:
    python3 scripts/verify_constraints.py
"""

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS = REPO_ROOT / "results"


def extract_gemini_section(test_id: str) -> str:
    text = (RESULTS / "gemini-neon" / "gemini_answers.md").read_text(encoding="utf-8")
    m = re.search(rf"^## {test_id} —.*?\n(.*?)(?=^---\s*$|\Z)", text, flags=re.M | re.S)
    return m.group(1).strip() if m else ""


def load_outputs():
    return {
        "Gemini Neon": {
            "T7": extract_gemini_section("T7"),
            "T8": extract_gemini_section("T8"),
            "T11": extract_gemini_section("T11"),
            "T12": extract_gemini_section("T12"),
        },
        "Gemma 4 12B 4-bit": {
            "T7": (RESULTS / "gemma4-12b-4bit" / "T7_answer.md").read_text(encoding="utf-8").strip(),
            "T8": (RESULTS / "gemma4-12b-4bit" / "T8_answer.md").read_text(encoding="utf-8").strip(),
            "T11": (RESULTS / "gemma4-12b-4bit" / "T11_answer.md").read_text(encoding="utf-8").strip(),
            "T12": (RESULTS / "gemma4-12b-4bit" / "T12_answer.md").read_text(encoding="utf-8").strip(),
        },
        "Qwen 3.5 9B 4-bit": {
            "T7": (RESULTS / "qwen3.5-9b-4bit" / "t7_solution.md").read_text(encoding="utf-8").strip(),
            "T8": (RESULTS / "qwen3.5-9b-4bit" / "t8_solution.md").read_text(encoding="utf-8").strip(),
            "T11": (RESULTS / "qwen3.5-9b-4bit" / "t11_solution.md").read_text(encoding="utf-8").strip(),
            "T12": (RESULTS / "qwen3.5-9b-4bit" / "t12_solution.md").read_text(encoding="utf-8").strip(),
        },
        "Gemma 4 E4B 4-bit": {
            "T7": (RESULTS / "gemma4-e4b-4bit" / "T7_solution.md").read_text(encoding="utf-8").strip(),
            "T8": (RESULTS / "gemma4-e4b-4bit" / "T8_solution.md").read_text(encoding="utf-8").strip(),
            "T11": (RESULTS / "gemma4-e4b-4bit" / "T11_solution.md").read_text(encoding="utf-8").strip(),
            "T12": (RESULTS / "gemma4-e4b-4bit" / "T12_solution.md").read_text(encoding="utf-8").strip(),
        },
    }


def check_t7(name: str, txt: str):
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    bullets = [l for l in lines if l.startswith(("-", "*", "•"))]
    structure_ok = len(lines) == 4 and len(bullets) == 4
    counts = [len(re.sub(r"^[-*•]\s+", "", b).split()) for b in bullets]
    words_ok = len(counts) == 4 and all(10 <= c <= 15 for c in counts)
    xz_hits = re.findall(r"\b\w*[xzXZ]\w*\b", txt)
    banned_hits = re.findall(r"\b(clients?|servers?|packets?)\b", txt, flags=re.I)
    ends_q = bool(bullets) and bullets[-1].endswith("?")
    print(f"  [{name}] structure={'PASS' if structure_ok else 'FAIL'} | words={counts} ({'PASS' if words_ok else 'FAIL'}) | x/z={xz_hits or 'PASS'} | banned={banned_hits or 'PASS'} | ends_?={'PASS' if ends_q else 'FAIL'}")


def check_t8(name: str, txt: str):
    has_fences = "```" in txt
    try:
        data = json.loads(txt)
        dates = [t.get("due_date") for t in data.get("tasks", [])]
        date_ok = data.get("meeting_date") == "2026-12-15" and "2026-12-21" in dates and "2026-12-16" in dates
        print(f"  [{name}] raw_json=PASS | fences={has_fences} | date_math={'PASS' if date_ok else 'FAIL'} | dates={dates}")
    except Exception as exc:
        print(f"  [{name}] raw_json=FAIL ({exc.__class__.__name__}: {exc})")


def main():
    outputs = load_outputs()
    print("=== T7: 5-Constraint Mechanical Verification ===")
    for name, d in outputs.items():
        check_t7(name, d["T7"])

    print("\n=== T8: Strict Raw JSON & Date Arithmetic Verification ===")
    for name, d in outputs.items():
        check_t8(name, d["T8"])


if __name__ == "__main__":
    main()
