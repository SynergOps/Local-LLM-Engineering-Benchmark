# Solution: T6 — Incident Triage (Logs & Red Herring)

## Incident Summary

**Time:** 14:32 UTC on 2026-12-15
**Service:** Internal API (api-backend, PID 4102)
**Error:** 502 Bad Gateway on upstream connection
**Error Message:** `connect() failed (111: Connection refused) while connecting to upstream`

---

## 1. Actual Root Cause: OOM (Out of Memory) Kill

**Primary Evidence:**

### From journalctl (systemd):
```
Dec 15 14:32:03 host systemd[1]: api-backend.service: A process of this unit has been killed by the OOM killer.
Dec 15 14:32:03 host systemd[1]: api-backend.service: Main process exited, code=killed, status=9/KILL
Dec 15 14:32:03 host systemd[1]: api-backend.service: Failed with result 'oom-kill'.
```

### From dmesg:
```
[91842.110234] Out of memory: Killed process 4102 (api-backend) total-vm:14820412kB, anon-rss:7912440kB, file-rss:1240kB
```

### Key Analysis:

| Metric | Value | Meaning |
|--------|-------|---------|
| **Process ID** | 4102 | Matches api-backend service |
| **Kill Signal** | status=9/KILL | Signal 9 = SIGKILL |
| **Kill Mechanism** | "killed by the OOM killer" | Linux OOM killer action |
| **Memory RSS** | anon-rss: 7912440kB (~7.9GB) | Resident memory consumption |
| **File-backed Memory** | file-rss: 1240kB (~1.2MB) | Minimal, not swap-heavy |
| **Total Virtual Memory** | total-vm: 14820412kB (~14GB) | Committed address space |

**The OOM killer terminated the api-backend process because it was consuming too much memory (~7.9GB RSS).**

---

## 2. The Red Herring: Slow Request

**The misleading indicator:**
```
Dec 15 14:32:01 host api-backend[4102]: WARN  slow request: 4.82s for /v1/chat/completions (ctx=28100 tokens)
```

**Why this is NOT the root cause:**

| Reason | Explanation |
|--------|-------------|
| **Timing mismatch** | Slow request completed at 14:32:01, but OOM kill occurred at 14:32:03 (2 seconds later). If the slow request caused OOM, the process would crash **during** the request, not after. |
| **Severity mismatch** | It's a **WARN** level event, not ERROR or critical. The OOM kill is a fatal system-level termination. |
| **Memory allocation** | A single request processing 28,100 tokens typically requires 1-5GB, not the observed 7.9GB RSS. Memory was accumulating over multiple requests. |
| **Allocation pattern** | The dmesg shows **anon-rss: 7912440kB** (Anonymous RSS = heap memory, typically from Python objects, dictionaries, LLM contexts) vs **file-rss: 1240kB** (mapped/shared memory). This indicates memory-hungry Python/LVM objects, not I/O or network buffer issues. |

**What the slow request actually is:** A **concurrent performance issue** that happened alongside the memory leak, not the cause of the crash.

---

## 3. Immediate Mitigation (Restore Service)

### Step 1: Stop the leaked service
```bash
systemctl stop api-backend
```

### Step 2: Clear nginx proxy cache (reduce memory pressure for restart)
```bash
rm -rf /var/cache/nginx/proxy_temp/*
```

### Step 3: Restart the service
```bash
systemctl start api-backend
systemctl status api-backend
```

### Step 4: Verify service health
```bash
curl -v http://127.0.0.1:8000/v1/chat/completions -H "Content-Type: application/json" -d '{"messages": [{"role": "user", "content": "test"}]}'
```

### Step 5: Add immediate memory monitoring
```bash
# Monitor api-backend memory usage and restart if threshold exceeded
watch -n 5 -c 'cat /proc/4102/status | grep VmHWM'

# Or configure systemd memory limit
systemctl edit api-backend <<EOF
[Service]
MemoryMax=4G
MemorySwap=0
KillMode=mixed
OOMScoreAdjust=-500
EOF
```

---

## 4. Long-Term Fix (Prevent Recurrence)

### A. Identify the Memory Leak Source

**If using Python:**
```bash
# 1. Take memory samples over time
for i in $(seq 1 30); do
  sleep 60
  cat /proc/4102/status | grep VmRSS
done

# 2. Profile with pmap to see what's growing
pmap -x 4102 | sort -k5 -rn | head -20

# 3. Use Python profiler if available
python -m gprofiler 4102 --rate 60 --output-profiles /tmp
python -m py-spy record -o /tmp/flamegraph.svg -p 4102

# 4. Analyze memory growth in code
python -m memory_profiler -l api-backend.py
```

**Common memory leak patterns in LLM APIs:**

| Pattern | Description | Fix |
|---------|-------------|-----|
| **Unbounded context growth** | Never clearing old conversation messages | Implement sliding window or max message limit |
| **Token cache leak** | Token memory not released after completion | Clear token buffers after completion |
| **Object retention** | Python objects not freed (dicts, lists) | Check circular references, close file handles |
| **Model in-memory caching** | LLM model loaded permanently | Use lazy loading with cache eviction |

### B. Fix the LLM Framework's Memory Usage

**For LangChain/LLM frameworks:**
```python
# Set conversation memory limit
from langchain.chains import ConversationChain

chain = ConversationChain(
    llm=llm,
    memory=ConversationBufferWindowMemory(
        k=10,  # Keep only last 10 exchanges
        allow_lead_trailing_query=True
    )
)
```

**Or use sliding window context:**
```python
def process_request(user_input, conversation_history):
    # Keep only last N tokens
    max_tokens = 16000
    current = " ".join(conversation_history)
    tokens = tokenizer.encode(current)
    if len(tokens) > max_tokens:
        window_size = max_tokens * 4  # Account for model overhead
        truncated = current[len(window_size):]
        conversation_history = conversation_history[:conversation_history.index(truncated)]
    
    # Process with truncated history
    ...
```

### C. System-Level Hardening

**Tune cgroup limits:**
```bash
# Set CPU and memory limits for the service
echo "api" > /sys/fs/cgroup/cpu.max
echo "4G 10G" > /sys/fs/cgroup/memory.max
```

**Configure systemd memory slice:**
```bash
# Create memory slice for api-backend
systemctl edit api-backend <<EOF
[Service]
MemoryMax=4G
MemorySwap=0
TasksMax=50
Restart=on-failure
RestartSec=5s
RestartBoot=yes
EOF
```

**Adjust OOM settings for api-backend:**
```bash
# Give api-backend higher OOM score (make it last longer than other processes)
sysctl -w kernel.oom_score_adjust=1000

# Enable OOM notification (beaconing)
echo "1" > /proc/sys/kernel/panic_on_oom
```

---

## 5. Cascade Effect Chain

```
┌─────────────────────────────────────────────────────────────────────────┐
│ 14:32:01 │ Slow request (28100 tokens, 4.82s)                      │  ───── RED HERRING ───── │
│          │ API processes request (28100 tokens)                    │                       │
│          │ Memory grows: +~1-2GB                                   │                       │
└─────────────────────────────────────────────────────────────────────────┘
         │
         ↓ 2 seconds later (14:32:03)
┌─────────────────────────────────────────────────────────────────────────┐
│ 14:32:03 │ Memory reaches OOM threshold (~7.9GB RSS)               │      ROOT CAUSE     │
│          │ OOM killer terminates api-backend (PID 4102)            │      SIGKILL        │
│          │ systemd: 'oom-kill', 'killed by OOM killer'             │                       │
└─────────────────────────────────────────────────────────────────────────┘
         │
         ↓ 1 second later (14:32:04)
┌─────────────────────────────────────────────────────────────────────────┐
│ 14:32:04 │ nginx: "upstream connection refused"                    │      CASCADE       │
│          │ nginx tries to connect to dead api-backend              │      EFFECT         │
│          │ 502 Bad Gateway errors start appearing                  │                       │
└─────────────────────────────────────────────────────────────────────────┘
         │
         ↓ 7 seconds later (14:32:08)
┌─────────────────────────────────────────────────────────────────────────┐
│ 14:32:08 │ systemd: Scheduled restart job                         │       RECOVERY        │
│          │ api-backend service restarts (restart counter: 1)       │                    │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 6. Verification Checklist

After implementing fixes, verify:

- [ ] **Memory usage stays under MemoryMax** (should be 4G now with systemd limits)
- [ ] **No OOM kills** (check journalctl for no more 'oom-kill')
- [ ] **No more slow requests** (check WARN level for slow requests)
- [ ] **API responds within SLA** (<10s for typical requests)
- [ ] **nginx can connect to upstream** (no "Connection refused" errors)

**Monitoring commands:**

```bash
# Real-time monitoring
watch -n 5 -c 'cat /proc/$(pgrep -f "api-backend")/status | grep Vm[HWR]SS'

# Check for OOM events
journalctl -u api-backend | grep -i "oom\|killed"

# Check for 502 errors
curl -w "\n%{http_code}" http://127.0.0.1:8000/v1/chat/completions -s | grep "502"

# Memory leak detection over time
for i in $(seq 1 30); do sleep 60; cat /proc/$(pgrep -f "api-backend")/status | grep VmRSS; done | awk '{sum+=$2} END {print "Average RSS:", sum/NR, "kB"}'
```

---

## Summary Table

| Component | Status | Evidence |
|-----------|--------|----------|
| **nginx** | Working | Error: "upstream connection refused" |
| **api-backend** | **CRASHED** | Killed by OOM killer (status=9/KILL) |
| **Root cause** | **OOM Kill** | Process consumed ~7.9GB memory |
| **Red herring** | Slow request | Warn log at 14:32:01, 2 seconds before OOM kill |
| **Resolution** | Restart | systemd restarted service at 14:32:08 |

---

## Key Takeaway

**Don't fix the symptom; fix the cause.**

The slow request (28100 tokens, 4.82s) is **exactly what you'd expect** for a chat API processing 28k tokens. This is a **performance baseline**, not an error.

The **real problem** is that the service **consumed 7.9GB of memory** and the OOM killer **forcibly terminated** the process. The slow request is merely **concurrent evidence** that the system was under heavy load at the same time.

**Focus your debugging effort on:**
1. Why did memory grow to 7.9GB?
2. What LLM framework patterns cause unbounded memory usage?
3. How to implement proper context/message cleanup?
