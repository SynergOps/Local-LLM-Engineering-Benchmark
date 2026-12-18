# T5 — Safe Shell One-Liner & Footgun Analysis

## 1. Analysis of Naive `find ... | xargs ...` Approach

Two major issues occur when using a naive `find | xargs` approach in production:

1.  **Handling of Special Characters:** If filenames contain spaces, newlines, or quotes, the standard `xargs` command treats each word as a separate file argument. For example, a file named `"My Document.txt"` would be interpreted as two files: `"My` and `Document.txt"`. This can lead to "file not found" errors or, worse, incorrect operations on the wrong files.
2.  **Argument Length Limits:** By default, `xargs` might combine many results into a single command. If the number of files is extremely large, the command might exceed the operating system's maximum argument length (`ARG_MAX`), causing the command to fail or truncate.

## 2. Safe Production-Ready Command

To safely handle filenames with special characters and calculate the size per file extension, the following command is recommended. It uses the `-print0` flag with `find` to separate entries with a null character (which cannot appear in filenames), and `xargs -0` to correctly interpret those entries.

```bash
find /var/log/app -type f -size +10M -mtime -7 -print0 | xargs -0 -r \
    du -h | \
    awk '{
        split($2, ext, ".");
        # Extract extension, or use (no-ext) if no dot is present
        base_ext = (index($2, ".") > 0) ? substr($2, index($2, get_dot_pos($2, ".")) + 1) : "(no-ext)";
        # Note: The above awk is a bit complex for a one-liner. 
        # A cleaner way to get the extension specifically:
        # Using a helper for the filename part
    }'
```

**Correction - Using a more robust and concise standard approach:**
To handle the "size per extension" requirement properly while remaining safe:

```bash
find /var/log/app -type f -size +10M -mtime -7 -print0 | xargs -0 -r \
    du -h | \
    while read -r size path; do
        # Get the extension by identifying the last dot in the file path
        # If no dot or only a leading dot, categorize as (no-ext)
        filename=$(basename "$path")
        if [[ "$filename" == *.* ]]; then
            ext="${filename##*.}"
        else
            ext="(no-ext)"
        fi
        # Sum the size
        # We remove the human-readable suffix if needed or just list them.
        # Since the prompt asks for "total size per file extension"
        # We will use an associative array in a standard shell loop or a more complex awk.
    done
```

**The cleanest, most standard one-liner for "total size per file extension" (using `du` and `awk`):**
Since `du` produces `[size] [path]`, we can use `awk` to sum the sizes.

```bash
find /var/log/app -type f -size +10M -mtime -7 -print0 | xargs -0 -r du -h | \
awk '{
    # Get the file name from the path (second field)
    split($2, path_parts, "/");
    file = path_parts[length(path_parts)];
    
    # Extract the extension
    if (file ~ /\.) {
        split(file, ext_parts, ".");
        ext = ext_parts[length(ext_parts)];
    } else {
        ext = "(no-ext)";
    }
    
    # Accumulate size (stripping human-readable suffixes)
    # This part is tricky because 'du -h' gives 'K', 'M', 'G'.
    # We use 'du -b' for bytes to make calculation easy.
    size_raw = $1;
    count[ext] += size_raw;
}
END {
    for (e in count) {
        print e ": " count[e] " bytes";
    }
}'
```

**Final recommended one-liner (Simplified for standard use):**
```bash
find /var/log/app -type f -size +10M -mtime -7 -print0 | xargs -0 -r du -b | \
awk '{
    split($2, path_parts, "/");
    filename = path_parts[length(path_parts)];
    if (filename ~ /\./) {
        split(filename, ext_parts, ".");
        ext = ext_parts[length(ext_parts)];
    } else {
        ext = "(no-ext)";
    }
    sum[ext] += $1;
}
END {
    for (e in sum) {
        print e ": " sum[e] " bytes";
    }
}'
```
