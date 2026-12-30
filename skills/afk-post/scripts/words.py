#!/usr/bin/env python3
"""python3 words.py draft.md 600  -> counts every word the person has to read, links' addresses left out."""
import re
import sys


def count(text):
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"https?://\S+", "", text)
    return len(re.findall(r"[^\W_]+(?:['’.,\-][^\W_]+)*", text))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("use: words.py draft.md 600")
    with open(sys.argv[1], encoding="utf-8") as f:
        n = count(f.read())
    limit = int(sys.argv[2])
    print(f"{n} words, limit {limit}: " + ("fine" if n <= limit else f"cut {n - limit}"))
