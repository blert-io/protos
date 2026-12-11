#!/usr/bin/env python3
# Sorts the entries of recording_config.json by ID.
#
# Usage:
#   tools/sort-recording-config.py           sort the file in place
#   tools/sort-recording-config.py --check   fail if the file is not sorted
#   ... | tools/sort-recording-config.py --check -   check a config read from stdin

import argparse
import difflib
import json
import sys
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "recording_config.json"


def sort_scope(scope):
    for key in ("projectiles", "varbits", "varps"):
        if key in scope:
            scope[key].sort()

    for obj in scope.get("objects", []):
        obj["ids"].sort()
    if "objects" in scope:
        scope["objects"].sort(key=lambda o: (o["type"], o["ids"]))

    for npc in scope.get("npcDefinitions", []):
        npc["ids"].sort()
    if "npcDefinitions" in scope:
        scope["npcDefinitions"].sort(key=lambda n: n["ids"])

    if "spotAnims" in scope:
        scope["spotAnims"].sort(key=lambda s: s["id"])


def sort_config(config):
    sort_scope(config.get("global", {}))
    for challenge in config.get("challenges", []):
        sort_scope(challenge.get("scope", {}))
    config.get("challenges", []).sort(key=lambda c: c["challenge"])


def serialize(config):
    return json.dumps(config, indent=2, ensure_ascii=False) + "\n"


def main():
    p = argparse.ArgumentParser(
        description="Sort recording config entries by ID.")
    p.add_argument("path", nargs="?", type=Path, default=DEFAULT_PATH,
                   help="config file, or - to read stdin with --check "
                        "(default: recording_config.json)")
    p.add_argument("--check", action="store_true",
                   help="exit nonzero instead of writing if the file is unsorted")
    args = p.parse_args()

    from_stdin = str(args.path) == "-"
    if from_stdin and not args.check:
        p.error("reading from stdin requires --check")

    name = "recording_config.json" if from_stdin else args.path
    original = (sys.stdin.buffer.read().decode("utf-8") if from_stdin
                else args.path.read_text(encoding="utf-8"))
    config = json.loads(original)
    sort_config(config)
    formatted = serialize(config)

    if formatted == original:
        return 0

    if args.check:
        sys.stdout.writelines(difflib.unified_diff(
            original.splitlines(keepends=True), formatted.splitlines(keepends=True),
            fromfile=f"{name} (current)", tofile=f"{name} (sorted)"))
        print(f"{name} is not sorted or not formatted. "
              "Run tools/sort-recording-config.py to fix it.", file=sys.stderr)
        return 1

    args.path.write_text(formatted, encoding="utf-8")
    print(f"Sorted {args.path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
