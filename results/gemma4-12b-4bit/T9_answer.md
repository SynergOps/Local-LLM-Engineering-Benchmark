# T9 — Local-First Sync Architecture

## Recommended Architecture & Tools
To achieve a local-first sync with low memory overhead and offline capabilities, I recommend a **CRDT-based (Conflict-free Replicated Data Type)** architecture with a **SQLite-backed storage engine**.

*   **Persistence Layer:** Use **SQLite** with the **SQL.json** or **LokiJS**-style approach for storing notes. It is highly efficient, handles complex queries, and is standard on Linux.
*   **Sync Engine:** Use **Yjs** or **Automerge**. These are industrial-strength CRDT libraries that handle concurrent edits and conflict resolution without a central authority.
*   **Networking:** Use **WireGuard** or **Tailscale/NetBird** for the private mesh.
*   **Data Synchronization:** Implement a "pull-push" reconciliation. Use a content-addressable storage approach where only changed "deltas" are synchronized.

## Conflict Detection & Resolution
*   **Strategy:** Use **CRDTs (Conflict-free Replicated Data Types)**.
*   **Logic:** Since CRDTs are mathematically designed to be commutative and associative, any concurrent edit made by two users will eventually converge to the same state. 
*   **Fine-grained Editing:** By using a CRDT that supports per-character or per-block operations (like Yjs), users can edit different parts of the same note simultaneously without losing data or needing a "lock" mechanism.

## Failure Modes & Mitigations
1.  **Network Partition / Network Sychronization Conflict:**
    *   *Description:* One node stays offline for a long time and then reconnects, introducing a large set of changes.
    *   *Mitigation:* Use **Vector Clocks** or **State Vectors** to track what the remote peer has seen. Only sync the delta. Set limits on the size of a single update chunk to prevent the storage engine from being overwhelmed.
2.  **Storage Overflow / Corruption:**
    *   *Description:* Local storage limits or file corruption due to power loss.
    *   *Mitigation:* Implement **Write-Ahead Logging (WAL)** for SQLite. Use a "Soft-Delete" mechanism for notes and periodic "Compaction" tasks to ensure the database remains lean and healthy.

## Rejected Approach: Centralized Database (e.g., PostgreSQL/SQLAlchemy)
*   **Why Reject:** A central server (like a standard REST/SQL approach) fails the "local-first" and "offline for days" requirements. It requires a constant connection to a host, results in complex "Last-Write-Wins" or merging logic on the server, and creates a single point of failure/centralization.
*   **Better Alternative:** **LWW-Element-Set** or **Text CRDTs** ensure that the "truth" is shared by all nodes eventually, regardless of who is online.