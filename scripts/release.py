#!/usr/bin/env python3
"""Build a tested FDE archive or verify its hashes without executing its contents."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import platform
import re
import sys
import unittest
from zipfile import BadZipFile, ZipFile, ZipInfo, ZIP_DEFLATED

from validate import validate

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "fde/RELEASE.json"
MAX_EXPANDED = 64 * 1024 * 1024


def collect_files(root: Path) -> dict[str, bytes]:
    files = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
            continue
        if path.is_symlink():
            raise ValueError(f"Package cannot contain a symlink: {relative}")
        if path.is_file():
            if path.suffix in (".pyc", ".pyo", ".zip", ".tgz") or relative.as_posix() == "RELEASE.json":
                continue
            files[relative.as_posix()] = path.read_bytes()
    return files


def inventory(files: dict[str, bytes]) -> dict:
    return {name: {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            for name, data in sorted(files.items())}


def identity(entries: dict) -> str:
    canonical = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(canonical).hexdigest()


def create_archive(output: Path, files: dict[str, bytes], evidence: dict) -> dict:
    if "SKILL.md" not in files:
        raise ValueError("SKILL.md missing")
    match = re.search(r'^\s+version:\s*"([^"]+)"', files["SKILL.md"].decode("utf-8"), re.M)
    entries = inventory(files)
    manifest = {"schema_version": "fde-release-1", "version": match.group(1) if match else None,
                "build_id": identity(entries), "files": entries, "verification": evidence}
    payload = {"fde/" + name: data for name, data in files.items()}
    payload[MANIFEST] = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
        for name, data in sorted(payload.items()):
            info = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    return manifest


def verify_archive(path: Path) -> dict:
    with ZipFile(path) as archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate archive paths")
        if sum(info.file_size for info in infos) > MAX_EXPANDED:
            raise ValueError("Archive expansion exceeds 64 MB")
        for info in infos:
            name = PurePosixPath(info.filename)
            if (name.is_absolute() or ".." in name.parts or "\\" in info.filename
                    or not info.filename.startswith("fde/") or info.is_dir()
                    or (info.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError("Unsafe archive path or symlink")
        manifest = json.loads(archive.read(MANIFEST))
        if manifest.get("schema_version") != "fde-release-1":
            raise ValueError("Unknown release schema")
        entries = manifest["files"]
        if set(names) != {"fde/" + name for name in entries} | {MANIFEST}:
            raise ValueError("File set differs from manifest")
        for name, entry in entries.items():
            data = archive.read("fde/" + name)
            if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
                raise ValueError(f"Content mismatch: {name}")
        if manifest["build_id"] != identity(entries):
            raise ValueError("Build identity mismatch")
        if "SKILL.md" not in entries:
            raise ValueError("Entrypoint missing")
    return {"valid": True, "build_id": manifest["build_id"], "files": len(entries),
            "limits": "Hashes identify content; they do not authenticate the author or validate agent behavior."}


def build(output: Path, report: Path | None = None) -> dict:
    if sys.version_info < (3, 10):
        raise ValueError("Use Python 3.10+ for the verified build environment")
    output = output.expanduser().absolute()
    if output.is_symlink() or output.exists() or output.resolve().is_relative_to(ROOT):
        raise ValueError("Choose a new ZIP outside the skill")
    if output.suffix.lower() != ".zip":
        raise ValueError("Output must be a ZIP")
    if report is not None and (report.exists() or report.is_symlink() or report.resolve().is_relative_to(ROOT)):
        raise ValueError("Choose a new report outside the skill")
    before = collect_files(ROOT)
    checks = validate(ROOT)
    if not checks["valid"]:
        raise ValueError(json.dumps(checks, ensure_ascii=False))
    log = io.StringIO()
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    if not result.wasSuccessful() or result.skipped:
        raise ValueError(log.getvalue())
    if before != collect_files(ROOT):
        raise ValueError("Skill changed during verification; rebuild")
    evidence = {"tests_run": result.testsRun, "failures": len(result.failures),
                "errors": len(result.errors), "skipped": len(result.skipped),
                "markdown_checked": checks["markdown_checked"],
                "python": platform.python_version(), "platform": platform.system(),
                "agent_evaluation": "not_run", "test_log": log.getvalue()}
    manifest = create_archive(output, before, evidence)
    verified = verify_archive(output)
    if before != collect_files(ROOT):
        raise ValueError("Installed skill changed after packaging; archive is the verified earlier snapshot")
    if report:
        with report.open("x", encoding="utf-8") as handle:
            json.dump(manifest, handle, ensure_ascii=False, indent=2)
    return {"output": str(output), "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            **verified, "tests_run": result.testsRun, "skipped": len(result.skipped),
            "markdown_checked": checks["markdown_checked"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    builder = commands.add_parser("build")
    builder.add_argument("--output", type=Path, required=True)
    builder.add_argument("--report", type=Path)
    verifier = commands.add_parser("verify")
    verifier.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        result = build(args.output, args.report) if args.command == "build" else verify_archive(args.archive)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, BadZipFile) as error:
        print(json.dumps({"valid": False, "error": str(error)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
