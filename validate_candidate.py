"""Non-destructive preflight for the File Rescue working candidate.
Run using Blender in background mode. This file is outside the extension ZIP.
"""
from pathlib import Path
import ast
import json
import runpy
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "current_version"


def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print("PASS:", message, flush=True)


def main():
    manifest = tomllib.loads((SOURCE / "blender_manifest.toml").read_text(encoding="utf-8"))
    version = manifest["version"]
    expected = {"__init__.py", "core.py", "operators.py", "properties.py", "ui.py", "scan_worker.py"}
    files = sorted(SOURCE.glob("*.py"))
    check(expected.issubset({p.name for p in files}), "All expected source modules exist")
    for path in files:
        source = path.read_text(encoding="utf-8")
        compile(source, str(path), "exec")
        tree = ast.parse(source, filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    check_import(alias.name, path)
            elif isinstance(node, ast.ImportFrom):
                check_import(node.module or "", path)
        print("PASS: syntax and prohibited-import check:", path.name, flush=True)
    check(manifest["tags"] == ["System"], "Only System tag declared")
    check(manifest["platforms"] == ["windows-x64"], "Windows x64 only")
    check(manifest["website"] == "https://github.com/cinaedvsstudios/cinaedvs-blender/issues/new/choose", "Expected support URL")
    init = ast.parse((SOURCE / "__init__.py").read_text(encoding="utf-8"))
    info = next(ast.literal_eval(n.value) for n in init.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "bl_info" for t in n.targets))
    check(".".join(map(str, info["version"])) == version, "Source and manifest versions agree")
    worker = runpy.run_path(str(SOURCE / "scan_worker.py"))
    with tempfile.TemporaryDirectory(prefix="cfr_preflight_") as folder:
        root = Path(folder)
        files_root = root / "files"
        files_root.mkdir()
        (files_root / "exact.png").touch()
        (files_root / "duplicate.png").touch()
        sub = files_root / "sub"
        sub.mkdir()
        (sub / "duplicate.png").touch()
        deep = files_root
        for i in range(1, 8):
            deep = deep / ("level_" + str(i))
            deep.mkdir()
            if i == 6:
                (deep / "sixth.png").touch()
            if i == 7:
                (deep / "seventh.png").touch()
        status = root / "status.json"
        result = root / "result.json"
        cancel = root / "cancel"
        def scan(mode, request):
            if result.exists():
                result.unlink()
            reporter = worker["Reporter"](str(status), str(result))
            worker["_scan_" + mode](request, reporter, str(cancel))
            return json.loads(result.read_text(encoding="utf-8"))
        request = {
            "root": str(files_root), "max_depth": 6, "max_files": 100000,
            "targets": [{"ref_key": name, "filename": name + ".png"} for name in ("exact", "duplicate", "sixth", "seventh")],
            "fuzzy_min_score": 0.99,
        }
        response = scan("folder", request)
        check(response["kind"] == "DONE", "Folder scanner completes")
        data = response["payload"]["results"]
        check(len(data["exact"]["candidates"]) == 1 and data["exact"]["match_type"] == "EXACT", "Unique exact match")
        check(len(data["duplicate"]["candidates"]) == 2, "Duplicate exact matches retained")
        check(data["sixth"]["match_type"] == "EXACT" and not data["seventh"]["candidates"], "Six-level scan boundary")
        check(response["payload"]["ignored_deep"] == 1, "Deeper folder count")
        response = scan("folder", {**request, "max_files": 1})
        check(response["kind"] == "FILE_LIMIT", "File limit enforced")
        response = scan("drive", {"root": str(files_root), "target_name": "duplicate.png", "fuzzy_min_score": 0.99})
        check(response["kind"] == "DRIVE_DONE" and len(response["payload"]["results"]) == 2, "Drive scanner matches duplicate paths")
        response = scan("folder", {**request, "max_depth": 0, "max_fuzzy_candidates": 1})
        check(not response["payload"]["results"]["sixth"]["candidates"], "Custom depth zero")
        response = scan("folder", {**request, "max_fuzzy_candidates": 1})
        check(len(response["payload"]["results"]["duplicate"]["candidates"]) == 2, "Minimum candidate limit protects duplicate exact matches")
        response = scan("drive", {"root": str(files_root), "target_name": "duplicate.png", "fuzzy_min_score": 0.99, "max_drive_results": 1})
        check(len(response["payload"]["results"]) == 1, "Custom drive result limit")
        cancel.touch()
        check(scan("folder", request)["kind"] == "CANCELLED", "Folder cancellation")
        check(scan("drive", {"root": str(files_root), "target_name": "exact.png"})["kind"] == "DRIVE_CANCELLED", "Drive cancellation")
    print("PREFLIGHT PASSED for", version, flush=True)
    print("Still required: native Blender UI, worker lifecycle, cancellation race, relinking/save regression tests.", flush=True)


def check_import(name, path):
    if name.split(".")[0] in {"threading", "queue"}:
        raise AssertionError(f"Prohibited import: {name} in {path.name}")


if __name__ == "__main__":
    main()
