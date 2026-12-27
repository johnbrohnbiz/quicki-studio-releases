"""Keeps README.md in step with the latest release: its version, and whether there is a Mac file.

Reads TAG (the release's tag) and ASSETS (its file names, one per line) from the environment.
Both are treated as untrusted: only studio-vX.Y.Z is accepted, and file names never reach the page.
"""
import os
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
README = HERE.parent.parent / "README.md"


def put(text, name, value):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
        sys.exit(f"README.md: the markers of '{name}' are missing or repeated")
    head, rest = text.split(start)
    return head + start + value + end + rest.split(end)[1]


tag = re.fullmatch(r"studio-v([0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6})", os.environ.get("TAG", ""))
if not tag:
    sys.exit("The latest release's tag is not studio-vX.Y.Z: README.md is left as it is")
mac = any(name.strip().lower().endswith(".dmg") for name in os.environ.get("ASSETS", "").splitlines())

old = README.read_text(encoding="utf-8")
new = put(old, "version", tag[1])
for block in ("platforms", "mac"):
    part = HERE / f"{block}-{'ready' if mac else 'soon'}.md"
    new = put(new, block, "\n" + part.read_text(encoding="utf-8").strip() + "\n")
if new != old:
    README.write_text(new, encoding="utf-8", newline="\n")
print(f"version {tag[1]}, Mac file: {'yes' if mac else 'no'}, README.md {'updated' if new != old else 'unchanged'}")
