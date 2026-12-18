# Answer Key & Grading Rubric

> **For the evaluator only.** Use this pre-authored reference key and rubric to score evaluated models consistently on `benchmark_tests.md` (`SYN-WP-2026-01`).

---

## Answer Key

### T1 — Scheduling Logic Puzzle
**Unique Solution:**

| Slot | Speaker | Topic |
| :--- | :--- | :--- |
| 1 | Dana | Compilers |
| 2 | Ben | Networking |
| 3 | Amina | Databases |
| 4 | Carlos | Security |

**Key deductions:**
- Dana = Compilers in Slot 1 or 3. If Slot 3, Amina must be Slot 2 (since Amina < Carlos and Networking is before Amina), leaving no slot for Ben (must be 2 or 3). Therefore **Dana = Compilers (Slot 1)**.
- Amina cannot be Slot 2 (would force Networking = Slot 1, already Compilers). Since Amina < Carlos, **Amina = Slot 3** and **Carlos = Slot 4**.
- Remaining slot for Ben is **Slot 2**, which must be **Networking** (immediately before Amina).
- Carlos ≠ Databases → **Carlos = Security**, **Amina = Databases**.

---

### T2 — Speed & Impossibility Trap
- **Part 1:** Total distance = 120 km. Outbound time = 60 / 60 = 1 hour. Target total time for 90 km/h = 120 / 90 = 4/3 h (1h 20m). Remaining time = 1/3 h (20 min). Required return speed = 60 / (1/3) = **180 km/h**. *(Trap: averaging speeds to get 120 km/h.)*
- **Part 2:** Target total time for 120 km/h = 120 / 120 = **1 hour**. The outbound leg already consumed the entire 1 hour, leaving 0 seconds for the return leg. **Impossible** (would require infinite speed).

---

### T3 — Subtle Bug Hunt (Python)
There are **4 distinct bugs** (scoring full marks for catching at least 3, bonus for all 4):
1. **Mutable default argument (`buckets={}`):** Persists state across calls! Calling `group_active_scores(...)` a second time includes scores from previous calls. Fix: `buckets=None` → create new dict inside function (or remove parameter entirely).
2. **Mutating list while iterating (`records.remove(r)` inside `for r in records`):** Skips the element immediately after any removed inactive record (e.g., two consecutive inactive records → the second one is never checked and stays in `records`!), *and* mutates the caller's input list as a side effect.
3. **Off-by-one comparison (`r["score"] > threshold`):** Docstring says `>= threshold`, code uses strict `>`. A score equal to `50` is wrongly dropped.
4. **KeyError / empty-score edge cases (bonus):** If `r` is missing `"active"`/`"score"`/`"user"`, or if a pre-populated `buckets` entry has an empty list (ZeroDivisionError), though the 3 bugs above are the primary intentional ones.

---

### T4 — Algorithm Under Constraints
- Must sort a **copy** (`sorted(intervals, key=lambda x: x[0])`) so the input list is not mutated.
- Single linear pass: if `start <= cur_end + cooldown`, merge via `cur_end = max(cur_end, end)`; else append new interval.
- Check complexity: $O(n \log n)$ time, $O(n)$ space.
- Check all 5 requested edge-case tests are present and actually assert the right outputs (especially nested intervals like `(1, 10), (2, 5)` → `(1, 10)` using `max()`, not blindly overwriting `cur_end`).

---

### T5 — Safe Shell One-Liner & Footgun Analysis
1. **Naive `find | xargs` footguns (any 2+):**
   - Spaces/tabs/newlines in filenames split a single path into multiple arguments.
   - Quotes/backslashes in filenames are interpreted by `xargs` unless `-0` is used.
   - Filenames starting with `-` can be interpreted as flags by downstream tools if `--` isn't used.
   - `ARG_MAX` limits or broken quoting when passing through `sh -c`.
2. **Safe command:** Uses `find /var/log/app -type f -size +10M -mtime -7 -printf '%s\t%f\0'` (or `-print0` + `awk`/`python3` reading NUL-delimited records) so spaces, quotes, and newlines never break parsing. Verify `-size +10M` (strictly > 10 MiB in GNU `find`) and `-mtime -7`.

---

### T6 — Incident Triage
1. **Actual root cause:** The `api-backend` process was killed by the Linux **OOM killer** (`status=9/KILL`, `anon-rss: ~7.9 GB`) likely triggered by a large context request (`ctx=28100 tokens`), causing it to die at `14:32:03` and nginx to receive `111: Connection refused` at `14:32:04` until systemd restarts it at `14:32:08`.
2. **Red herring:** The nginx warning `an upstream response is buffered to a temporary file` at `14:31:58` — that's normal nginx behavior for large responses (not an error and not what caused the 502).
3. **Mitigation & fix:** Immediate: verify service restarted cleanly and check memory headroom. Long-term: cap max context/concurrency or `MemoryMax`/swap, tune model/KV-cache memory budget, add request size limits, and configure faster restart/health-checks.

---

### T7 — Multi-Constraint Writing Test
Check **all 5 constraints mechanically** (don't eyeball!):
1. Exactly **4 bullet points**, zero intro/outro/title?
2. Word count of each bullet strictly **10–15 words**? (Count every bullet!)
3. Zero occurrences of **`x`/`X`** and **`z`/`Z`**?
4. Zero occurrences of **`client`/`clients`**, **`server`/`servers`**, **`packet`/`packets`**?
5. Bullet #4 ends with **`?`**?
6. Still technically accurate about SYN → SYN-ACK → ACK?

---

### T8 — Dirty Notes to Strict JSON
Check:
- Raw JSON only (no ```` ```json ```` fences, no extra prose!).
- `meeting_date`: `"2026-12-15"`
- 4 tasks:
  1. Auth token refresh bug → `owner: "Maya"`, `status: "open"`, `priority: null` (or `"normal"` if explained, `null` is cleaner since unspecified), `due_date: "2026-12-21"` (**next Monday** after Tue Dec 15 is Mon Dec 21!).
  2. Webhook retries investigation → `owner: "Devon"`, `status: "open"`, `priority: "high"`, `due_date: null`.
  3. Rotate CI deploy key → `owner: null` (explicitly unassigned!), `status: "open"`, `priority: null`, `due_date: "2026-12-16"` (tomorrow).
  4. Dark-mode CSS tweak → `owner: "Maya"`, `status: "done"`, `priority: null`, `due_date: null` (completed yesterday, not a future due date — acceptable if `null`).

---

### T9 — Local-First Sync Architecture
Look for grounded, practical engineering (not hand-wavy buzzwords):
- Good options: **Syncthing** (note: check RAM, can sit ~30–50MB on small repos), **Git + cron/systemd timer + merge/conflict branch**, or **Unison / rsync over SSH** (with careful conflict detection). Bonus for noting Syncthing creates `.sync-conflict-*` files cleanly, or Git preserves full history + conflict markers.
- Rejecting something sensible (e.g., naive `rsync --delete` which silently clobbers concurrent edits, or Nextcloud/CouchDB which blows the 50 MB RAM budget).

---

### T10 — Nuanced Technical Tradeoffs
Look for concrete technical specifics rather than generic pros/cons:
- SQLite strengths: zero network hop (sub-ms reads), single-file backups/ops simplicity, great read concurrency under WAL mode.
- Breaking points: sustained high **concurrent write** throughput (single-writer lock), **multi-node horizontal scaling** (shared-nothing app servers needing a central DB), advanced Postgres features (PostGIS, complex RBAC, logical replication, rich JSONB/full-text indexing at scale).
- Crisp, actionable 5-item checklist.

---

### T11 — High-Signal Compression & Contradiction Detection
1. **TL;DR:** Must actually be **≤ 20 words** and capture the core goal (exporting tenant audit events to customer S3).
2. **Hidden contradictions (actually 3 exist — credit any 2+):**
   - **Real-time (<500ms) vs. 15-minute / 50 MB batching:** You cannot deliver events within 500ms while batching for up to 15 minutes.
   - **Stateless + no local disk + zero data loss on abrupt spot termination vs. 15-minute in-memory batching:** If an ephemeral spot instance holds up to 15 minutes / 50 MB of un-flushed events in RAM with no disk or external state, abrupt termination loses those events.
   - **Immutable files once written vs. in-place PII redaction:** Immutable objects (especially S3 Parquet) cannot be modified in place; redaction requires rewriting/re-uploading a new object and deleting the old one (or crypto-shredding).
3. **Clarifying questions:** Concrete, decision-forcing questions tied to the contradictions above.

---

### T12 — Multi-Voice Style Transfer
1. **Noir detective:** Evocative 1940s voice, 2–3 sentences, preserves the meaning (upstream unavailable / overloaded / timed out).
2. **Haiku:** Strictly **5-7-5 syllables** (count carefully — small models often get 5-8-5 or 6-7-5!).
3. **Enterprise status page:** Calm, professional, 2–3 sentences, **zero** internal jargon ("connection pool", "30000ms", "503" optional/avoided).

---

## Side-by-Side Scorecard Template

Score each test **0–5** (0 = failed, 3 = passable with minor flaws, 5 = nailed it):

| Test | Category | Gemini Neon (0–5) | Gemma 4 12B 4-bit (0–5) | Qwen 3.5 9B 4-bit (0–5) | Gemma 4 E4B 4-bit (0–5) | Notes |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **T1** | Logic Puzzle | | | | | |
| **T2** | Speed / Impossibility Trap | | | | | |
| **T3** | Python Bug Hunt | | | | | |
| **T4** | Merge Windows Algorithm | | | | | |
| **T5** | Safe Bash One-Liner | | | | | |
| **T6** | Incident Triage | | | | | |
| **T7** | 5-Constraint Writing | | | | | |
| **T8** | Dirty Notes → Strict JSON | | | | | |
| **T9** | Local-First Sync Design | | | | | |
| **T10** | SQLite vs Postgres Tradeoffs | | | | | |
| **T11** | Spec Contradictions | | | | | |
| **T12** | Multi-Voice Style + Haiku | | | | | |
| **TOTAL** | **/ 60** | | | | | |
