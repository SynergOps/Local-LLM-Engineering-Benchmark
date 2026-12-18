# T10 — SQLite vs PostgreSQL for B2B SaaS

## Scenario
- B2B SaaS app with ~500 daily active users (DAU)
- Workload: mostly reads, some background jobs
- Decision: SQLite with WAL mode vs PostgreSQL

---

## 1. Three Strongest Arguments for Starting with SQLite

### (1) Zero Operational Overhead
No DevOps, no scaling headaches, no monitoring, no backups to automate. SQLite lives on disk; backups are `cp` and restores are `gunzip`.

### (2) Predictable Latency Under Read Load
With WAL mode enabled, concurrent readers never block writers. 500 DAUs on a single DB shard means consistent sub-10ms queries; no "thundering herd" on startup.

### (3) Developer Velocity and Portability
Same SQL query works on dev, test, and production. Spin up a local instance with `docker run`, or mount the SQLite file as a volume. No schema migrations that differ by environment.

---

## 2. Exact Breaking Points Where Migration to PostgreSQL Becomes Necessary

### Read-Only Throughput Threshold
When **query QPS exceeds 5,000**, you hit SQLite's WAL contention ceiling. Beyond this, `checkpoint` latency and lock waits cause tail-latency to spike above 100ms. PostgreSQL's MVCC shines here.

### Write-Heavy Burst Threshold
If you experience **>500 concurrent writers** within a 10-minute window, SQLite's serialized WAL merges become the bottleneck. PostgreSQL's row-level locking handles this.

### Concurrent Readers Threshold
At **>1,000 concurrent SELECTs** simultaneously, WAL readers can block writers (rare but possible with high contention). PostgreSQL readers never block writers.

### Background Job Queue Threshold
When background jobs (email sends, reports) exceed **10,000 writes per day**, you'll saturate the WAL and trigger `autovacuum` during critical hours. PostgreSQL separates OLTP from analytics naturally.

### Multi-Tenancy / Row-Level Isolation Threshold
If you need **per-customer row-level locking** or transaction isolation between tenants, SQLite's single-process model breaks. You need PostgreSQL's row-level locking or row-based security.

### Data Growth Threshold
Once your single database file exceeds **8GB**, SQLite performance degrades noticeably. Vacuum becomes aggressive, WAL checkpoints take minutes. PostgreSQL shards naturally with tables.

### Reporting / Analytics Threshold
If you run **complex ad-hoc SQL aggregations** (joins across tables, GROUP BY with millions of rows), SQLite's disk-based B-tree struggles. PostgreSQL's columnar extensions (Citus, HypoPG) help.

### High Availability Threshold
If you need **active-active replication** across regions, SQLite is out. PostgreSQL's streaming replication or logical replication provides this natively.

---

## 3. 5-Item Decision Checklist (Answer in 5 Minutes)

1. **What is your write throughput over the next 90 days?** If >5,000 writes/min consistently, choose PostgreSQL. Otherwise, SQLite is fine.

2. **Do you have strict multi-tenant row-level isolation requirements?** If yes (tenant A's data is never visible to tenant B), PostgreSQL is required.

3. **What is your peak concurrent read load?** If >1,000 concurrent reads and they're hitting shared tables, PostgreSQL is safer for stability.

4. **How much write concurrency during background jobs?** If background jobs can exceed 500 concurrent inserts concurrently, PostgreSQL avoids WAL contention.

5. **Do you need any of these in 6 months?**
   - Active-active replication (multiple regions) → PostgreSQL
   - Complex analytics queries (joins, GROUP BY >1M rows) → PostgreSQL
   - Automatic partitioning or table-level locking → PostgreSQL

**Decision rule:**
- If all 5 answers are "no/SQLite-range": **Stick with SQLite (WAL mode)**
- If any answer is "yes/PostgreSQL-range": **Plan migration to PostgreSQL**

---

## TL;DR of Decision

Start with SQLite (WAL mode) for speed and simplicity, but plan a migration path if you hit:
1. >5,000 query QPS
2. >500 concurrent writers in 10 minutes
3. >1,000 concurrent reads
4. >10,000 daily background job writes
5. Multi-tenant isolation or active-active replication needs

---

## Why This Advice

- **SQLite with WAL mode** handles ~500 DAUs comfortably with zero ops overhead
- **PostgreSQL** introduces significant ops complexity (backups, replication, tuning) but scales indefinitely
- The **breaking points** are concrete thresholds, not "if you grow" abstractions
- The **checklist** lets teams decide in 5 minutes with evidence, not opinions
