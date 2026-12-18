# T6 — Incident Triage (Logs & Red Herring)

## Analysis of Incident Logs

### 1. Actual Root Cause
The **Actual Root Cause** is an **Out of Memory (OOM) error**.

**Evidence:**
- `journalctl` shows: `api-backend.service: A process of this unit has been killed by the OOM killer.`
- `dmesg` output confirms: `Out of memory: Killed process 4102 (api-backend) total-vm:14820412kB, anon-rss:7912440kB, file-rss:1240kB`
- The `journalctl` log shows the application was in the process of being killed by the system kernel due to insufficient memory.

### 2. The Red Herring
The **Red Herring** is the `nginx` error: `connect() failed (111: Connection refused)`.

**Why it is misleading:**
While this log indicates a connection failure, a "Connection Refused" error typically implies that the service is either not running, not listening on the specified port, or that the connection was actively rejected. However, because the `journalctl` logs show the service was killed by the OOD killer and is currently in a "Failed" state (scheduled for restart), the connection refused is a **symptom** of the service being down/restarting, not the root cause of the failure.

### 3. Mitigation and Fixes

**Immediate Mitigation:**
- **Restart the service:** Since the log shows a `Scheduled restart job`, ensure the service is actively restarting.
- **Manual Cleanup:** If the system is struggling, check for other processes consuming high amounts of RAM and free resources.
- **Increase Memory Limits:** If the application is in a container or has a memory limit (like a cgroup), temporarily increase the memory limit to allow it to complete its current tasks.

**Long-term Fix:**
- **Memory Optimization:** Investigate the application code to identify memory leaks or high-memory-consumption logic (e.g., large payloads, inefficient caching, or memory-intensive data processing).
- **Monitoring & Alerting:** Implement monitoring (e.g., Prometheus/Grafana) to set alerts for high memory usage or when the OOM killer is triggered.
- **Resource Scaling:** Scale the infrastructure to provide more memory if the application requires a large amount of RAM to handle its intended workload.
