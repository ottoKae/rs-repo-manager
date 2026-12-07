#!/usr/bin/env python3
"""Inventory a repository without reading dataset contents or following links."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

from repository_evidence import evidence_report


SKIP_DIRS = {".git", ".venv", "venv", "env", "__pycache__", ".pytest_cache",
             ".mypy_cache", ".ruff_cache", ".ipynb_checkpoints", ".tox", "node_modules"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("--output", type=Path, help="Write a new JSON report; its parent must exist")
    parser.add_argument("--profile", choices=("auto", "algorithm", "pipeline"), default="auto")
    parser.add_argument("--evidence-map", type=Path, help="JSON pointers to existing documents, assets and entries")
    parser.add_argument("--evidence-only", action="store_true", help="Read registered evidence without recursive inventory or Git status")
    args = parser.parse_args()
    try:
        target = args.target.absolute()
        target_stat = target.lstat()
        if is_link(target_stat) or not stat.S_ISDIR(target_stat.st_mode):
            raise ValueError("Target must be a directory, not a symbolic link or junction")
        if args.output and args.output.exists():
            raise ValueError(f"Report already exists: {args.output}")
        if args.evidence_only:
            report = {"target": str(target), "inventory_state": "not_requested", "git": {"state": "not_requested"}}
        else:
            report = inventory(target)
            report["git"] = git_summary(target, report["skipped"])
        report["evidence"] = evidence_report(target, args.profile, args.evidence_map)
        rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(rendered)
        print(rendered, end="")
        return 0
    except (OSError, ValueError) as error:
        print(f"Audit failed: {error}", file=sys.stderr)
        return 1


def is_link(metadata):
    # Junctions are reparse points even when pathlib.is_symlink() returns False.
    return stat.S_ISLNK(metadata.st_mode) or bool(
        getattr(metadata, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def inventory(target):
    groups, skipped, errors, manifests = {}, [], [], []
    pending = [target]
    while pending:
        directory = pending.pop()
        try:
            with os.scandir(directory) as entries:
                children = sorted(entries, key=lambda entry: entry.name)
        except OSError as error:
            errors.append({"path": directory.relative_to(target).as_posix(), "error": str(error)})
            continue
        for entry in children:
            path = Path(entry.path)
            relative = path.relative_to(target)
            name = relative.as_posix()
            try:
                metadata = entry.stat(follow_symlinks=False)
                if is_link(metadata):
                    skipped.append({"path": name, "reason": "link_or_reparse_point"})
                elif stat.S_ISDIR(metadata.st_mode):
                    if entry.name in SKIP_DIRS:
                        skipped.append({"path": name, "reason": "environment_cache_or_git"})
                    else:
                        pending.append(path)
                elif stat.S_ISREG(metadata.st_mode):
                    group = relative.parts[0] if len(relative.parts) > 1 else "<root>"
                    summary = groups.setdefault(group, {"file_count": 0, "bytes": 0, "extensions": Counter()})
                    summary["file_count"] += 1
                    summary["bytes"] += metadata.st_size
                    summary["extensions"][path.suffix.lower() or "<none>"] += 1
                    lower = entry.name.lower()
                    if (lower.startswith(("readme", "requirements", "environment"))
                            or re.search(r"(?:^|[_.-])(?:schema|manifest)(?:[_.-]|$)", lower)
                            or lower in {"pyproject.toml", "setup.cfg", "setup.py", "dvc.yaml"}):
                        manifests.append(name)
            except OSError as error:
                errors.append({"path": name, "error": str(error)})
    return {"target": str(target), "file_count": sum(g["file_count"] for g in groups.values()),
            "bytes": sum(g["bytes"] for g in groups.values()), "top_level": dict(sorted(groups.items())),
            "documentation_and_manifests": sorted(manifests), "skipped": sorted(skipped, key=lambda x: x["path"]),
            "errors": errors, "complete": not errors}


def git_summary(target, skipped):
    def git(*arguments):
        # Prevent status from refreshing the index on disk during a read-only audit.
        return subprocess.run(["git", "--no-optional-locks", "-C", str(target), *arguments],
                              capture_output=True, encoding="utf-8", errors="replace")

    try:
        root_result = git("rev-parse", "--show-toplevel")
    except OSError as error:
        return {"available": False, "error": str(error)}
    if root_result.returncode:
        return {"available": True, "repository_root": None, "diagnostic": root_result.stderr.strip()}
    root = Path(root_result.stdout.strip()).resolve()
    independent = root == target.resolve()
    result = {"available": True, "repository_root": str(root),
              "independently_versioned": independent,
              "scope": "repository" if independent else "subdirectory_of_ancestor_repository",
              "errors": []}
    tracked = git("ls-files", "-z", "--", ".")
    status_excludes = [entry["path"] for entry in skipped]
    scope = ["."] + [f":(exclude,literal){path}" for path in status_excludes]
    status = git("status", "--porcelain=v1", "-z", "--untracked-files=normal", "--", *scope)
    remotes = git("remote")
    for label, response in (("tracked", tracked), ("status", status), ("remotes", remotes)):
        if response.returncode:
            result["errors"].append({"operation": label, "error": response.stderr.strip()})
    if not tracked.returncode:
        result["tracked_count"] = len({p for p in tracked.stdout.split("\0") if p})
    if not remotes.returncode:
        result["remote_names"] = remotes.stdout.splitlines()
    if not status.returncode:
        records = iter(status.stdout.split("\0"))
        dirty = {"total": 0, "staged": 0, "unstaged": 0, "untracked": 0}
        sample = []
        for record in records:
            if not record:
                continue
            code, name = record[:2], record[3:]
            entry = {"code": code, "path": name}
            if "R" in code or "C" in code:
                entry["original_path"] = next(records)
            dirty["total"] += 1
            dirty["untracked"] += code == "??"
            dirty["staged"] += code[0] not in " ?"
            dirty["unstaged"] += code[1] not in " ?"
            if len(sample) < 100:
                sample.append(entry)
        result.update(dirty=dirty, status_sample=sample, status_excludes=status_excludes,
                      status_sample_truncated=dirty["total"] > len(sample))
    return result


if __name__ == "__main__":
    sys.exit(main())
