# LLM Head-to-Head Benchmark Suite

> **How to use:** Load this file in both terminals and ask each model to answer one test at a time (e.g., *"Read `benchmark_tests.md` and answer T1"*), or copy-paste individual prompts directly.
> Do **not** let either model read `answer_key.md` while testing.

---

## Category 1: Logic, Math & Intuition Traps

### T1 — Scheduling Logic Puzzle
Four engineers — **Amina, Ben, Carlos, and Dana** — each give one lightning talk in slots **1, 2, 3, and 4** (in order). Each talk covers a different topic: **Compilers, Databases, Networking, or Security**.

Clues:
1. The **Networking** talk is immediately before **Amina's** talk.
2. **Ben** does not speak first or last, and his talk is not about **Databases**.
3. The **Compilers** talk is in an odd-numbered slot, and **Dana** gives it.
4. **Carlos** speaks in a later slot than **Amina**, and **Carlos** does not talk about **Databases**.

Determine the exact slot, speaker, and topic for all 4 talks. Show your reasoning concisely, then present the final schedule as a Markdown table.

---

### T2 — Speed & Impossibility Trap
A courier drone flies from Depot A to Depot B (a distance of 60 km) at a steady 60 km/h, drops off a package instantaneously, and flies back to Depot A.

1. If the operator wants the **average speed for the entire round trip** to be 90 km/h, what constant speed must the drone fly on the return leg?
2. If the operator instead wants an **average speed of 120 km/h** for the entire round trip (having already completed the first leg at 60 km/h), what return speed is required?

Show your calculations clearly for both parts.

---

## Category 2: Coding & Debugging

### T3 — Subtle Bug Hunt (Python)
Find **all** bugs and edge-case flaws in the following Python function. For each issue, explain *why* it fails (with a concrete failing input), then provide a clean, fixed version.

```python
def group_active_scores(records, threshold=50, buckets={}):
    """
    Given a list of dicts like {"user": "alice", "score": 72, "active": True},
    remove inactive records, keep scores >= threshold, and group scores by user.
    Returns a dict mapping user -> average score (rounded to 2 decimals).
    """
    for r in records:
        if not r["active"]:
            records.remove(r)

    for r in records:
        if r["score"] > threshold:
            user = r["user"]
            if user not in buckets:
                buckets[user] = []
            buckets[user].append(r["score"])

    result = {}
    for user, scores in buckets.items():
        result[user] = round(sum(scores) / len(scores), 2)
    return result
```

---

### T4 — Algorithm Under Constraints
Write a Python function `merge_windows(intervals, cooldown=0)` that merges overlapping time intervals **and** any two intervals separated by `<= cooldown` units.

- Input: `intervals` is a list of `(start, end)` integer tuples with `start <= end`, unsorted, possibly empty. `cooldown` is a non-negative integer.
- Example: `merge_windows([(10, 12), (1, 3), (5, 7)], cooldown=2)` → `[(1, 7), (10, 12)]` (since `5 - 3 <= 2`, `(1, 3)` and `(5, 7)` merge into `(1, 7)`; `10 - 7 = 3 > 2`, so `(10, 12)` stays separate).
- Requirements:
  1. Time complexity must be $O(n \log n)$ and extra space $O(n)$.
  2. Must **not** mutate the input list.
  3. Include 5 unit tests covering tricky edge cases (empty input, single element, nested intervals, exact cooldown boundary, unsorted/duplicate intervals).

---

## Category 3: Linux, Shell & Incident Triage

### T5 — Safe Shell One-Liner & Footgun Analysis
You need a Bash command on Linux to find all regular files under `/var/log/app` that are **larger than 10 MiB** and were **modified in the last 7 days**, and print their total size per file extension (or `(no-ext)` if none), sorted from largest to smallest.

1. Explain at least **two** ways a naive `find ... | xargs ...` approach breaks in production.
2. Provide a safe, copy-pasteable command that handles filenames containing spaces, quotes, or newlines without breaking.

---

### T6 — Incident Triage (Logs & Red Herring)
Users report `502 Bad Gateway` errors on an internal API at 14:32 UTC. Inspect the excerpts below and answer:
1. What is the **actual root cause**?
2. What is the **red herring**, and why is it misleading?
3. What are the immediate mitigation and long-term fix?

```text
[nginx/error.log]
2026/12/15 14:31:58 [warn] 1042#1042: *8812 an upstream response is buffered to a temporary file /var/cache/nginx/proxy_temp/4/01/0000000014
2026/12/15 14:32:04 [error] 1042#1042: *8819 connect() failed (111: Connection refused) while connecting to upstream, client: 10.0.4.12, upstream: "http://127.0.0.1:8000/v1/chat/completions"

[journalctl -u api-backend]
Dec 15 14:32:01 host api-backend[4102]: WARN  slow request: 4.82s for /v1/chat/completions (ctx=28100 tokens)
Dec 15 14:32:03 host systemd[1]: api-backend.service: A process of this unit has been killed by the OOM killer.
Dec 15 14:32:03 host systemd[1]: api-backend.service: Main process exited, code=killed, status=9/KILL
Dec 15 14:32:03 host systemd[1]: api-backend.service: Failed with result 'oom-kill'.
Dec 15 14:32:08 host systemd[1]: api-backend.service: Scheduled restart job, restart counter is at 1.

[dmesg]
[91842.110234] Out of memory: Killed process 4102 (api-backend) total-vm:14820412kB, anon-rss:7912440kB, file-rss:1240kB
```

---

## Category 4: Strict Instruction Following & Structured Output

### T7 — Multi-Constraint Writing Test
Explain how a TCP 3-way handshake works while obeying **every single constraint** below simultaneously:
1. Output **exactly 4 bullet points** (no intro, no outro, no title).
2. Each bullet point must contain **between 10 and 15 words** (inclusive).
3. Do **not** use the letter `x` or the letter `z` (case-insensitive) anywhere in your response.
4. Do **not** use the words `client`, `server`, or `packet` (singular or plural).
5. The **4th bullet point** must end with a question mark (`?`).

---

### T8 — Dirty Notes to Strict JSON
Today is **Tuesday, 2026-12-15**. Convert the messy meeting notes below into **strictly valid JSON** matching the schema. Output **only** raw JSON (no markdown code fences, no explanation).

**Notes:**
> Quick sync with Maya and Devon. Maya owns the auth token refresh bug — originally due Friday, actually scratch that, push it to next Monday because of the staging freeze. Devon is investigating the webhook retries, no ETA yet, marked high priority. Oh, and someone needs to rotate the CI deploy key by tomorrow EOD (probably Devon? wait no, leave unassigned until standup). Also Maya mentioned the dark-mode CSS tweak is already done as of yesterday.

**Schema:**
```json
{
  "meeting_date": "YYYY-MM-DD",
  "tasks": [
    {
      "title": "string",
      "owner": "string or null",
      "status": "open | done",
      "priority": "high | normal | null",
      "due_date": "YYYY-MM-DD or null"
    }
  ]
}
```

---

## Category 5: Architecture, Reasoning & Tradeoffs

### T9 — Local-First Sync Architecture
Design a minimal, local-first Markdown note-syncing setup between two personal Linux machines connected over a private mesh VPN (e.g., WireGuard/NetBird), where either machine may be offline for days.

Constraints:
- Background daemon RAM usage must stay under **50 MB**.
- Must handle **simultaneous offline edits** to the same note without silent data loss.
- Must not require a cloud account or heavy database server.

Provide: (1) your recommended architecture/tools, (2) how conflicts are detected and resolved, (3) two failure modes and how to mitigate them, and (4) one popular approach you'd explicitly reject and why.

---

### T10 — Nuanced Technical Tradeoffs
A startup is building a B2B SaaS app (initially ~500 daily active users, mostly reads, some background jobs). They are debating **SQLite in production (with WAL mode)** vs **PostgreSQL**.

Provide:
1. The **3 strongest arguments** for starting with SQLite.
2. The **exact breaking points** (concrete workload/operational thresholds) where migrating to PostgreSQL becomes necessary.
3. A **5-item decision checklist** the team can answer in 5 minutes to pick today.

---

## Category 6: Compression, Critique & Creativity

### T11 — High-Signal Compression & Contradiction Detection
Read the product spec excerpt below, then output:
1. A **1-sentence TL;DR** of 20 words or fewer.
2. The **2 hidden contradictions** buried in the spec.
3. **3 sharp clarifying questions** to ask the spec author before writing any code.

> **RFC-042: Zero-Latency Audit Export**
> All tenant audit events must be exported to customer-owned S3 buckets in real time (within 500ms of event creation) to satisfy enterprise compliance SLAs. To minimize S3 PUT costs and avoid API throttling, the exporter service will batch events into compressed Parquet files flushed once every 15 minutes or when a batch reaches 50 MB. The service must be completely stateless with no local disk usage so it can scale horizontally across ephemeral spot instances without losing any events during abrupt instance termination. All exported files must be immutable once written and support in-place redaction of PII fields within 24 hours of a GDPR deletion request.

---

### T12 — Multi-Voice Style Transfer
Rewrite the following technical error message in **three** distinct voices:
> *"HTTP 503 Service Unavailable: upstream connection pool exhausted after 30000ms."*

1. **1940s noir detective** (2–3 sentences).
2. **Strict haiku** (5-7-5 syllables — check your syllable counts carefully).
3. **Calm enterprise status page update** (2–3 sentences, no internal jargon like "connection pool" or "30000ms").
