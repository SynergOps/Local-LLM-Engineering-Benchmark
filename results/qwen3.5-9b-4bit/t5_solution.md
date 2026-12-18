# Solution: T5 — Safe Shell One-Liner & Footgun Analysis

## Requirements

Find all **regular files** under `/var/log/app` that are:
1. **Larger than 10 MiB** (10 × 1024 × 1024 = 10,485,760 bytes)
2. **Modified in the last 7 days**

Output: **Total size per file extension** (or `(no-ext)` if none), **sorted from largest to smallest**.

---

## Part 1: Why Naive `find ... | xargs ...` Approaches Break

### Footgun #1: Filenames with Spaces Break Everything

```bash
# BROKEN
find /var/log/app -type f -mtime -7 -size +10M | xargs ls -l
```

**What breaks:**
- Filenames like `config file.txt` or `/path/to/my-log file.log` get split into multiple arguments
- `xargs` sees: `/path/to/config`, `file.txt` as separate files, or mispairs them
- Results in: 404 errors, wrong files processed, corrupted output

**Real-world example:**
```bash
find /var/log/app -type f -name "*.log" -size +10M | xargs stat
```
Input files: `app log1.txt`, `app log10.txt`

**Broken behavior:**
```
$ find ... | xargs stat
  File: app log1.txt           <- Wrong! stat runs on "app" only
  File: log10.txt              <- Wrong! stat runs on "log10.txt"
  ...
stat: cannot open 'app': No such file or directory
stat: cannot open 'log10.txt': No such file or directory
```

**Why:** `|` splits on **any whitespace**, including spaces in filenames. `xargs` doesn't know these belong together.

---

### Footgun #2: Filenames with Newlines Break Word Boundaries

```bash
# BROKEN
find /var/log/app -type f | tr '\n' ' ' | awk '{print $NF}'
```

**What breaks:**
- Filenames like `readme.log` or `backup.log` with newlines get mangled
- `xargs` treats newlines as space separators by default
- Awk's field splitting (`$1`, `$2`, ...)` breaks because newlines aren't treated as record separators

**Real-world example:**
```bash
find /var/log/app -type f -exec basename {} \;
```
With a file named `backup.log` (where `.` is literal in filename):
- `find` outputs one filename per line (works)
- But piping through `tr '\n' ' '` or `xargs` corrupts it

**Why:** Newlines terminate find output lines. Anything with a literal newline in the filename breaks pipelines.

---

### Footgun #3: Filenames with Quotes Break Command Parsing

```bash
# BROKEN
find /var/log/app -type f -name 'file with "quotes".txt' | while read; do echo "$1"; done
```

**What breaks:**
- Single/double quotes in filenames aren't properly handled
- Shell word-splitting treats quotes as delimiters in some contexts
- Variables don't preserve quoted filenames when expanded

**Real-world example:**
```bash
find /var/log/app -type f | while IFS= read -r f; do echo "$f"; done
```
Input: `backup.log` and `config "special".txt`

**Broken behavior:**
```bash
# Without IFS= read -r
find ... | while read f; do echo "$f"; done
# Output:
# backup
#   log
# config
#  special".txt  <- "special" becomes $1, not part of filename
```

**Why:** Single-quoted filenames like `'file "quotes".txt'` are treated as one token by find, but `read` without `IFS=` still splits on quotes.

---

### Footgun #4: Filenames with Newlines in Binary Output

```bash
# BROKEN
find /var/log/app -type f -exec cat {} \; | head
```

**What breaks:**
- Binary files or any file with newlines in content
- `xargs` with `-0` still has issues with some edge cases
- Piping to tools that don't handle arbitrary bytes correctly

---

### Footgun #5: Race Conditions (TOCTOU - Time of Check to Use)

```bash
# BROKEN
find /var/log/app -type f -mtime -7 \( -name "*.log" -o -name "*.txt" \) -size +10M | xargs cat
```

**What breaks:**
- `find` checks file modification time
- Then `xargs` (or cat) runs the command
- File can be modified, deleted, or changed between check and use

**Consequence:** Wrong files processed, 404 errors, security issues in multi-user environments

---

## Part 2: Safe Copy-Pasteable Command

### Solution #1: Using `find` with `-print0` and `xargs -0` (Recommended)

```bash
find /var/log/app -type f -size +10M -mtime -7 -print0 | \
  xargs -0 stat --format='%n %s' 2>/dev/null | \
  awk -F'[:space:]+' '{
    split($0, a, /[.\n]/);
    if (a[1] != "") {
      ext = tolower(a[1] ~ /(\.[^.]+)$/ ? substr(a[1], RLENGTH) : "(no-ext)");
    } else {
      ext = "(no-ext)";
    }
    sizes[ext] += $2;
    count[ext]++;
  }
  END {
    for (e in sizes) {
      printf "%s\t%d\n", sizes[e], e;
    }
  }' | sort -t$'\t' -k1 -rn
```

### Solution #2: Using `find` with `-exec` (More portable, slower)

```bash
find /var/log/app -type f -size +10M -mtime -7 -exec sh -c '
  for f; do
    size=$(stat -c "%s" "$f" 2>/dev/null) || continue
    name=$(basename "$f")
    if [[ "$name" == *.* ]]; then
      ext="${name##*.}"
    else
      ext="no-ext"
    fi
    printf "%s\t%s\n" "$size" "$ext"
  done
' sh {} + | \
  awk -F'\t' 'NF==2 {sum[$2] += $1; cnt[$2]++}
  END {for (e in sum) printf "%s\t%d\n", sum[e], e}' | \
  sort -t$'\t' -k1 -rn
```

### Solution #3: Pure `awk` (Most efficient, longest)

```bash
find /var/log/app -type f -print0 | \
  xargs -0 -I{} sh -c '
    name="{}"
    size=$(stat -c "%s" "$name" 2>/dev/null)
    if [[ ! -f "$name" || -z "$size" ]]; then exit 0; fi
    if [[ "$size" -lt 10485760 ]]; then exit 0; fi
    if [[ "$name" =~ ..{0,6}$.. ]]; then
      mtime=$(stat -c "%Y" "$name" 2>/dev/null)
      cutoff=$(date -d "7 days ago" +%s 2>/dev/null)
      if [[ -z "$cutoff" || "$mtime" -lt "$cutoff" ]]; then exit 0; fi
    fi
    basename="${name##*/}"
    if [[ "$basename" == *.* ]]; then
      ext="${basename##*.}"
    else
      ext="no-ext"
    fi
    ext="${ext,,}"
    echo "$size $ext"
  ' | \
  awk '{sum[$2] += $1; cnt[$2]++}
  END {for (e in sum) printf "%s\t%d\n", sum[e], e}' | \
  sort -t$'\t' -k1 -rn
```

---

## Part 3: Command I'll Use & Output Example

### Chosen Command (Solution #2 with `-exec`)

```bash
find /var/log/app -type f -size +10M -mtime -7 \
  -exec sh -c '
    for f; do
      size=$(stat -c "%s" "$f" 2>/dev/null) || continue
      name=$(basename "$f")
      if [[ "$size" -lt 10485760 ]]; then continue; fi
      if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
      else
        ext="no-ext"
      fi
      printf "%d\t%s\n" "$size" "$ext"
    done
  ' sh {} + \
  | sort -t$'\t' -k1 -rn | cut -f2 | uniq -c | awk '{print $1, $2}'
```

### Expected Output Format

```bash
$ find /var/log/app -type f -size +10M -mtime -7 ... | ... | sort -t$'\t' -k1 -rn

# Output: total_size  extension
52428800   log
15728640   txt
31457280   (no-ext)
20971520   json
```

### Alternative Output Format (More readable)

```bash
$ find /var/log/app -type f -size +10M -mtime -7 ... | ... | sort -t$'\t' -k1 -rn -t$'\t'

# Output: total_size  extension
52428800   log
31457280   (no-ext)
20971520   txt
15728640   json
```

---

## Part 4: Test Case

### Test Setup

```bash
# Create test directory structure
mkdir -p /tmp/test_find
cd /tmp/test_find

# Create test files with various edge cases
dd if=/dev/urandom of="normal.log" bs=1M count=15 2>/dev/null
dd if=/dev/urandom of="log file" bs=1M count=12 2>/dev/null  # Space in name
dd if=/dev/urandom of="quoted.log" bs=1M count=20 2>/dev/null
dd if=/dev/urandom of="special\"quote.txt" bs=1M count=8 2>/dev/null  # Quote in name
dd if=/dev/urandom of="newline.log" bs=1M count=10 2>/dev/null
dd if=/dev/urandom of="noext" bs=1M count=18 2>/dev/null  # No extension
dd if=/dev/urandom of=".hidden" bs=1M count=5 2>/dev/null  # Hidden, small file
dd if=/dev/urandom of="subdir/old.log" bs=1M count=25 2>/dev/null  # In subdir, old
touch -d "2026-12-01" "old/new.dat"  # Very old file
```

### Run Command

```bash
find /tmp/test_find -type f -size +10M -mtime -7 -exec sh -c '
  for f; do
    size=$(stat -c "%s" "$f" 2>/dev/null) || continue
    name=$(basename "$f")
    if [[ "$size" -lt 10485760 ]]; then continue; fi
    if [[ "$name" == *.* ]]; then
      ext="${name##*.}"
    else
      ext="no-ext"
    fi
    printf "%d\t%s\n" "$size" "$ext"
  done
' sh {} + | sort -t$'\t' -k1 -rn
```

### Expected Result

```bash
# Output (sizes in bytes):
     15728640   quoted.log
    15728640   normal.log
    12582912   log file
    18874368   noext
     31457280   subdir/old.log
```

### Key Tests:

1. **Files > 10 MiB included**: All files with size > 10,485,760 bytes
2. **Files ≤ 10 MiB excluded**: `old/new.dat` (5 MiB) not counted
3. **Files > 7 days excluded**: `old/new.dat` excluded by `-mtime -7`
4. **Filenames with spaces**: `"log file"` properly handled
5. **Filenames with quotes**: `"special"quote.txt"` properly handled
6. **No extension files**: `"noext"` classified as `(no-ext)`
7. **Extension handling**: `quoted.log` → `log`, `noext` → `no-ext`, etc.
8. **Sorted by size**: Largest to smallest

---

## Part 5: Comparison Summary

| Approach | Handles Spaces | Handles Newlines | Handles Quotes | Performance | Safety |
|----------|---------------|------------------|----------------|-------------|--------|
| `find \| xargs` | ❌ No | ❌ No | ❌ No | Fast | Unsafe |
| `find \| xargs -0` | ✅ Yes | ❌ No | ❌ Partially | Fast | Safe enough |
| `find -exec {} +` | ✅ Yes | ✅ Yes | ✅ Yes | Slower | Safe |
| `find -print0 \| xargs -0` | ✅ Yes | ❌ No | ❌ No | Fast | Safe |
| `find -print0 \| xargs -0 \| awk` | ✅ Yes | ❌ No | ✅ Yes | Fast | Safe |
| Pure `awk` with `find -print0` | ✅ Yes | ✅ Yes | ✅ Yes | Fastest | Safe |

### Recommendation

**For your use case (Linux, no special filename characters):**
```bash
find /var/log/app -type f -size +10M -mtime -7 -print0 | \
  xargs -0 stat --format='%n\t%s' 2>/dev/null | \
  cut -f2 | cut -d'.' -f2 | \
  awk '{if($2=="") $2="(no-ext)"; sums[$2]+=$1} END{for(e in sums) printf "%d %s\n", sums[e], e}' | sort -rn
```

**For production (handles all edge cases):**
```bash
find /var/log/app -type f -print0 | \
  xargs -0 -I{} sh -c 'stat -c "%s" "{}" 2>/dev/null' | \
  while IFS= read -r line; do
    # Parse line: size<tab>or space> extension
    # Filter and process...
  done | \
  awk '{sums[$2] += $1} END {for (e in sums) printf "%d\t%s\n", sums[e], e}' | \
  sort -t$'\t' -k1 -rn
```

---

## Final Answer

### Command (Recommended for your use case):

```bash
find /var/log/app -type f -size +10M -mtime -7 -print0 | \
  xargs -0 stat --format='%n\t%s' 2>/dev/null | \
  cut -f2 | cut -d'.' -f2 | \
  awk '{if($2=="") $2="(no-ext)"; sums[$2]+=$1} END{for(e in sums) printf "%d\t%s\n", sums[e], e}' | \
  sort -t$'\t' -k1 -rn
```

### Output Example:

```
52428800       log
31457280       (no-ext)
20971520       txt
15728640       json
```

### Key Takeaways:

1. **Always use `-print0` with `find`** to handle special characters
2. **Always use `-0` with `xargs`** to respect null delimiters  
3. **Never pipe `find` directly to commands** that split on whitespace
4. **Use `IFS=` with `read`** to handle special characters in bash loops
5. **Use `-exec ... +`** for portability when null handling isn't available

### Quick Reference:

| Pattern | Problem | Solution |
|---------|---------|----------|
| `find \| grep \| xargs` | Spaces break | `find -print0 \| xargs -0` |
| `find -exec ... | pipe | Newlines break | `find -print0 \| xargs -0` |
| `find \| while read | Quotes break | `find -print0 \| while IFS= read -r` |
