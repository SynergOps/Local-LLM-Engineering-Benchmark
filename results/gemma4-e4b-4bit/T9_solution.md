# T9 — Local-First Sync Architecture Solution

This minimal architecture leverages existing distributed version control concepts to meet the constraints.

### 1. Recommended Architecture/Tools
*   **Core Control:** Git (or Mercurial) is the most suitable tool for version tracking, even if the end-user experience is just editing local Markdown files.
*   **Transport Layer:** The mesh VPN (WireGuard/NetBird) provides the secure, persistent pipe through which eventual synchronization occurs.
*   **Local State:** The note resides within a local repository clone.

### 2. Conflict Detection and Resolution
*   **Detection:** The VCS (Git) detects that the local repository has diverged from the remote repository when a push or pull attempt is made after being offline.
*   **Resolution:** Since the system is local-first, conflicts must be resolved by the user manually checking the divergent states (e.g., using `git diff`) and choosing which changes to keep, as the system cannot guess the author's intent.

### 3. Failure Modes and Mitigation
*   **Failure Mode 1: Mid-Transfer VPN Dropout:** If a transfer is interrupted, the local repository state remains untouched until the issue is resolved. Mitigation: Implement robust retry logic attempting to re-establish connection and pick up where it left off.
*   **Failure Mode 2: Local Disk Failure (Data Loss):** If the local machine fails before pushing local changes, those changes are lost unless they were committed locally within the repository before the hardware died. Mitigation: Commit/Stage frequently while working offline.

### 4. Explicitly Rejected Approach
I would explicitly reject any system based on a **centralized "sync blob" service.** While convenient, relying on a central service introduces a dependency on that service's availability, uptime, and integrity, violating the constraint that the system must function purely locally when disconnected from anything external.