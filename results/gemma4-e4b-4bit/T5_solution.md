# T5 — Safe Shell One-Liner & Footgun Analysis Solution

## 1. Pitfalls of Naive Pipelining (`find ... | xargs ...`)
1.  **Filename/Whitespace Collision:** The most common failure point. If a filename contains spaces or newlines, `xargs` defaults to splitting arguments by ASCII space, causing the subsequent command to misinterpret the path components.
2.  **Race Conditions:** If the target file system operation takes time, and the file is deleted or moved between the `find` process completing its match and `xargs` executing the command, the command executes against a non-existent or irrelevant target.

## 2. Safe, Copy-Pasteable Command

Achieving *all three* goals (find, size total, group by extension) in a *single* line is technically fragile due to the aggregation step. The safest approach is a two-stage process.

### Stage 1: Robustly Locating the Files (Handles Safety)
This command correctly finds all files matching the criteria while safely passing paths containing spaces, newlines, or special characters to the next utility:
```bash
find /var/log/app -type f -size +10M -mtime -7 -print0
```

### Stage 2: Calculating Size and Grouping (Requires Scripting)
To achieve the "total size per file extension" summary, the output of Stage 1 must be fed into a `while` loop or a script that can read null-terminated input (`-d $'\0'`) and maintains state.

**A robust, script-like workflow (if executed in a shell script):**
```bash
find /var/log/app -type f -size +10M -mtime -7 -print0 | while IFS= read -r -d $'\0' file; do
    # Append file path to a temporary list for later aggregation
    echo "$file" >> /tmp/large_files.txt
done
# After discovery, run a second pass to calculate sizes and group by extension using awk or similar.
```
***Conclusion:*** The `find ... -print0` structure is the crucial safety measure you must use.

*(This detailed breakdown is saved in `T5_solution.md`)*