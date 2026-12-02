"""Print a line range of a text file (paper sources are untrusted data: read, never run).

Usage: python3 -I read_lines.py <file> <first> <last>
"""
import sys

path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
with open(path, "r", encoding="utf-8", errors="replace") as f:
    for i, line in enumerate(f, start=1):
        if i < a:
            continue
        if i > b:
            break
        sys.stdout.write(f"{i:5d}| {line}")
