# T3 — Subtle Bug Hunt (Python)

## Analysis of Issues

1.  **Modifying a list while iterating over it:**
    The loop `for r in records:` iterates over the list. When `records.remove(r)` is called (line 47), the list size shrinks, and the internal pointer skips elements. This can cause the loop to skip the item immediately following the removed one.

2.  **Mutable Default Argument:**
    The `buckets={}` parameter is a classic Python pitfall. Default arguments are evaluated once at function definition. If the function is called multiple times without providing a `buckets` argument, the dictionary will persist and accumulate data from previous calls.

3.  **Modifying a list while iterating (Logic Error):**
    In addition to the iteration skipping mentioned in #1, the code also filters out items by removing them. This is generally unsafe. If the requirement was to "keep scores >= threshold", the current logic removes records that are *not* active but *keeps* records that *are* inactive (simply by not removing them). Wait, looking closely:
    - `if not r["active"]: records.remove(r)` $\rightarrow$ This removes inactive records.
    - `if r["score"] > threshold:` $\rightarrow$ This checks the score.
    - So, the logic actually filters out inactive records but *keeps* records that are below the threshold.
    - **Contradiction with Docstring:** The docstring says "remove inactive records, keep scores >= threshold". 
    - The code currently:
        - Removes inactive records.
        - Keeps items with scores below threshold (because it doesn't remove them).
    - **Correction needed:** It should remove records if `not r["active"]` OR `r["score"] < threshold`.

4.  **Potential ZeroDivisionError:**
    If a user's score is exactly the same as the threshold and they are the only record for that user, or if the user has no score and it somehow makes it past the first check (though the current code only filters by activity). If the list of scores for a user is empty, `len(scores)` would be 0, but the current logic only adds to `buckets` if the score is `> threshold`.
    - **Edge Case:** If `r["score"]` is exactly `threshold`, it is not added to `buckets`. This contradicts the requirements "keep scores >= threshold".

## Bug Summary
- **Iteration Bug:** `records.remove(r)` during a for-loop.
- **State Persistence Bug:** `buckets={}` as a default argument.
- **Logic Error:** The code does not remove records where `score < threshold`.
- **Off-by-one/Boundary Error:** The code does not include records where `score == threshold`.

## Fixed Version

```python
def group_active_scores(records, threshold=50):
    """
    Given a list of dicts like {"user": "alice", "score": 72, "active": True},
    remove inactive records, keep scores >= threshold, and group scores by user.
    Returns a dict mapping user -> average score (rounded to 2 decimals).
    """
    buckets = {}
    filtered_records = []
    
    # First, filter the list safely
    for r in records:
        if r.get("active") and r.get("score", 0) >= threshold:
            filtered_records.append(r)
    
    # Group scores
    for r in filtered_records:
        user = r["user"]
        if user not in buckets:
            buckets[user] = []
        buckets[user].append(r["score"])
    
    # Calculate averages
    result = {}
    for user, scores in buckets.items():
        if scores:
            result[user] = round(sum(scores) / len(scores), 2)
            
    return result
```
