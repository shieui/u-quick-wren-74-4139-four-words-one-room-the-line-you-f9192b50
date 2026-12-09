#!/usr/bin/env python3
"""Four Words, One Room: The Line You Said Out Loud.

Writes one line (<=140 chars) to <output dir>/entry.txt: one sentence of
context, then the line as it was said out loud, quoted as speech.
Deterministic, stdlib only, no network.

The entry line is validated strictly before anything is written:
1-140 characters, a single line, and not only whitespace. Any violation
fails loudly (non-zero exit, message on stderr) and writes nothing.
After writing, the file is read back and verified byte-identical.
"""
import os
import sys

ENTRY = (
    'The panel had just asked why I left my last job. '
    '"Well \u2014 they fired me. I mean, we parted ways, we\u2014 '
    'sorry, can I start over?"'
)

MAX_CHARS = 140


def validate_entry(text: str) -> None:
    """Fail loudly unless text is a valid one-line entry."""
    if not isinstance(text, str):
        raise ValueError(f"entry must be str, got {type(text).__name__}")
    if not text.strip():
        raise ValueError("entry must not be empty or only whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} chars, over the {MAX_CHARS}-char limit"
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line (no newline characters)")


def resolve_output_dir() -> str:
    """Honor MAKEFUN_OUTPUT_DIR first, then OUTPUT_DIR, then /output."""
    for var in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(var)
        if value:
            return value
    return "/output"


def main() -> int:
    try:
        validate_entry(ENTRY)
    except ValueError as exc:
        print(f"error: invalid entry: {exc}", file=sys.stderr)
        return 2

    out_dir = resolve_output_dir()
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        print(f"error: cannot create output dir {out_dir!r}: {exc}",
              file=sys.stderr)
        return 2

    path = os.path.join(out_dir, "entry.txt")
    expected = (ENTRY + "\n").encode("utf-8")
    try:
        with open(path, "wb") as f:
            f.write(expected)
        with open(path, "rb") as f:
            actual = f.read()
    except OSError as exc:
        print(f"error: cannot write output file {path!r}: {exc}",
              file=sys.stderr)
        return 2

    if actual != expected:
        print(
            f"error: read-back verification failed for {path!r}: "
            f"wrote {len(expected)} bytes, read back {len(actual)} bytes",
            file=sys.stderr,
        )
        return 2

    print(f"wrote {len(ENTRY)}-char entry to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
