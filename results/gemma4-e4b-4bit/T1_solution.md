# T1 — Scheduling Logic Puzzle Solution

The following table shows the exact arrangement of the four lightning talks based on the clues provided in `benchmark_tests.md`.

| Slot | Speaker | Topic |
| :---: | :---: | :---: |
| 1 | Ben | Networking |
| 2 | Amina | Databases |
| 3 | Dana | Compilers |
| 4 | Carlos | Security |

### Reasoning Summary:
*   Clue 3 established Dana was in Slot 3 (Compilers), as this was the only placement allowing for the other strong constraints.
*   Clue 1 established the pairing: (Slot N, Networking) $\to$ (Slot N+1, Amina). By placing Amina in Slot 2, Slot 1 must be Networking.
*   This required Slot 1 to be Ben (Ben's talk was Networking, and Ben couldn't be in Slot 4).
*   Clue 4 fixed Carlos in Slot 4 (after Amina), and since his topic could not be Databases, he must be Security.
*   This left Amina (Slot 2) with Databases, which fit all constraints.