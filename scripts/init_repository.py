#!/usr/bin/env python3
"""Render the bundled repository template into a new or empty directory."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("--name", required=True, help="Lowercase, hyphen-separated project name")
    parser.add_argument("--objective", required=True)
    parser.add_argument("--profile", choices=("algorithm", "pipeline"), default="algorithm")
    parser.add_argument("--dry-run", action="store_true", help="Print the plan without writing files")
    parser.add_argument("--git-init", action="store_true", help="Also initialize a local Git repository")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.name):
        parser.error("--name must contain lowercase letters/numbers separated by single hyphens")
    if not args.objective.strip():
        parser.error("--objective must not be empty")

    try:
        target = args.target.absolute()
        if target.exists() and (not target.is_dir() or any(target.iterdir())):
            raise ValueError(f"Target must be nonexistent or an empty directory: {target}")
        template = Path(__file__).resolve().parents[1] / "assets" / "repository"
        replacements = {
            "{{PROJECT_NAME}}": args.name,
            "{{PROJECT_SLUG}}": args.name,
            "{{OBJECTIVE}}": args.objective,
            "{{CREATED_AT}}": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        files = {}
        for source in sorted(template.rglob("*")):
            if source.is_file():
                content = source.read_text(encoding="utf-8")
                for token, value in replacements.items():
                    content = content.replace(token, value)
                files[source.relative_to(template)] = content
        if args.profile == "pipeline":
            for relative in list(files):
                if relative.parts[0] in {"core", "sampling", "benchmark", "ablation"}:
                    del files[relative]
            overlay = template.parent / "pipeline"
            for source in sorted(overlay.rglob("*")):
                if source.is_file():
                    content = source.read_text(encoding="utf-8")
                    for token, value in replacements.items():
                        content = content.replace(token, value)
                    files[source.relative_to(overlay)] = content
        if not files:
            raise ValueError(f"No repository template files found: {template}")
        plan = {"target": str(target), "profile": args.profile, "files": [p.as_posix() for p in files],
                "git_init": args.git_init, "dry_run": args.dry_run}
        if not args.dry_run:
            target.mkdir(parents=True, exist_ok=True)
            for relative, content in files.items():
                destination = target / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.open("x", encoding="utf-8", newline="\n") as stream:
                    stream.write(content)
            if args.git_init:
                result = subprocess.run(["git", "init", str(target)], capture_output=True,
                                        encoding="utf-8", errors="replace")
                if result.returncode:
                    raise ValueError(f"Templates created, but git init failed: {result.stderr.strip()}")
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError) as error:
        print(f"Initialization failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
