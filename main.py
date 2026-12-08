#!/usr/bin/env python3
"""Write the One-Shot TypeScript Prompt Formula entry to /output/entry.txt.

Revision pass: pins the exact expected length and sha256, rejects any
newline / carriage-return / leading-trailing whitespace in the entry text,
writes directly to the destination (no tempfile-then-rename), verifies the
bytes after writing, and checks the on-disk mode is exactly 0o644.
"""

import hashlib
import os
import stat
import sys

ENTRY = (
    "PROMPT FORMULA: 'Build a TypeScript app with strict mode, no any, "
    "one file per feature. 1) Define types first 2) Write pure functions "
    "with tests 3) No external state, no magic strings 4) Run tsc "
    "--noEmit and ESLint, fix every error before shipping 5) Ship only "
    "when tests pass and the build is green. Output: src/, tests/, "
    "README with run steps.'"
)

EXPECTED_LENGTH = 346
EXPECTED_SHA256 = "162dac4cd7e6bb89759464554584f469b3eee4c28c4065a1372d33491998739b"

OUTPUT_PATH = "/output/entry.txt"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    # Pre-write guards: no newlines, no carriage returns, no surrounding
    # whitespace — the gate counts every character and the judge reads the
    # exact text, so stray whitespace must fail loudly, not silently ship.
    if "\n" in ENTRY or "\r" in ENTRY:
        fail("entry text contains a newline or carriage return")
    if ENTRY != ENTRY.strip():
        fail("entry text has leading or trailing whitespace")
    if len(ENTRY) != EXPECTED_LENGTH:
        fail(f"entry length {len(ENTRY)} != expected {EXPECTED_LENGTH}")
    data = ENTRY.encode("utf-8")
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        fail("entry sha256 does not match pinned EXPECTED_SHA256")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "wb") as f:
        f.write(data)
    os.chmod(OUTPUT_PATH, 0o644)

    # Verify-after-write: exact bytes, length, sha256, and mode.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != data:
        fail("entry.txt bytes do not match expected text")
    if len(written) != EXPECTED_LENGTH:
        fail(f"entry.txt length {len(written)} != expected {EXPECTED_LENGTH}")
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        fail(f"entry.txt sha256 {digest} != expected {EXPECTED_SHA256}")
    mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if mode != 0o644:
        fail(f"entry.txt mode {oct(mode)} != 0o644")
    print(
        f"Wrote {OUTPUT_PATH}: {len(written)} chars, "
        f"sha256={digest}, mode=0o644"
    )


if __name__ == "__main__":
    main()
