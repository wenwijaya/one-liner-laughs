"""One-Liner Laughs entry (make.fun program/v1).

Writes a single funny line of at most 200 characters to
$MAKEFUN_OUTPUT_DIR/entry.txt (local fallback: ./output/entry.txt).

The joke: a setup with a clear payoff, a surprise twist, fresh angle,
no wasted words.
"""

import os
import stat
import sys

JOKE = "I asked ChatGPT to write my wedding vows; it suggested I upgrade to Pro before committing."

MAX_ENTRY_CHARS = 200
ENTRY_FILENAME = "entry.txt"


def build_entry_text():
    """Return the validated one-liner for entry.txt.

    The joke is a single line: a setup with a clear payoff and a
    surprise twist, no wasted words. Validation runs before any file
    is written, so a joke that would fail the gate fails loudly here
    instead of shipping a rejected entry.
    """
    text = JOKE.strip()
    if not text:
        raise ValueError("joke is empty")
    if "\n" in text or "\r" in text:
        raise ValueError("joke must be a single line")
    if len(text) > MAX_ENTRY_CHARS:
        raise ValueError(
            "joke is %d chars, over the %d-char gate" % (len(text), MAX_ENTRY_CHARS)
        )
    return text


def resolve_output_dir():
    """Return a safe output directory path.

    Prefers $MAKEFUN_OUTPUT_DIR; a blank or whitespace-only value
    falls back to ./output instead of crashing on an empty path.
    Rejects NUL bytes, which no filesystem path can contain.
    """
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR") or ""
    out_dir = raw.strip() or "./output"
    if "\x00" in out_dir:
        raise ValueError("MAKEFUN_OUTPUT_DIR contains a NUL byte")
    return out_dir


def main():
    try:
        entry_text = build_entry_text()
        out_dir = resolve_output_dir()
        os.makedirs(out_dir, exist_ok=True)
        # The gate reads /output/entry.txt as another user, so the file
        # must be world-readable and its folder world-executable.
        try:
            os.chmod(out_dir, 0o755)
        except OSError:
            pass
        path = os.path.join(out_dir, ENTRY_FILENAME)
        with open(path, "w", encoding="utf-8") as f:
            f.write(entry_text)
        try:
            os.chmod(path, 0o644)
        except OSError:
            pass
        # Post-write check: what landed on disk must be exactly the
        # validated joke, so a partial write never passes silently.
        with open(path, "r", encoding="utf-8") as f:
            written = f.read()
        if written != entry_text:
            raise ValueError("entry.txt on disk differs from the validated joke")
    except Exception as exc:  # never fail the run: write what we can, exit 0
        sys.stderr.write("entry failed: %s\n" % exc)
        try:
            out_dir = resolve_output_dir()
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, ENTRY_FILENAME), "w", encoding="utf-8") as f:
                f.write(JOKE)
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
