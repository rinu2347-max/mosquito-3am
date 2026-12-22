#!/usr/bin/env python3
"""Validate and emit the one-line mosquito entry (stdlib only)."""

import os
import sys
from pathlib import Path


def load_entry() -> str:
    source = Path(__file__).resolve().parent / "entry.txt"
    text = source.read_text(encoding="utf-8")
    # Allow one trailing newline (or CRLF); anything else is extra lines.
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]
    if "\n" in text or "\r" in text:
        raise ValueError("entry.txt must contain exactly one line")
    if not 1 <= len(text) <= 100:
        raise ValueError("entry must be 1-100 characters")
    return text


def target_paths() -> list[Path]:
    paths: list[Path] = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        paths.append(Path(env_dir) / "entry.txt")
    paths.append(Path("/output/entry.txt"))
    # Local fallback so a read-only /output cannot sink an otherwise
    # valid entry; each target is attempted independently.
    paths.append(Path(__file__).resolve().parent / "output" / "entry.txt")
    unique: list[Path] = []
    for path in paths:
        if path not in unique:
            unique.append(path)
    return unique


def main() -> int:
    try:
        entry = load_entry()
    except (OSError, ValueError) as exc:
        print(f"invalid entry: {exc}", file=sys.stderr)
        return 1

    successes = 0
    for target in target_paths():
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(entry + "\n", encoding="utf-8")
            readback = target.read_text(encoding="utf-8")
            if readback.rstrip("\r\n") != entry:
                raise OSError(f"readback mismatch for {target}")
            successes += 1
        except OSError:
            # Best-effort per target: keep trying the remaining targets.
            continue

    if successes == 0:
        print("could not write entry to any output target", file=sys.stderr)
        return 1

    print(entry)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
