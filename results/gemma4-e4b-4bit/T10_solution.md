# T10 — Nuanced Technical Tradeoffs Solution

This comparative analysis compares the viability of SQLite vs. PostgreSQL for a B2B SaaS application starting at 500 DAU.

### 1. 3 Strongest Arguments for Starting with SQLite (MVP Phase)
1.  **Zero Infrastructure Overhead:** No separate database server installation, configuration, or maintenance is required. The application bundle contains everything.
2.  **Simplicity for MVP:** For a read-heavy, small-scale MVP, SQLite's single-file nature allows rapid iteration and deployment without database complexity obscuring feature velocity.
3.  **WAL Mode Suitability:** Write-Ahead Logging (WAL) allows multiple concurrent readers while a single writer holds the lock, perfectly matching the initial "mostly reads, some writes" profile.

### 2. Exact Breaking Points (Migration Thresholds to PostgreSQL)
Migration becomes strictly necessary when one or more of the following conditions are met:
*   **High Write Contention:** When the number of application instances trying to write/update the database concurrently exceeds a point where SQLite's single-writer serialization becomes a performance bottleneck.
*   **Need for Strict ACID Compliance:** When data integrity across distributed clients becomes mission-critical, requiring multi-client transactional guarantees (e.g., complex foreign key constraints across different application touchpoints).
*   **Scaling Beyond Local Machine Limits:** When the application scales horizontally, and the database workload exceeds the capability of a single host machine to handle IOPS/CPU overhead.

### 3. 5-Item Decision Checklist (Go/No-Go in 5 Minutes)
*   Are all writes being executed by a single, controlled application instance?
*   Is the read load predictable and scalable on a single machine?
*   Do we *require* absolute transactional consistency across all touchpoints?
*   Is the development team ready to manage a dedicated DB service?
*   Is the expected daily *write volume* low?