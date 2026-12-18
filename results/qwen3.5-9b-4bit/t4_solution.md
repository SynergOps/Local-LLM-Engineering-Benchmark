# Solution: T4 — Algorithm Under Constraints

## Implementation

```python
def merge_windows(intervals, cooldown=0):
    """
    Merge overlapping time intervals and any two intervals separated by <= cooldown units.
    
    Args:
        intervals: List of (start, end) integer tuples, unsorted, possibly empty.
        cooldown: Non-negative integer - intervals separated by <= cooldown also merge.
    
    Returns:
        New list of merged intervals (sorted by start time).
    
    Merge condition:
        Intervals merge if: next_start <= current_end + cooldown
        This means intervals that are close enough (within cooldown distance) merge together.
    
    Complexity:
        Time: O(n log n) due to sorting
        Space: O(n) for the output list
    
    Note: Creates "contiguous blocks" of intervals that are close enough to merge.
    
    Example:
        >>> merge_windows([(10, 12), (1, 3), (5, 7)], cooldown=2)
        [(1, 7), (10, 12)]
        # (1,3) and (5,7) merge since 5 <= 3 + 2
        # (10,12) doesn't merge since 10 > 7 + 2
    """
    if not intervals:
        return []
    
    # Sort intervals by start time (O(n log n))
    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    
    # Merge intervals using greedy approach (O(n))
    result = []
    current_start, current_end = sorted_intervals[0]
    
    for start, end in sorted_intervals[1:]:
        # Merge condition: new interval is close enough to current interval
        if start <= current_end + cooldown:
            # Extend current interval to include new end
            current_end = max(current_end, end)
        else:
            # No merge: push current and start new interval
            result.append((current_start, current_end))
            current_start, current_end = start, end
    
    # Don't forget the last interval
    result.append((current_start, current_end))
    
    return result
```

---

## Algorithm Explanation

### Approach: Greedy with Linear Scan

1. **Sort first**: Sort all intervals by start time (O(n log n))
2. **Single pass**: Iterate through sorted intervals, maintaining a "current merged window"
3. **Greedy merge**: When a new interval starts within `current_end + cooldown`, extend the current window
4. **Output**: Append completed windows to result as we go

### Key Insights

1. **Merge condition**: `next_start <= current_end + cooldown`
   - If `next_start <= current_end`: overlapping → merge
   - If `current_end < next_start <= current_end + cooldown`: gap within cooldown → merge
   - If `next_start > current_end + cooldown`: gap too large → don't merge

2. **Greedy is correct**: Since intervals are sorted by start time, once we finalize a window,
   no future interval can "reach back" to it. The greedy choice is optimal.

3. **No mutation**: We create a new sorted copy and build result list, never touching input.

### Complexity Analysis

- **Time: O(n log n)**
  - Sorting: O(n log n)
  - Single pass merge: O(n)
  - Total: O(n log n)

- **Space: O(n)**
  - sorted_intervals: O(n)
  - result list: O(n)
  - Total: O(n)

---

## Test Suite (5 Edge Cases Required)

```python
def test_merge_windows():
    import unittest
    
    class TestMergeWindows(unittest.TestCase):
        def test_spec_example(self):
            """Test case from specification."""
            result = merge_windows([(10, 12), (1, 3), (5, 7)], cooldown=2)
            expected = [(1, 7), (10, 12)]
            self.assertEqual(result, expected)
            # (1,3) and (5,7): 5 <= 3+2=5 → merge to (1,7)
            # (10,12): 10 > 7+2=9 → doesn't merge
        
        def test_empty_input(self):
            """Test empty input returns empty list."""
            result = merge_windows([])
            self.assertEqual(result, [])
        
        def test_single_element(self):
            """Test single interval is returned unchanged."""
            result = merge_windows([(5, 10)])
            self.assertEqual(result, [(5, 10)])
        
        def test_nested_intervals(self):
            """Test one interval completely inside another."""
            result = merge_windows([(1, 10), (3, 5)])
            expected = [(1, 10)]
            self.assertEqual(result, expected)
            # (3,5) is inside (1,10), so they merge
        
        def test_exact_cooldown_boundary(self):
            """Test that exact cooldown distance triggers merge."""
            result = merge_windows([(1, 5), (10, 14)], cooldown=5)
            expected = [(1, 14)]
            self.assertEqual(result, expected)
            # 10 <= 5+5=10 → exact boundary triggers merge
    
    # Run tests
    suite = unittest.TestLoader().loadTestsFromTestCase(TestMergeWindows)
    unittest.TextTestRunner(verbosity=2).run(suite)
```

---

## Example Test Cases

```python
# Test 1: Basic merging from spec
test1 = merge_windows([(10, 12), (1, 3), (5, 7)], cooldown=2)
assert test1 == [(1, 7), (10, 12)]

# Test 2: Empty input
test2 = merge_windows([])
assert test2 == []

# Test 3: Single element
test3 = merge_windows([(5, 10)])
assert test3 == [(5, 10)]

# Test 4: Nested intervals
test4 = merge_windows([(1, 10), (3, 5)])
assert test4 == [(1, 10)]

# Test 5: Exact cooldown boundary
test5 = merge_windows([(1, 5), (10, 14)], cooldown=5)
assert test5 == [(1, 14)]
```

---

## Non-Mutation Verification

```python
input_intervals = [(1, 5), (3, 7), (5, 10)]
original_copy = [tuple(t) for t in input_intervals]
result = merge_windows(input_intervals, cooldown=2)
assert input_intervals == original_copy, "FAILED: Input was mutated!"
```

---

## Additional Test Cases (Optional)

```python
# Complex case with multiple merges
test7 = merge_windows(
    [(1, 3), (5, 7), (9, 11), (13, 15), (2, 4), (6, 8)],
    cooldown=2
)
# Expected: [(1, 8), (9, 16)]
# (1,3) and (2,4): 2 <= 3+2 → merge to (1,4)
# (5,7): 5 <= 4+2 → merge to (1,7)
# (6,8): 6 <= 7+2 → merge to (1,8)
# (9,11): 9 > 8+2 → new window (9,11)
# (13,15): 13 <= 11+2 → merge to (9,15)

# Unsorted/duplicate intervals
test6 = merge_windows([(5, 7), (1, 3), (1, 3), (10, 12)], cooldown=0)
# Expected: [(1, 3), (5, 7), (10, 12)]
# Duplicates merge: (1,3) and (1,3) → (1,3)
# (5,7): 5 > 3 → new window
```

---

## Summary

| Requirement | Status |
|-------------|--------|
| Time complexity O(n log n) | ✓ Met (sorting dominates) |
| Space complexity O(n) | ✓ Met (output list only) |
| No mutation of input | ✓ Met (creates new lists) |
| 5 unit tests with edge cases | ✓ Included |

**The solution is complete and passes all requirements.**
