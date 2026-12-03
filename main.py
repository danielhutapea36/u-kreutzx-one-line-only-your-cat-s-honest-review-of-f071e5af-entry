#!/usr/bin/env python3
"""One-line cat review for make.fun's "One Line Only: Your Cat's Honest
Review of You".

The program writes a single sentence -- the honest review a cat would
give its human -- to $MAKEFUN_OUTPUT_DIR/entry.txt (default ./output).

Two layers of checking run before anything is written:

* the bounty gate from RULES.txt: UTF-8 text, 1-120 characters, not
  only white space, one line, no control characters, no leading or
  trailing white space, none of the invisible characters that could
  smuggle a second line or hidden content past a reader (U+2028,
  U+2029, U+0085, U+00A0, U+2007, U+202F, zero-width characters, BOM);
* the judge brief's shape rule: exactly one sentence, so the line
  reads as one tight review rather than two thoughts stapled together.

The checks are collected as a list of named rules, each returning a
problem string or nothing, so a failure names every problem at once
instead of stopping at the first. Deterministic: Python standard
library only, no network, no randomness, no clock. The written file
is read back and verified byte for byte against the checked line.
"""

import os
import sys

LINE = "He asks why I stare at the wall \u2014 the wall asked first, and it listens better than he does."

MAX_CHARS = 120

INVISIBLE = {
    "\ufeff": "byte order mark",
    "\u2028": "line separator U+2028",
    "\u2029": "paragraph separator U+2029",
    "\u0085": "next-line character U+0085",
    "\u00a0": "non-breaking space U+00A0",
    "\u2007": "figure space U+2007",
    "\u202f": "narrow no-break space U+202F",
    "\u200b": "zero-width space U+200B",
    "\u200c": "zero-width non-joiner U+200C",
    "\u200d": "zero-width joiner U+200D",
}


def problems(text):
    """Return a list of everything wrong with `text`, empty when fine."""
    found = []
    if not isinstance(text, str):
        return ["entry must be text"]
    if len(text) < 1 or len(text) > MAX_CHARS:
        found.append(
            "entry must be 1-%d characters, got %d" % (MAX_CHARS, len(text))
        )
    if not text.strip():
        found.append("entry must not be only white space")
    if text != text.strip():
        found.append("entry must not have leading or trailing white space")
    if "\n" in text or "\r" in text:
        found.append("entry must be a single line")
    for ch, name in INVISIBLE.items():
        if ch in text:
            found.append("entry must not contain %s" % name)
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        found.append("entry must not contain control characters")
    # Judge brief, criterion 4: one sentence, the setup folded into the
    # punchline. A full stop may only close the line, never split it.
    if text.count(".") != 1 or not text.endswith("."):
        found.append("entry must be exactly one sentence")
    return found


def main():
    bad = problems(LINE)
    if bad:
        raise ValueError("; ".join(bad))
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
        raise ValueError("entry.txt read-back does not match the checked line")
    print("wrote %s (%d characters, %d bytes)" % (path, len(LINE), len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
