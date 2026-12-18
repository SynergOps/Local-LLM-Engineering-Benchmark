# T11 — High-Signal Compression & Contradiction Detection

## TL;DR

Batching 15-minute Parquet files contradicts real-time 500ms compliance SLAs with zero-latency promise.

## Hidden Contradictions

### (1) Real-Time vs Batching
**Contradiction:** Spec demands **real-time export** (≤500ms after event) but also **15-minute batching**. You cannot guarantee 500ms latency while waiting 15 minutes for batch flush. Events risk 15-minute delay before customer sees them.

### (2) Statelessness vs Durability
**Contradiction:** Spec requires **completely stateless, no local disk** for horizontal scaling, but also guarantees **no event loss during instance termination**. Stateless ephemeral pods without local state cannot survive abrupt termination without a durable external store (which you already have, creating state).

---

## Clarifying Questions

### (1) Latency Definition
What is the **customer-facing SLA** versus **internal processing time**? Do we measure 500ms from event creation to S3 PUT completion, or from event creation to visibility in customer's S3 bucket? These are different.

### (2) Batch Size vs Latency Tradeoff
Given the contradiction between real-time and 15-minute batch, **what is the acceptable latency budget** when peak event volume threatens to overflow the 50 MB buffer? Should we drop the oldest events in the batch or push earlier batches to avoid data loss?

### (3) State Management Architecture
If the service is truly stateless and scale-on-demand with no local disk, **how do we guarantee no event loss during abrupt termination** without requiring a persistent shared store (like RocksDB)? Is the "no local disk" absolute, or can it be relaxed during peak loads?

---

## Resolution Sketch (For Context)

**Revised spec would need:**
- Either **real-time streaming export** (Kinesis/SCD → customer S3) OR **batch export with defined SLA** (15 minutes) but not both
- Either **stateful persistent buffering** (Kafka/RocksDB) to survive instance termination OR **acknowledged handoff** to downstream consumer
