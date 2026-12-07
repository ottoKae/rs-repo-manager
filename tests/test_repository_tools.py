"""CLI acceptance tests; pass a disposable run directory with --run-dir."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
import struct
import zipfile


SKILL = Path(__file__).resolve().parents[1]
RUN_DIR = None


class RepositoryToolsTest(unittest.TestCase):
    def setUp(self):
        self.area = RUN_DIR / self._testMethodName
        self.area.mkdir()

    def cli(self, script, *arguments):
        return subprocess.run([sys.executable, str(SKILL / "scripts" / script), *map(str, arguments)],
                              capture_output=True, encoding="utf-8", errors="strict",
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"})

    def snapshot(self, directory):
        return {p.relative_to(directory).as_posix():
                (p.read_bytes() if p.is_file() else None, p.stat().st_mtime_ns)
                for p in directory.rglob("*")}

    def git(self, directory, *arguments):
        return subprocess.run(["git", "-C", str(directory), *arguments], check=True,
                              capture_output=True, encoding="utf-8")

    def test_init_renders_template_and_dry_run_does_not_write(self):
        target = self.area / "遥感分类"
        command = (target, "--name", "forest-type", "--objective", "区分针叶林与阔叶林")
        before = self.snapshot(self.area)
        dry = self.cli("init_repository.py", *command, "--dry-run", "--git-init")
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertEqual(self.snapshot(self.area), before)
        self.assertFalse(target.exists())
        target.mkdir()
        initialized = self.cli("init_repository.py", *command)
        self.assertEqual(initialized.returncode, 0, initialized.stderr)
        self.assertFalse((target / ".git").exists())
        readme = (target / "README.md").read_text(encoding="utf-8")
        self.assertIn("forest-type", readme)
        self.assertIn("区分针叶林与阔叶林", readme)
        source_files = [p for p in (SKILL / "assets" / "repository").rglob("*") if p.is_file()]
        self.assertEqual(len(json.loads(initialized.stdout)["files"]), len(source_files))
        for path in target.rglob("*"):
            if path.is_file():
                content = path.read_bytes()
                self.assertNotIn(b"\r\n", content)
                for token in (b"{{PROJECT_NAME}}", b"{{PROJECT_SLUG}}", b"{{OBJECTIVE}}", b"{{CREATED_AT}}"):
                    self.assertNotIn(token, content)

    def test_init_refuses_nonempty_including_git_directory(self):
        for name in ("ordinary", "git-only"):
            target = self.area / name
            target.mkdir()
            if name == "ordinary":
                (target / "keep.txt").write_text("existing data", encoding="utf-8")
            else:
                (target / ".git").mkdir()
            before = self.snapshot(target)
            result = self.cli("init_repository.py", target, "--name", "example", "--objective", "classify")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("empty directory", result.stderr)
            self.assertEqual(self.snapshot(target), before)
            if name == "git-only":
                self.assertTrue((target / ".git").is_dir())

    def test_pipeline_template_and_evidence_metadata_without_execution(self):
        target = self.area / "pipeline"
        initialized = self.cli("init_repository.py", target, "--name", "native-cube",
                               "--objective", "生产原生数据", "--profile", "pipeline")
        self.assertEqual(initialized.returncode, 0, initialized.stderr)
        self.assertTrue((target / "src/README.md").is_file())
        self.assertFalse((target / "benchmark").exists())
        self.assertFalse((target / "core").exists())
        self.assertIn("产品契约", (target / "data/SCHEMA.md").read_text(encoding="utf-8"))
        # A header-only fixture ensures the audit does not attempt to read pixel values.
        header = b"{'descr': '<f4', 'fortran_order': False, 'shape': (5672, 9, 64), }\n"
        npy = b"\x93NUMPY\x01\x00" + struct.pack("<H", len(header)) + header
        outside = self.area / "features.npz"
        with zipfile.ZipFile(outside, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("features.npy", npy)
        (target / "acceptance.json").write_text(json.dumps({"valid": False, "errors": ["missing years"]}))
        (target / "pyproject.toml").write_text('[project]\nname = "native-cube"\n[project.scripts]\nnative-cube = "cube.cli:main"\n')
        mapping = self.area / "map.json"
        mapping.write_text(json.dumps({
            "profile": "pipeline", "assets": [{"path": str(outside), "inspect": True},
                {"path": "absent.npy", "inspect": True}, {"path": "ssh://host/archive"}],
            "documents": [{"path": "pyproject.toml", "inspect": True, "fields": ["project.scripts"]}],
            "validations": [{"path": "acceptance.json", "inspect": True, "fields": ["valid", "errors", "unknown"]}],
            "entries": [{"name": "must_not_run", "command": "exit 99", "evidence_paths": ["README.md"]}]
        }), encoding="utf-8")
        before = self.snapshot(target)
        result = self.cli("audit_repository.py", target, "--evidence-map", mapping, "--evidence-only")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.snapshot(target), before)
        evidence = json.loads(result.stdout)["evidence"]
        self.assertEqual(json.loads(result.stdout)["inventory_state"], "not_requested")
        self.assertFalse(evidence["checks_executed"])
        array = evidence["assets"][0]["arrays"]["features.npy"]
        self.assertEqual(array["shape"], [5672, 9, 64])
        self.assertFalse(array["values_read"])
        self.assertEqual(evidence["assets"][1]["state"], "path_not_found_on_this_host")
        self.assertEqual(evidence["assets"][2]["state"], "remote_not_accessed")
        self.assertFalse(evidence["validations"][0]["fields"]["valid"])
        self.assertEqual(evidence["validations"][0]["fields"]["unknown"], {"state": "field_absent"})
        self.assertEqual(evidence["entries"][0]["state"], "registered_not_executed")
        if sys.version_info >= (3, 11):
            self.assertEqual(evidence["documents"][0]["fields"]["project.scripts"], {"native-cube": "cube.cli:main"})

    def test_invalid_metadata_and_unknown_repo_are_not_reported_as_verified(self):
        target = self.area / "unknown"
        target.mkdir()
        (target / "bad.npy").write_bytes(b"not an array")
        mapping = self.area / "map.json"
        mapping.write_text(json.dumps({"assets": [{"path": "bad.npy", "inspect": True}]}))
        result = self.cli("audit_repository.py", target, "--evidence-map", mapping)
        self.assertEqual(result.returncode, 0, result.stderr)
        evidence = json.loads(result.stdout)["evidence"]
        self.assertEqual(evidence["assets"][0]["state"], "unreadable_or_invalid_metadata")
        self.assertTrue(evidence["unresolved"])
        result = self.cli("audit_repository.py", target)
        self.assertEqual(json.loads(result.stdout)["evidence"]["profile"], "unknown")

    def test_missing_fields_and_entry_files_reach_unresolved_summary(self):
        target = self.area / "project"
        target.mkdir()
        (target / "metadata.json").write_text('{}')
        mapping = self.area / "map.json"
        mapping.write_text(json.dumps({
            "documents": [{"path": "metadata.json", "inspect": True, "fields": ["shape"]}],
            "entries": [{"name": "replay", "evidence_paths": ["missing.py"]}]
        }))
        result = self.cli("audit_repository.py", target, "--evidence-only", "--evidence-map", mapping)
        self.assertEqual(result.returncode, 0, result.stderr)
        issues = json.loads(result.stdout)["evidence"]["unresolved"]
        self.assertIn({"group": "documents", "path": "metadata.json", "field": "shape", "state": "field_absent"}, issues)
        self.assertIn({"group": "entries", "path": "missing.py", "state": "path_not_found_on_this_host"}, issues)

    def test_invalid_map_reports_field_without_traceback(self):
        target = self.area / "project"
        target.mkdir()
        cases = [({"assets": None}, "assets"), ({"entries": [None]}, "entries[0]"),
                 ({"documents": [{"path": "file.json", "fields": "shape"}]}, "documents[0].fields")]
        for index, (payload, field) in enumerate(cases):
            mapping = self.area / f"map{index}.json"
            mapping.write_text(json.dumps(payload))
            result = self.cli("audit_repository.py", target, "--evidence-only", "--evidence-map", mapping)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(field, result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_bad_array_header_does_not_abort_other_evidence(self):
        target = self.area / "project"
        target.mkdir()
        (target / "good.json").write_text('{"shape": [2, 3]}')
        for index, header in enumerate((b'{}\n', b'not-python\n')):
            (target / f"bad{index}.npy").write_bytes(b"\x93NUMPY\x01\x00" + struct.pack("<H", len(header)) + header)
        mapping = self.area / "map.json"
        mapping.write_text(json.dumps({"assets": [
            {"path": "bad0.npy", "inspect": True}, {"path": "bad1.npy", "inspect": True},
            {"path": "good.json", "inspect": True, "fields": ["shape"]}
        ]}))
        result = self.cli("audit_repository.py", target, "--evidence-only", "--evidence-map", mapping)
        self.assertEqual(result.returncode, 0, result.stderr)
        evidence = json.loads(result.stdout)["evidence"]
        self.assertEqual([a["state"] for a in evidence["assets"][:2]], ["unreadable_or_invalid_metadata"] * 2)
        self.assertEqual(evidence["assets"][2]["fields"]["shape"], [2, 3])
        self.assertEqual(len(evidence["unresolved"]), 2)

    def test_audit_is_read_only_and_report_cannot_overwrite(self):
        target = self.area / "project"
        (target / "data").mkdir(parents=True)
        (target / "data" / "points.csv").write_bytes(b"x,y\n1,2\n")
        (target / "README.md").write_text("Example", encoding="utf-8")
        schemas = ("SCHEMA.md", "data_schema.json", "manifest.json")
        figures = tuple(f"fig2_growth_kinematics_schematic_v2.{ext}" for ext in ("pdf", "png", "svg"))
        for name in (*schemas, *figures):
            (target / name).write_bytes(b"example")
        (target / ".venv").mkdir()
        (target / ".venv" / "ignored.txt").write_text("skip", encoding="utf-8")
        before = self.snapshot(target)
        result = self.cli("audit_repository.py", target)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.snapshot(target), before)
        report = json.loads(result.stdout)
        self.assertEqual(report["file_count"], 8)
        self.assertEqual(report["top_level"]["data"]["bytes"], 8)
        self.assertIn("README.md", report["documentation_and_manifests"])
        for name in schemas:
            self.assertIn(name, report["documentation_and_manifests"])
        for name in figures:
            self.assertNotIn(name, report["documentation_and_manifests"])
        self.assertIn({"path": ".venv", "reason": "environment_cache_or_git"}, report["skipped"])
        missing_parent = self.area / "missing" / "audit.json"
        missing = self.cli("audit_repository.py", target, "--output", missing_parent)
        self.assertNotEqual(missing.returncode, 0)
        self.assertFalse(missing_parent.parent.exists())
        output = self.area / "audit.json"
        written = self.cli("audit_repository.py", target, "--output", output)
        self.assertEqual(written.returncode, 0, written.stderr)
        original = output.read_bytes()
        refused = self.cli("audit_repository.py", target, "--output", output)
        self.assertNotEqual(refused.returncode, 0)
        self.assertEqual(output.read_bytes(), original)
        self.assertEqual(self.snapshot(target), before)

    def test_audit_does_not_follow_directory_link(self):
        target = self.area / "project"
        target.mkdir()
        outside = self.area / "outside"
        outside.mkdir()
        (outside / "dataset.tif").write_bytes(b"outside")
        link = target / "linked-data"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError:
            if os.name != "nt":
                self.skipTest("Symbolic links unavailable")
            junction = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(outside)], capture_output=True)
            if junction.returncode:
                self.skipTest("Symbolic links and junctions unavailable")
        result = self.cli("audit_repository.py", target)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["file_count"], 0)
        self.assertIn({"path": "linked-data", "reason": "link_or_reparse_point"}, report["skipped"])

    @unittest.skipUnless(shutil.which("git"), "Git unavailable")
    def test_git_scope_and_explicit_initialization(self):
        root = self.area / "repository"
        init = self.cli("init_repository.py", root, "--name", "example", "--objective", "classify", "--git-init")
        self.assertEqual(init.returncode, 0, init.stderr)
        self.assertTrue((root / ".git").is_dir())
        nested = root / "nested"
        nested.mkdir()
        (nested / "tracked.txt").write_text("inside", encoding="utf-8")
        (root / "outside.txt").write_text("outside", encoding="utf-8")
        self.git(root, "add", "nested/tracked.txt", "outside.txt")
        self.git(root, "remote", "add", "origin", "https://example.invalid/project.git")
        before = self.snapshot(root)
        result = self.cli("audit_repository.py", nested)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.snapshot(root), before)
        report = json.loads(result.stdout)["git"]
        self.assertFalse(report["independently_versioned"])
        self.assertEqual(report["scope"], "subdirectory_of_ancestor_repository")
        self.assertEqual(report["tracked_count"], 1)
        self.assertEqual(report["dirty"]["total"], 1)
        self.assertEqual(report["dirty"]["staged"], 1)
        self.assertEqual(report["remote_names"], ["origin"])
        self.assertNotIn("https://", result.stdout)
        own = self.cli("audit_repository.py", root)
        self.assertEqual(own.returncode, 0, own.stderr)
        self.assertTrue(json.loads(own.stdout)["git"]["independently_versioned"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    args, remaining = parser.parse_known_args()
    RUN_DIR = args.run_dir.absolute()
    RUN_DIR.mkdir(parents=True, exist_ok=False)
    unittest.main(argv=[sys.argv[0], *remaining])
