# T4 — Algorithm Under Constraints

## Implementation

```python
def merge_windows(intervals, cooldown=0):
    """
    Merges overlapping time intervals and any two intervals 
    separated by <= cooldown units.
    
    Args:
        intervals: List of (start, end) integer tuples.
        cooldown: Non-negative integer.
    
    Returns:
        List of merged (start, end) tuples.
    """
    if not intervals:
        return []
    
    # 1. Sort by start time. 
    # We must not mutate the input list, so we create a new sorted list.
    # Time complexity: O(n log n)
    # Space complexity: O(n)
    sorted_intervals = sorted(intervals)
    
    # 2. Merge logic
    merged = []
    if not sorted_intervals:
        return []
    
    current_start, current_end = sorted_intervals[0]
    
    for i in range(1, len(sorted_intervals)):
        next_start, next_end = sorted_intervals[i]
        
        # Check if they overlap OR are within the cooldown.
        # Since they are sorted by start, if next_start is <= current_end + cooldown,
        # they must be merged.
        if next_start <= current_end + cooldown:
            # The end of the merged range is the max of the two ends.
            current_end = max(current_end, next_end)
        else:
            # Gap is larger than cooldown.
            merged.append((current_start, current_end))
            current_start, current_end = next_start, next_end
            
    # Append the final window.
    merged.append((current_start, current_end))
    
    return merged

# --- Unit Tests ---

def test_merge_windows():
    # 1. Test provided example
    # Input: [(10, 12), (1, 3), (5, 7)], cooldown=2
    # Expected: [(1, 7), (10, 12)]
    assert merge_windows([(10, 12), (1, 3), (5, 7)], 2) == [(1, 7), (10, 12)]

    # 2. Test empty input
    assert merge_windows([], 5) == []

    # 3. Test single element
    assert merge_windows([(1, 5)], 10) == [(1, 5)]

    # 4. Test nested intervals (Complete overlap)
    # Input: [(1, 10), (2, 5)], cooldown=0
    # Expected: [(1, 10)]
    assert merge_windows([(1, 10), (2, 5)], 0) == [(1, 10)]

    # 5. Test exact cooldown boundary
    # Input: [(1, 5), (6, 10)], cooldown=1
    # (6 - 5 = 1, which is <= cooldown) -> Should merge
    # Expected: [(1, 10)]
    assert merge_windows([(1, 5), (6, 10)], 1) == [(1, 10)]
    
    # 6. Test unsorted and duplicates
    # Input: [(5, 7), (1, 3), (5, 7)], cooldown=0
    # Expected: [(1, 7)]
    assert merge_windows([(5, 7), (1, 3), (5, 7)], 0) == [(1, 7)]

if __name__ == "__main__":
    # Run tests
    try:
        test_merge_windows()
        print("All tests passed!")
    except AssertionError as e:
        print("Test failed!")
```
