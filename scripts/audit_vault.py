#!/usr/bin/env python3
"""Audit notes and an optional separate source directory without changing either."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from build_vault_index import LINK_RE, frontmatter, note_links
from json_output import write_json

TECHNICAL = {
    "index.md", "memory.md", "about-me.md", "vault-map.md", "skill-map.md",
    "global-instructions.md", "writing-rules.md", "AGENTS.md", "SKILL.md",
}
DERIVED = {"vault-index.json", "vault_index.json", ".ds_store", "thumbs.db"}


def inventory(root: Path, exclude: Path | None = None):
    paths, omitted, errors = [], [], []
    def onerror(error):
        errors.append({"path": str(error.filename), "error": str(error)})
    for current, dirs, names in os.walk(root, followlinks=False, onerror=onerror):
        for name in list(dirs):
            path = Path(current) / name
            reason = ("symlink_not_followed" if path.is_symlink() else
                      "hidden" if name.startswith(".") else
                      "vault_directory" if path == exclude else None)
            if reason:
                dirs.remove(name)
                omitted.append({"path": path.relative_to(root).as_posix(), "reason": reason})
        for name in names:
            path = Path(current) / name
            if path.is_symlink() or name.startswith("."):
                omitted.append({"path": path.relative_to(root).as_posix(),
                                "reason": "symlink_not_followed" if path.is_symlink() else "hidden"})
                continue
            if path.is_file():
                paths.append(path)
    return sorted(paths), omitted, errors


def local_source(raw: object, note: Path) -> Path | None:
    if not isinstance(raw, str) or not raw.strip():
        return None
    value = raw.strip()
    windows_path = len(value) > 2 and value[1] == ":" and value[2] in "\\/"
    if windows_path and os.name != "nt":
        return None
    if not windows_path and urlsplit(value).scheme:
        return None
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = note.parent / path
    # Normalize spelling only. Do not follow a source or open it through a link.
    return Path(os.path.abspath(path))


def audit(root: Path, source_root: Path | None = None, source_alias: Path | None = None):
    def source_path(raw, note):
        canonical = local_source(raw, note)
        # Normalize only the explicitly authorized root alias, not child symlinks.
        if (canonical is not None and source_root is not None and source_alias is not None
                and canonical.is_relative_to(source_alias)):
            return source_root / canonical.relative_to(source_alias)
        return canonical

    vault_files, vault_omissions, errors = inventory(root)
    note_paths = [path for path in vault_files if path.suffix == ".md"]
    metadata, by_source = {}, {}
    underscore, missing_frontmatter, missing_source = [], [], []
    links, wikilinks = 0, 0
    for path in note_paths:
        relative = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            errors.append({"path": str(path), "error": str(error)})
            continue
        try:
            meta = frontmatter(text)
        except ValueError as error:
            errors.append({"path": str(path), "error": str(error)})
            continue
        metadata[path] = meta
        if "_" in path.name and path.name not in TECHNICAL:
            underscore.append(relative)
        if not text.startswith("---\n"):
            missing_frontmatter.append(relative)
        if meta.get("type") in ("source", "sidecar") and not meta.get("source"):
            missing_source.append(relative)
        links += len(note_links(text))
        wikilinks += len(LINK_RE.findall(text))
        canonical = source_path(meta.get("source"), path)
        if canonical is not None:
            by_source.setdefault(canonical, []).append(path)

    actual_root = source_root or root
    if source_root is None or source_root == root:
        candidates, source_omissions = vault_files, vault_omissions
    else:
        candidates, source_omissions, source_errors = inventory(source_root, exclude=root)
        errors.extend(source_errors)
    original_paths = [path for path in candidates
                      if path.name.lower() not in DERIVED
                      and (source_root is not None and source_root != root or path.suffix.lower() != ".md")]
    missing, stale, matched = [], [], []
    for original in original_paths:
        relative = original.relative_to(actual_root).as_posix()
        cards = by_source.get(original, [])
        # Compatibility for an old Vault where a card lives beside its source.
        if not cards and actual_root == root:
            adjacent = (original.with_suffix(".md"), original.with_name(original.name + ".sidecar.md"))
            cards = [path for path in adjacent if metadata.get(path, {}).get("type") == "sidecar"]
        if not cards:
            missing.append(relative)
            continue
        matched.append({"source": relative, "notes": [path.relative_to(root).as_posix() for path in cards]})
        try:
            if all(path.stat().st_mtime_ns < original.stat().st_mtime_ns for path in cards):
                stale.append(relative)
        except OSError as error:
            errors.append({"path": str(original), "error": str(error)})

    unverified = []
    known = set(original_paths)
    for note, meta in metadata.items():
        raw = meta.get("source")
        if not raw:
            continue
        canonical = source_path(raw, note)
        if canonical not in known:
            reason = "remote_or_foreign_path_not_checked" if canonical is None else "not_in_source_inventory"
            unverified.append({"note": note.relative_to(root).as_posix(), "source": raw, "reason": reason})
    return {
        "vault": str(root), "source_root": str(actual_root),
        "coverage_scope": "Visible regular files in source_root; symlinks and hidden entries excluded.",
        "markdown_notes": len(metadata), "links": links, "wikilinks": wikilinks,
        "human_names_with_underscore": underscore,
        "notes_without_frontmatter": missing_frontmatter,
        "source_notes_without_source": missing_source,
        "original_files": len(original_paths), "matched_sources": matched,
        "missing_sidecars": missing, "stale_sidecars": stale,
        "unverified_sources": unverified,
        "vault_omissions": vault_omissions, "source_omissions": source_omissions,
        "errors": errors,
        "interpretation": "Structural signals only. Modification times do not prove semantic freshness; targets and content were not verified.",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("vault", type=Path)
    parser.add_argument("--sources", type=Path, help="Explicit authorized directory containing separate originals")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--replace", action="store_true", help="Substitui somente relatório JSON derivado autorizado")
    args = parser.parse_args()
    root = args.vault.expanduser().resolve()
    source_root = args.sources.expanduser().resolve() if args.sources is not None else None
    if not root.is_dir() or source_root is not None and not source_root.is_dir():
        print(json.dumps({"status": "error", "error": "Vault and sources must be existing directories."}))
        return 2
    source_alias = Path(os.path.abspath(args.sources.expanduser())) if args.sources is not None else None
    report = audit(root, source_root, source_alias)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        try:
            if args.output.exists() and not args.output.is_symlink():
                previous = json.loads(args.output.read_text(encoding='utf-8'))
                if not isinstance(previous, dict) or 'coverage_scope' not in previous or 'matched_sources' not in previous:
                    raise ValueError('Saída existente não é um relatório FDE derivado')
            write_json(args.output, report, replace=args.replace)
        except (OSError, ValueError) as error:
            print(json.dumps({"status": "error", "error": str(error)}, ensure_ascii=False))
            return 2
    print(rendered)
    return 2 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
