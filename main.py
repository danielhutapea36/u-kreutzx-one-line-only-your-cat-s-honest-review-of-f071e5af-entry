#!/usr/bin/env python3
"""Entry for make.fun's "One Line Only: Your Cat's Honest Review of You".

Writes one sentence -- the honest review a cat would give its human --
to $MAKEFUN_OUTPUT_DIR/entry.txt (default ./output), validating the
output gate first: UTF-8 text, 1-120 characters, not only white space,
a single line, no control characters, no leading or trailing white
space, no U+2028/U+2029 line separators, no U+0085 next-line character,
no zero-width characters, no byte order mark. Deterministic: Python
standard library only, no network, no randomness, no clock. The
written file is read back and verified byte for byte against the
validated line.
"""

import os
import sys

LINE = "He asks why I stare at the wall \u2014 the wall asked first, and it listens better than he does."

MIN_CHARS = 1
MAX_CHARS = 120


def validate(text):
    """Raise ValueError unless text passes the bounty output gate."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if text.startswith("\ufeff"):
        raise ValueError("entry must not start with a byte order mark")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(text))
        )
    if not text.strip():
        raise ValueError("entry must not be only white space")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing white space")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if "\u2028" in text or "\u2029" in text:
        raise ValueError("entry must not contain U+2028 or U+2029")
    if "\u0085" in text:
        raise ValueError("entry must not contain U+0085 (next line)")
    for ch in text:
        if ch in "\u200b\u200c\u200d":
            raise ValueError("entry must not contain zero-width characters")
    for ch in text:
        if ord(ch) < 0x20 or ord(ch) == 0x7F:
            raise ValueError("entry must not contain control characters")


def main():
    validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.getcwd(), "output"
    )
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = LINE.encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)
    with open(path, "rb") as fh:
        back = fh.read()
    if back != data:
        raise ValueError("entry.txt read-back does not match the validated line")
    print(
        "wrote %s (%d characters, %d bytes)" % (path, len(LINE), len(data))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
