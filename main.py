#!/usr/bin/env python3
"""Phone at Three Percent — a one-line comedy entry for make.fun.

Writes a single original funny sentence, spoken by a phone whose battery
has just hit 3% and is about to die, to /output/entry.txt.

The sentence won a 16-line internal blind tournament (see TOURNAMENT.md)
on the strength of its mirror twist: the phone finally treats its owner
the way the owner has treated every conversation for years. After the
tournament it was revised once, tightening the ending into a three-beat
escalation — look away, go blank, and die mid-sentence — so the last
words land on the phone's death and on the joke at the same time.

Gate (from the bounty rules): /output/entry.txt must be UTF-8 text of
1 to 140 characters and not only whitespace. This program enforces a
stricter contract before writing: exactly one line, exactly one
sentence, at most 140 characters including the trailing newline, so
the file passes the gate under either way of counting.
"""

import os
import stat
import sys

# The entry. One sentence, 127 characters; 128 with the trailing newline.
ENTRY = (
    "I'm at 3%, so I finally get to do what you've done to every "
    "conversation since 2019: look away, go blank, and die mid-sentence."
)

OUTPUT_PATH = "/output/entry.txt"
MAX_FILE_CHARS = 140
FILE_MODE = 0o644
TERMINATORS = ".!?"


def validate_entry(text: str) -> None:
    """Raise ValueError unless *text* is one clean sentence within the gate."""
    if not text.strip():
        raise ValueError("entry must not be empty or only whitespace")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("entry must be a single printable line (no control characters)")
    if "  " in text:
        raise ValueError("entry must not contain double spaces")
    if text[-1] not in TERMINATORS:
        raise ValueError("entry must end with sentence punctuation")
    if sum(text.count(mark) for mark in TERMINATORS) != 1:
        raise ValueError("entry must be exactly one sentence")
    # The gate counts characters in the file, so budget for the newline too.
    if len(text) + 1 > MAX_FILE_CHARS:
        raise ValueError(
            f"entry plus newline is {len(text) + 1} chars, "
            f"over the {MAX_FILE_CHARS}-character gate"
        )


def write_entry(path: str, text: str) -> None:
    """Write *text* plus one trailing newline to *path* with mode 0644.

    The mode is forced with fchmod after opening, so the result is 0644
    regardless of the process umask or the mode of a pre-existing file.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    payload = (text + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, FILE_MODE)
    try:
        os.fchmod(fd, FILE_MODE)
        view = memoryview(payload)
        while view:
            view = view[os.write(fd, view):]
    finally:
        os.close(fd)


def verify_entry(path: str, text: str) -> None:
    """Read the file back and confirm content, length, and mode."""
    with open(path, "rb") as fh:
        raw = fh.read()
    if raw.decode("utf-8") != text + "\n":
        raise RuntimeError(f"{path} does not contain the expected entry")
    if not 1 <= len(raw.decode("utf-8")) <= MAX_FILE_CHARS:
        raise RuntimeError(f"{path} is outside the 1-{MAX_FILE_CHARS} character gate")
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != FILE_MODE:
        raise RuntimeError(f"{path} has mode {mode:04o}, expected {FILE_MODE:04o}")


def main() -> int:
    validate_entry(ENTRY)
    write_entry(OUTPUT_PATH, ENTRY)
    verify_entry(OUTPUT_PATH, ENTRY)
    print(f"wrote {OUTPUT_PATH}: {len(ENTRY)} chars (+1 newline), mode 0644")
    print(ENTRY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
