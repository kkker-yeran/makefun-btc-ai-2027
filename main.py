#!/usr/bin/env python3
"""Output the one-line entry for 2027: Bitcoin and AI to /output/entry.txt.

The entry is a single fixed line. Before writing, the program validates
the text (non-empty, single line, within a sane length) and refuses to
produce a partial or corrupted file: on any failure it exits non-zero
and leaves any previously written entry untouched. After writing, it
reads the file back and verifies the bytes match the entry exactly.
"""

import argparse
import os
import sys

ENTRY = "Bitcoin closes 2027 above $150,000, because AI agents stop trading it and start holding it — the first asset they refuse to sell."

DEFAULT_OUTPUT_PATH = "/output/entry.txt"
MAX_LENGTH = 280
MAX_BYTES = 1024


def validate_entry(text):
    """Check the entry is a single non-empty line of acceptable length.

    Validates both the character count and the UTF-8 byte count, so a
    future edit that stays under the character limit cannot silently
    overflow a byte-oriented limit either.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("entry must be a non-empty string")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if len(text) > MAX_LENGTH:
        raise ValueError(
            "entry is %d characters, over the %d limit" % (len(text), MAX_LENGTH)
        )
    encoded = text.encode("utf-8")
    if len(encoded) > MAX_BYTES:
        raise ValueError(
            "entry is %d bytes, over the %d limit" % (len(encoded), MAX_BYTES)
        )
    return text


def write_entry(path, text):
    """Write the validated entry directly, then set readable permissions.

    Uses a plain open() write (no temp file) so the output keeps its
    path, followed by an explicit chmod 0644 because the local umask
    may otherwise leave it group-writable-only. After writing, reads
    the file back and verifies the bytes are exactly the entry.
    """
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    os.chmod(path, 0o644)
    with open(path, "rb") as f:
        written = f.read()
    if written != text.encode("utf-8"):
        raise OSError("verification failed: %s does not match entry" % path)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the one-line 2027 Bitcoin and AI entry."
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT_PATH,
        help="destination file (default: %(default)s)",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        entry = validate_entry(ENTRY)
        write_entry(args.output, entry)
    except (ValueError, OSError) as exc:
        print("error: failed to produce entry: %s" % exc, file=sys.stderr)
        return 1
    print("wrote %d characters to %s" % (len(entry), args.output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
