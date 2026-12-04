"""Run the ```bash blocks of one Markdown section, each in a fresh `bash -e` (like separate Claude Code calls).

    python3 run_md.py DOC.md "## Section heading prefix" [--replace OLD NEW]
"""
import subprocess
import sys

doc, heading = sys.argv[1], sys.argv[2]
rep = sys.argv[sys.argv.index("--replace") + 1:] if "--replace" in sys.argv else []
text = open(doc, encoding="utf-8").read()
start = next(i for i, l in enumerate(text.splitlines()) if l.startswith(heading))
lines = text.splitlines()[start + 1:]
section = []
for l in lines:
    if l.startswith("## "):
        break
    section.append(l)
blocks, cur = [], None
for l in section:
    if l.strip() == "```bash":
        cur = []
    elif l.strip() == "```" and cur is not None:
        blocks.append("\n".join(cur))
        cur = None
    elif cur is not None:
        cur.append(l)
if not blocks:
    sys.exit(f"no bash blocks under {heading!r}")
for b in blocks:
    if rep:
        b = b.replace(rep[0], rep[1])
    print(f"::group::{heading}\n{b}\n::endgroup::", flush=True)
    subprocess.run(["bash", "-e", "-c", b], check=True)
