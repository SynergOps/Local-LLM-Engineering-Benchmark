# T6 — Incident Triage Solution

Based on the combined logs from Nginx, the API backend, and the kernel message (`dmesg`), here is the analysis:

### 1. Actual Root Cause
The actual root cause of the 502 Bad Gateway error chain was the **Out Of Memory (OOM) Killer** successfully terminating the `api-backend` process. The backend service exceeded the available physical or virtual memory resources on the host machine.

### 2. Red Herring
The **"connect() failed (111: Connection refused)"** seen in the Nginx log is the immediate symptom observed by Nginx, but it is misleading regarding the *why*. While the backend process was unresponsive or crashing (leading to connection refusal), the ultimate cause was the kernel killing the process due to memory exhaustion, which is what the `dmesg` log confirms.

### 3. Mitigation & Fix
*   **Immediate Mitigation:** If this is a transient load spike, increasing system RAM or temporarily limiting the backend's memory usage threshold could prevent the OOM kill.
*   **Long-Term Fix:** The application itself must be optimized. The backend application needs profiling to identify why it consumes large amounts of memory during a request (e.g., excessive caching, large objects held in memory, unoptimized data structures) or its steady-state memory footprint is too high for the host environment.