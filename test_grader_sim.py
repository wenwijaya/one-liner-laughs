"""Grader simulation for the One-Liner Laughs entry.

Mimics the make.fun program/v1 grade: copy the repo read-only to a
temp dir, run main.py there with MAKEFUN_OUTPUT_DIR pointing at a
separate output dir, then check the gate on /output/entry.txt:
UTF-8 text, 1..200 characters, not only whitespace.

Usage: python3 test_grader_sim.py
Exit 0 only when the simulated grade passes.
"""

import os
import shutil
import stat
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.abspath(__file__))
EXPECTED = "I asked ChatGPT to write my wedding vows; it suggested I upgrade to Pro before committing."


def make_readonly_tree(src, dst):
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    for root, dirs, files in os.walk(dst):
        for name in dirs:
            os.chmod(os.path.join(root, name), 0o555)
        for name in files:
            os.chmod(os.path.join(root, name), 0o444)


def main():
    tmp = tempfile.mkdtemp(prefix="one-liner-sim-")
    repo_copy = os.path.join(tmp, "repo")
    out_dir = os.path.join(tmp, "output")
    try:
        make_readonly_tree(REPO, repo_copy)
        env = dict(os.environ)
        env["MAKEFUN_OUTPUT_DIR"] = out_dir
        proc = subprocess.run(
            [sys.executable, "main.py"],
            cwd=repo_copy,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        print("exit code:", proc.returncode)
        if proc.stdout:
            print("stdout:", proc.stdout)
        if proc.stderr:
            print("stderr:", proc.stderr)
        assert proc.returncode == 0, "program exited non-zero"
        entry = os.path.join(out_dir, "entry.txt")
        assert os.path.isfile(entry), "no /output/entry.txt written"
        mode = stat.S_IMODE(os.stat(entry).st_mode)
        assert mode & 0o444, "entry.txt is not world-readable (mode %o)" % mode
        with open(entry, "rb") as f:
            raw = f.read()
        text = raw.decode("utf-8")
        print("entry.txt (%d chars): %r" % (len(text), text))
        assert text == EXPECTED, "entry text differs from the joke"
        assert 1 <= len(text) <= 200, "gate: length %d outside 1..200" % len(text)
        assert text.strip(), "gate: entry is only whitespace"
        print("GRADER SIM: PASS")
        return 0
    except AssertionError as exc:
        print("GRADER SIM: FAIL:", exc)
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
