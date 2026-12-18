# T9 — Local-First Sync Architecture

## Architecture Overview

Two Linux machines with a private mesh VPN connection (WireGuard/NetBird), syncing Markdown notes via a local-first architecture that works even when machines are offline for days.

### Core Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Machine A                                       │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────────────┐ │
│  │   User      │───▶│  Local DB   │───▶│  Sync Daemon (bg, ≤50MB)│ │
│  │   (UI)      │    │  (LSDB/LMDB)│    │                         │ │
│  └─────────────┘    └──────┬──────┘    └─────────────────────────┘ │
│                            │                                       │
│                            │  WireGuard/NetBird mesh                │
│                            │                                       │
│                            ▼                                       │
└─────────────────────────────────────────────────────────────────────┘
                           ↕
┌─────────────────────────────────────────────────────────────────────┐
│                    Machine B                                       │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────────────┐ │
│  │   User      │◀───│  Local DB   │◀───│  Sync Daemon (bg, ≤50MB)│ │
│  │   (UI)      │    │  (LSDB/LMDB)│    │                         │ │
│  └─────────────┘    └──────┬──────┘    └─────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

## Recommended Tools

| Component | Recommendation | Reason |
|-----------|----------------|--------|
| **Local Database** | LMDB (Lightning Memory-Mapped Database) or LDBM | Map-based storage, handles concurrent writes with locking, fast disk I/O |
| **Conflict Resolution** | Operational Transformation (OT) library or CRDT-backed merge | Handles offline-first with eventual consistency |
| **Sync Daemon** | Rust binary (e.g., `syncer`, `mdsync`) | Memory efficient, cross-platform, binary release |
| **Mesh VPN** | WireGuard or NetBird | Private, reliable, firewall-friendly |
| **Note Format** | Markdown + metadata (`.md` + `.meta.json`) | Simple, human-readable, schema for metadata |

## Database Schema

```yaml
# Per-note metadata (in .meta.json alongside .md)
{
  "note_id": "uuid-v4",
  "last_modified": "timestamp-iso-8601",
  "version": 1,           # Monotonically increasing
  "local_last_modified": "timestamp-iso-8601",
  "last_modified_at": "machine_id",  # UUID of last-modifier
  "sync_status": "synced|pending|stale",
  "conflict": false,
  "conflict_count": 0,
  "tags": ["tag1", "tag2"],
  "size_bytes": 1234
}
```

**Key fields for conflict detection:**
- `version` - incremented on each write (local)
- `local_last_modified` - timestamp when user last edited locally
- `last_modified_at` - machine ID timestamp pair to detect conflicts
- `sync_status` - synced, pending, stale

## Conflict Detection & Resolution

### Conflict Types

| Type | Detection | Resolution |
|------|-----------|------------|
| **Write-Write Conflict** | `local_last_modified > last_modified` while remote modified same note | Use CRDT merge semantics or last-writer-wins with metadata |
| **Simultaneous Offline** | `local_last_modified` changes independently from remote | Log conflict event, present merge dialog on next sync |
| **Sequence Mismatch** | `version` differs between sides after sync attempt | Re-sync from checkpoint, regenerate delta |

### Resolution Strategy: CRDT-Backed Merge

For text-based Markdown, implement a **logical CRDT** layer beneath the text:

```
┌─────────────────────────────────────────┐
│         User Interface (Markdown)       │
└────────────┬────────────────────────────┘
             ▼
┌─────────────────────────────────────────┐
│         Text Edit (Position + Delta)    │
└────────────┬────────────────────────────┘
             ▼
┌─────────────────────────────────────────┐
│        CRDT Layer (Y-Array or RGA)       │
│   - Operations logged with timestamps    │
│   - Commutative, associative merge       │
│   - No lost edits in offline scenarios   │
└────────────┬────────────────────────────┘
             ▼
┌─────────────────────────────────────────┐
│           Local Database                │
│   (LMDB: B-tree structure)              │
└─────────────────────────────────────────┘
```

**Merge Algorithm (simplified):**

```
1. Exchange sync messages with timestamps
2. Each side applies received operations
3. Operations merge via CRDT (order-independent)
4. Apply merged result locally
5. Update sync_status to "synced"
```

### Handling Simultaneous Offline Edits

**Scenario:** Both users edit same note while offline, then reconnect

```
Machine A: Edit note #1 → timestamp 10:00:00
Machine B: Edit note #1 → timestamp 11:00:00
Machine A: Reconnect → syncs with B
Machine B: Reconnect → syncs with A
```

**Resolution:**
- Each side logs all write operations with timestamp
- Upon sync, compare timestamps
- If `timestamp_A < timestamp_B` for same operation, B wins (or present merge UI)
- CRDT ensures no edit is lost; conflicts only flagged

## Failure Modes & Mitigation

### 1. Sync Failure (Network Partition)

**Scenario:** Machine A edits note, goes offline, reconnects but peer unreachable

**Mitigation:**
```
- Async retry queue: persist un-synced operations in DB
- Exponential backoff (1s → 10s → 60s → 5min)
- Sync attempt timeout: 30 seconds
- Max retries: 10
- Persist state in LMDB (replayable)
```

**User-visible:**
```
[sync indicator icon] ⏳ retrying (attempt 3 of 10)
```

### 2. Disk Full / Corruption

**Scenario:** Local database fills disk, or LMDB corruption

**Mitigation:**
```
- Write-ahead log: every edit logged before committing
- Periodic checkpoint: sync to peer
- Max file size: 500 MB (configurable)
- Auto-recovery: on startup, verify DB integrity, replay WAL
```

**Monitoring:**
```bash
# Check disk space
df -h /path/to/note/dir

# Check DB status
mdb_dump -l notes.lmdb 2>&1 | grep "entries"

# Check daemon memory
ps -o rss= -p $(pgrep syncer)
```

### 3. Clock Drift

**Scenario:** Machine A and B system clocks drift by hours

**Mitigation:**
```
- Use monotonic clock for operations (not system time)
- Timestamp via local machine ID + sequence counter
- Periodic NTP sync between machines (when online)
- Timestamp tolerance: 30 minutes drift acceptable
```

## Rejected Approach

### Why NOT: Git-based sync

| Issue | Why it's a problem |
|-------|-------------------|
| **Fork-join conflicts** | Git's 3-way merge is complex for text; users see "too many changes to merge" |
| **Linear history required** | No natural conflict resolution; manual git merge needed |
| **Offline experience broken** | Must fetch before you can push; bad UX |
| **No automatic resolution** | Git is a tool for conflict detection, not resolution |

### Why NOT: Simple file copy

| Issue | Why it's a problem |
|-------|-------------------|
| **Last-writer-wins** | Lost edits during offline period |
| **No conflict detection** | Users lose data silently |
| **No offline support** | Must be online to edit |
| **Race conditions** | Two users writing same file simultaneously |

## Implementation Plan

### Phase 1: Core Database
```bash
# Install LMDB dependencies
pip install lmdb
pip install watchfiles  # For signal handling

# Create syncer daemon
cargo new --bin syncer

# Define note schema (Python)
mkdir schemas
cat > schemas/note.py << 'EOF'
# Note schema with metadata
class Note:
    id: str
    content: str
    metadata: Dict[str, Any]
EOF
```

### Phase 2: Local-First Engine
```python
# sync_engine.py
from syncer import SyncDaemon
from database import LocalDB

class SyncEngine:
    def sync(self, from_machine_id):
        self.daemon.connect(from_machine_id)
        self.daemon.sync()
        return self.db.get_diff()
    
    def apply_remote_changes(self, changes):
        for op in changes:
            self.crdt.apply(op)
            self.db.commit()
```

### Phase 3: Conflict UI
```
┌─────────────────────────────────────┐
│ [Note: Meeting Notes]               │
│                                     │
│ Recent changes:                     │
│ • Edited by you at 10:00            │
│ • Edited by peer at 11:00 ❗        │
│                                     │
│ [Resolve Merge Dialog]              │
│ ├─ Keep local changes               │
│ ├─ Merge both                     │
│ └─ Let peer win                   │
└─────────────────────────────────────┘
```

### Phase 4: Production Hardening
```bash
# systemd service
cat > /etc/systemd/user/mdsync.service << 'EOF'
[Unit]
Description=Markdown Sync Daemon
After=network-online.target

[Service]
Type=simple
ExecStart=/path/to/syncer --dir=/home/user/notes --peer=/peer.ip:51820
User=user
LimitNOFILE=65535
LimitMEMLOCK=infinity
Restart=on-failure
RestartSec=10

[Install]
WantedBy=user-sessions.target
EOF

# Enable daemon
systemctl --user daemon-reload
systemctl --user enable mdsync
systemctl --user start mdsync
```

## Verification Commands

```bash
# Check daemon is running
systemctl --user status mdsync

# Check memory usage
ps -o rss= -p $(pgrep -f "syncer")
# Should be under 50MB (~51200KB)

# Check disk usage
du -sh /path/to/notes/*

# Test sync between machines
# Machine A: make changes, disconnect, make changes on B
# Machine B: make changes
# Reconnect, check all changes sync

# Watch for conflicts
watch -n 10 'grep -r "Conflict" /path/to/notes/'
```

## Summary Table

| Requirement | Solution |
|-------------|----------|
| **Daemon RAM ≤50MB** | Rust binary with LMDB, no Python GIL overhead |
| **Offline edits supported** | Local DB writes always local-first; sync deferred |
| **No cloud account** | Mesh VPN only; self-contained |
| **No heavy DB** | LMDB = <100MB even with 1000s of notes |
| **Conflict detection** | Timestamp + machine ID comparison |
| **Conflict resolution** | CRDT merge (user-presented choices for true conflicts) |
| **Rejection** | Git-based, simple file copy |

## Key Tradeoffs

| Aspect | Decision | Rationale |
|--------|----------|-----------|
| **Storage** | LMDB over SQLite | Map-based, handles concurrent access better |
| **Merge** | CRDT over Git | Natural merge for text, no history complexity |
| **Sync protocol** | Binary delta over mesh | Fast, efficient |
| **Offline first** | Always | Sync happens in background |

---

**Final Note:** This architecture prioritizes offline reliability and conflict handling over eventual consistency, which is critical for a productivity tool where user data loss is unacceptable.
