#!/usr/bin/env python3
"""Check a staged release tree against the reviewed regular-file allowlist."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

DEFAULT = Path(__file__).resolve().parents[1] / "assets.json"
FIELDS = {"path", "category", "origin", "license", "evidence", "attribution",
          "use", "decision", "sha256"}
CATEGORIES = {"code", "image", "font", "sound", "trademark", "documentation"}


def load_manifest(path):
    doc = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or set(doc) != {"schema", "files"} or doc["schema"] != 1:
        raise ValueError("expected assets manifest schema 1")
    if not isinstance(doc["files"], list):
        raise ValueError("files must be a list")
    approved = {}
    for i, row in enumerate(doc["files"]):
        if not isinstance(row, dict) or set(row) != FIELDS or not all(
            isinstance(v, str) and v.strip() for v in row.values()
        ):
            raise ValueError(f"missing or invalid metadata at files[{i}]")
        name = row["path"]
        p = PurePosixPath(name)
        if (p.is_absolute() or str(p) != name or not p.parts or ".." in p.parts
                or name in approved or "\\" in name):
            raise ValueError(f"invalid or duplicate path: {name}")
        if row["decision"] != "approved" or row["category"] not in CATEGORIES:
            raise ValueError(f"unapproved file or unknown category: {name}")
        if not re.fullmatch("[a-f0-9]{64}", row["sha256"]):
            raise ValueError(f"invalid SHA-256: {name}")
        approved[name] = row["sha256"]
    return approved


def walk(directory):
    for p in directory.iterdir():
        if p.is_symlink():
            raise ValueError(f"symlink: {p}")
        if p.is_dir():
            yield from walk(p)
        elif p.is_file():
            yield p
        else:
            raise ValueError(f"special file: {p}")


def check(stage, manifest):
    if stage.is_symlink() or not stage.is_dir():
        raise ValueError("stage must be an existing directory, not a symlink")
    approved = load_manifest(manifest)
    for p in walk(stage):
        name = p.relative_to(stage).as_posix()
        if name not in approved:
            raise ValueError(f"unlisted file: {name}")
        with p.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != approved.pop(name):
            raise ValueError(f"hash mismatch: {name}")
    if approved:
        raise ValueError(f"missing file: {min(approved)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("--manifest", type=Path, default=DEFAULT)
    args = parser.parse_args()
    try:
        check(args.stage, args.manifest)
    except (OSError, ValueError, RecursionError) as error:
        sys.exit(f"FAIL: {error}")
    print("OK: staged files match the manifest")
