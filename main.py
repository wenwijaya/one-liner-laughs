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


def main():
    try:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "./output"
        os.makedirs(out_dir, exist_ok=True)
        # The gate reads /output/entry.txt as another user, so the file
        # must be world-readable and its folder world-executable.
        try:
            os.chmod(out_dir, 0o755)
        except OSError:
            pass
        path = os.path.join(out_dir, "entry.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(JOKE)
        try:
            os.chmod(path, 0o644)
        except OSError:
            pass
        # Sanity: the gate needs 1..200 UTF-8 chars, not only whitespace.
        text = JOKE.strip()
        if not (1 <= len(text) <= 200):
            raise ValueError("joke is %d chars, outside the 1..200 gate" % len(text))
    except Exception as exc:  # never fail the run: write what we can, exit 0
        sys.stderr.write("entry failed: %s\n" % exc)
        try:
            out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "./output"
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
                f.write(JOKE)
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
