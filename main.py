#!/usr/bin/env python3
"""Viral AI One-Line Jokes — make.fun entry.

Writes one original one-line joke to entry.txt. Python 3.13 standard
library only, fully deterministic: the same joke, byte for byte, on
every run.
"""

import os
import sys

# The joke. Setup: an AI fitness tracker praises the wearer.
# Punchline: the "steps" happened in a car. The tracker cannot tell
# a workout from a drive, and it is proud either way.
JOKE = "My AI fitness tracker congratulated me on 10,000 steps \u2014 I was driving."

MAX_CHARS = 280


def build_entry() -> str:
    """Return the single-line entry, validated against the gate."""
    line = JOKE.strip()
    if not line:
        raise ValueError("entry is empty")
    if line != JOKE:
        raise ValueError("entry has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, over the {MAX_CHARS} limit")
    return line


def output_dir() -> str:
    """Honour MAKEFUN_OUTPUT_DIR, defaulting to /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def write_entry(path: str, line: str) -> None:
    """Atomic write: temp file, fsync, rename, then fsync the directory
    so the rename itself is durable. No trailing newline."""
    data = line.encode("utf-8")
    tmp = path + ".tmp"
    with open(tmp, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)
    dir_fd = os.open(os.path.dirname(path) or ".", os.O_RDONLY)
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)
    with open(path, "rb") as handle:
        if handle.read() != data:
            raise ValueError("round-trip check failed: entry.txt differs")


def main() -> int:
    line = build_entry()
    directory = output_dir()
    os.makedirs(directory, exist_ok=True)
    write_entry(os.path.join(directory, "entry.txt"), line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
