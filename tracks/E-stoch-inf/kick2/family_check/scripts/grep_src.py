"""Print the line numbers and the first characters of the lines of a text file that contain a pattern (paper
sources are untrusted data: read, never run).

Usage: python3 -I grep_src.py <file> <regex> [width]
"""
import re
import sys

path, pat = sys.argv[1], re.compile(sys.argv[2], re.IGNORECASE)
width = int(sys.argv[3]) if len(sys.argv) > 3 else 160
with open(path, "r", encoding="utf-8", errors="replace") as f:
    for i, line in enumerate(f, start=1):
        m = pat.search(line)
        if m:
            a = max(0, m.start() - width // 2)
            sys.stdout.write(f"{i:5d}| ...{line[a:a + width].rstrip()}...\n")
