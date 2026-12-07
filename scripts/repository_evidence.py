"""Bounded metadata reads; never import project code or execute registered commands."""

import ast
import json
from pathlib import Path
import stat
import struct
import zipfile


LIMIT = 1024 * 1024


def evidence_report(target, profile, mapping_path=None):
    bundled = Path(__file__).resolve().parents[1] / "references" / "project-adapters.json"
    mapping = json.loads((mapping_path or bundled).read_text(encoding="utf-8"))
    if not isinstance(mapping, dict):
        raise ValueError("Evidence map must be a JSON object")
    if mapping_path:
        adapter = mapping
        origin = str(mapping_path.absolute())
    else:
        # A familiar basename alone does not establish the identity of a repository.
        adapter = mapping.get("projects", {}).get(target.name, {})
        if not all((target / marker).is_file() for marker in adapter.get("markers", [])):
            adapter = {}
        origin = str(bundled)
    validate_adapter(adapter)
    selected = adapter.get("profile", "unknown") if profile == "auto" else profile
    report = {"profile": selected, "adapter": origin if adapter else None,
              "scope": "metadata_and_registered_evidence_only", "checks_executed": False,
              "documents": [], "assets": [], "entries": [], "validations": [],
              "unresolved": [], "scientific_validity": "not_assessed"}
    for group in ("documents", "assets", "validations"):
        for declaration in adapter.get(group, []):
            item = dict(declaration)
            item.update(inspect_reference(target, declaration))
            if group == "validations":
                item["verification_scope"] = "historical_receipt_not_reexecuted"
            report[group].append(item)
            report["unresolved"].extend(reference_issues(item, group))
    for declaration in adapter.get("entries", []):
        entry = dict(declaration)
        entry["state"] = "registered_not_executed"
        entry["evidence"] = [inspect_reference(target, {"path": p})
                             for p in declaration.get("evidence_paths", [])]
        for item in entry["evidence"]:
            report["unresolved"].extend(reference_issues(item, "entries"))
        report["entries"].append(entry)
    if not adapter:
        report["unresolved"].append({"state": "no_adapter", "action": "read README/AGENTS and supply --evidence-map"})
    return report


def validate_adapter(adapter):
    if not isinstance(adapter, dict):
        raise ValueError("Evidence adapter must be a JSON object")
    for group in ("documents", "assets", "validations", "entries"):
        declarations = adapter.get(group, [])
        if not isinstance(declarations, list):
            raise ValueError(f"{group} must be a list")
        for index, item in enumerate(declarations):
            label = f"{group}[{index}]"
            if not isinstance(item, dict):
                raise ValueError(f"{label} must be an object")
            if group != "entries" and not isinstance(item.get("path"), str):
                raise ValueError(f"{label}.path must be a string")
            for key in ("fields", "evidence_paths"):
                if key in item and (not isinstance(item[key], list)
                                    or not all(isinstance(value, str) for value in item[key])):
                    raise ValueError(f"{label}.{key} must be a list of strings")


def reference_issues(item, group):
    issues = []
    if item["state"] not in {"metadata_read", "file_present", "directory_present_unread"}:
        issues.append({"group": group, "path": item["path"], "state": item["state"]})
    for field, value in item.get("fields", {}).items():
        if isinstance(value, dict) and value.get("state") == "field_absent":
            issues.append({"group": group, "path": item["path"], "field": field, "state": "field_absent"})
    return issues


def inspect_reference(target, declaration):
    raw = declaration["path"]
    result = {"path": raw}
    if "://" in raw:
        return {**result, "state": "remote_not_accessed"}
    path = Path(raw)
    if not path.is_absolute():
        path = target / path
    result["resolved_path"] = str(path.absolute())
    try:
        # Explicit declarations may name external files, but links are reported, not traversed.
        for part in (path, *path.parents):
            if part.is_symlink() or (part.exists() and getattr(part.lstat(), "st_file_attributes", 0)
                                     & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                return {**result, "state": "link_not_followed"}
        metadata = path.stat()
        if path.is_dir():
            return {**result, "state": "directory_present_unread"}
        result.update(state="file_present", bytes=metadata.st_size)
        if not declaration.get("inspect", False):
            return result
        if path.suffix.lower() == ".npy":
            with path.open("rb") as stream:
                result["arrays"] = {path.name: npy_header(stream)}
        elif path.suffix.lower() == ".npz":
            with zipfile.ZipFile(path) as archive:
                arrays = [name for name in archive.namelist() if name.endswith(".npy")]
                result["array_count"] = len(arrays)
                result["arrays"] = {}
                for name in arrays[:32]:
                    with archive.open(name) as stream:
                        result["arrays"][name] = npy_header(stream)
                result["truncated"] = len(arrays) > 32
        elif path.suffix.lower() in {".json", ".toml"}:
            if metadata.st_size > LIMIT:
                return {**result, "state": "metadata_too_large"}
            if path.suffix.lower() == ".toml":
                try:
                    import tomllib
                except ImportError:
                    return {**result, "state": "toml_reader_requires_python_3_11"}
                payload = tomllib.loads(path.read_text(encoding="utf-8-sig"))
            else:
                payload = json.loads(path.read_text(encoding="utf-8-sig"))
            result["fields"] = {}
            for selector in declaration.get("fields", []):
                value = payload
                try:
                    for key in selector.split("."):
                        value = value[int(key)] if isinstance(value, list) else value[key]
                    # Large nested records stay in their authoritative source.
                    encoded = json.dumps(value, ensure_ascii=False)
                    result["fields"][selector] = value if len(encoded) <= 2000 else {"state": "value_too_large"}
                except (KeyError, IndexError, TypeError, ValueError):
                    result["fields"][selector] = {"state": "field_absent"}
        else:
            return {**result, "state": "present_reader_not_configured"}
        result["state"] = "metadata_read"
    except FileNotFoundError:
        result["state"] = "path_not_found_on_this_host"
    except (OSError, ValueError, EOFError, zipfile.BadZipFile, struct.error) as error:
        result.update(state="unreadable_or_invalid_metadata", error=str(error))
    return result


def npy_header(stream):
    if stream.read(6) != b"\x93NUMPY":
        raise ValueError("Invalid NPY magic")
    version = stream.read(2)
    if version not in (b"\x01\x00", b"\x02\x00", b"\x03\x00"):
        raise ValueError("Unsupported NPY format version")
    size_format = "<H" if version[0] == 1 else "<I"
    length = struct.unpack(size_format, stream.read(struct.calcsize(size_format)))[0]
    if length > LIMIT:
        raise ValueError("NPY header exceeds metadata read limit")
    try:
        header = ast.literal_eval(stream.read(length).decode("utf-8" if version[0] == 3 else "latin1"))
    except SyntaxError as error:
        raise ValueError("Invalid NPY header syntax") from error
    if not isinstance(header, dict) or not {"shape", "descr", "fortran_order"} <= header.keys():
        raise ValueError("NPY header must contain shape, descr and fortran_order")
    return {"shape": header["shape"], "dtype": header["descr"],
            "fortran_order": header["fortran_order"], "values_read": False}
