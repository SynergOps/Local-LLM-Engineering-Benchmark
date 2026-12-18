# T10 — Nuanced Technical Tradeoffs

## Comparison: SQLite vs. PostgreSQL for B2B SaaS

### 3 Strongest Arguments for starting with SQLite
1.  **Operational Simplicity & Low Overhead:** SQLite is a serverless, file-based database. There is no complex infrastructure to provision, maintain, or manage (e.g., no connection pooling, vacuuming, or user permissions). This drastically reduces "Day 1" engineering overhead.
2.  **Extreme Performance for Reads/Locality:** Since the database is a file, reads are often faster as data can be stored locally or handled via simplified I/O. It is ideal for scenarios where the data is mostly read by a single application instance.
3.  **SQL Compatibility & Portability:** SQLite provides a standard SQL interface that is largely compatible with PostgreSQL. Transitioning to a heavy database later is a matter of swapping the driver/library, not rewriting the entire query logic.

### Exact Breaking Points for Migration
Migrating to PostgreSQL becomes necessary when you hit these specific walls:
1.  **High-Concurrency Write Volume:** When multiple processes/threads or instances need to perform heavy write operations simultaneously, requiring advanced locking and MVCC (Multi-Version Concurrency Control) features.
2.  **Advanced Feature Requirements:** The need for sophisticated data types (like JSONB/Geometric types), sophisticated full-text search indexes, complex window functions, or high-availability replicas (streaming replication).
3.  **Large-Scale Connection Needs:** When the number of concurrent connections exceeds what a single file-based locking system can handle efficiently under high load.

## 5-Item Decision Checklist
| Question | Decision |
| :--- | :--- |
| **1. Complex Writes?** | Do we need high-concurrency parallel writes/updates? |
| **2. Complex Queries?** | Do we need advanced indexing or specific data types (e.g., JSONB)? |
| **3. Vertical Scaling?** | Will the data volume exceed a single machine's I/O or storage capacity? |
| **4. Ecosystem Needs?** | Do we need built-in features like row-level security or robust replication? |
| **5. Infrastructure Budget?** | Is the cost/effort of managing a database cluster worth the extra features? |
