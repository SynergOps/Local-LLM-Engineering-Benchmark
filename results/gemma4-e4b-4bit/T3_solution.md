# T3 — Subtle Bug Hunt (Python) Analysis

The original function suffers from two critical bugs related to Python list behavior and default argument types.

### Identified Bugs and Flaws

**Bug 1: Modifying List While Iterating (Lines 45-47)**
*   **Flaw:** The code attempts to remove items from `records` (the list being iterated over) inside the `for r in records:` loop. Modifying a list while iterating over it using a `for` loop in Python leads to unpredictable behavior because the iterator's internal state shifts upon removal.
*   **Failing Input Example:** If the input list is `[{"user": "a", "score": 70, "active": True}, {"user": "b", "score": 10, "active": False}]`, the loop starts at index 0. When it reaches index 1 (the inactive item), it removes it. The loop then proceeds to check the *next* element, which was originally at index 2 (out of bounds/missing). If there were subsequent elements, their indices would be misaligned or missed entirely.

**Bug 2: Mutable Default Argument (Line 39: `buckets={}`)**
*   **Flaw:** Using a mutable object (`{}`) as a default argument in a function signature causes that *same* object to be reused across all subsequent calls to the function if the user does not supply a custom dictionary. This leads to state persistence between unrelated calls, resulting in data from previous calls leaking into subsequent calls, which is almost always a bug.

### Clean, Fixed Version

The primary fix involves filtering the input list *before* attempting to process it and ensuring the `buckets` dictionary is initialized correctly inside the function scope.

```python
def group_active_scores_fixed(records, threshold=50):
    """
    Given a list of dicts like {"user": "alice", "score": 72, "active": True},
    returns a dict mapping user -> average score (rounded to 2 decimals) 
    for active records meeting the threshold.
    """
    # FIX 1: Filter active records first (non-mutating operation)
    active_records = [r for r in records if r.get("active") is True]

    # FIX 2: Initialize buckets internally to prevent mutable default argument bugs
    buckets = {} 
    
    # Filter for scores above threshold while processing
    for r in active_records:
        if r.get("score", 0) > threshold:
            user = r["user"]
            if user not in buckets:
                buckets[user] = []
            buckets[user].append(r["score"])

    # Calculate averages
    result = {}
    for user, scores in buckets.items():
        result[user] = round(sum(scores) / len(scores), 2)
        
    return result

# Note: For robustness, the threshold argument could also be optional in the signature 
# if needed, but following the original intent, the fix addresses the logic flow.
```