# T11 — High-Signal Compression & Contradiction Detection

## 1. TL;DR
A real-time, stateless audit export service must process and store customer data in S3 within 500ms while handling files as large as 50MB in a partitioned, immutable format.

## 2. Hidden Contradictions
1.  **Real-time vs. Batching:** The spec requires "real time (within 500ms)" export while simultaneously mandating "batching events... flushed once every 15 minutes." A result cannot be both immediate and part of a long-duration batch.
2.  **Statelessness vs. Immutability/Redaction:** The service must be "completely stateless" and "not use local disk," but exports must be "immutable" and support "in-place redaction" within 24 hours. Editing/redacting an immutable file usually requires persistent state or a file-writing layer that handles the reconciliation of the "redaction" request with the "immutable" source.

## 3. Clarifying Questions
1.  **Latency Definition:** Does the "500ms" constraint refer to the time until the customer *receives* an acknowledgment of receipt, or the time until the data is *persisted* and immutable in S3?
2.  **Redaction Method:** For "in-place redaction," does this mean the original file is modified (violating immutability), or that a secondary "masking" file is generated?
3.  **Memory Handling:** Given the "50MB" batch limit and "no local disk" rule, what is the maximum number of concurrent files the service is expected to hold in memory before flushing?
