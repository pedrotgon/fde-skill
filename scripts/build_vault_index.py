#!/usr/bin/env python3
"""Build a transparent, rebuildable JSON index for a Markdown vault."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from json_output import write_json

LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
MARKDOWN_LINK_RE = re.compile(r"\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))(?:\s+\"[^\"]*\")?\s*\)")


def frontmatter(text: str) -> dict[str, object]:
    text = text.lstrip('\ufeff').replace('\r\n', '\n')
    if not text.startswith("---\n"):
        return {}
    closing = re.search(r'^---\s*$', text[4:], re.M)
    if closing is None:
        raise ValueError('Frontmatter não foi fechado')
    try:
        import yaml
    except ImportError as error:
        raise ValueError('YAML requer PyYAML; use leitor nativo ou setup.py vault no ambiente isolado') from error

    class UniqueLoader(yaml.SafeLoader):
        pass

    def mapping(loader, node):
        result = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node)
            if not isinstance(key, str) or key in result:
                raise ValueError('Chave YAML inválida ou repetida')
            result[key] = loader.construct_object(value_node)
        return result

    UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    try:
        result = yaml.load(text[4:4 + closing.start()], Loader=UniqueLoader) or {}
    except yaml.YAMLError as error:
        raise ValueError('Frontmatter YAML inválido') from error
    if not isinstance(result, dict):
        raise ValueError('Frontmatter deve ser um mapa YAML')
    for field in ('projects', 'areas', 'aliases'):
        if field in result and result[field] is None:
            result[field] = []
        if result.get(field) is not None and (not isinstance(result[field], list)
                or any(not isinstance(value, str) for value in result[field])):
            raise ValueError(f'{field} deve ser uma lista de textos')
    for field in ('title', 'source', 'type', 'source_kind', 'source_id', 'provider', 'app',
                  'status', 'source_locator', 'content_access', 'analysis_status'):
        if result.get(field) is not None and not isinstance(result[field], str):
            raise ValueError(f'{field} deve ser texto')
    # SafeLoader decodes dates; index records keep them interoperable as ISO strings.
    if hasattr(result.get('updated'), 'isoformat'):
        result['updated'] = result['updated'].isoformat()
    return result


def markdown_files(root: Path):
    def traversal_error(error):
        raise error
    for current, dirs, files in os.walk(root, followlinks=False, onerror=traversal_error):
        dirs[:] = [name for name in dirs if not name.startswith(".") and not (Path(current) / name).is_symlink()
                   and not getattr((Path(current) / name), 'is_junction', lambda: False)()]
        for name in files:
            if name.endswith(".md") and not name.startswith('.') and not (Path(current) / name).is_symlink():
                yield Path(current) / name


def note_links(text: str) -> list[str]:
    """Index common inline Markdown links and wikilinks without opening targets."""
    body = re.sub(r"```.*?```|~~~.*?~~~", "", text, flags=re.S)
    links = set(LINK_RE.findall(body))
    links.update(first or second for first, second in MARKDOWN_LINK_RE.findall(body))
    return sorted(target.strip() for target in links if target.strip())


def build(root: Path) -> dict[str, object]:
    if not root.is_dir():
        raise ValueError("Vault must be an existing directory")
    notes = []
    edges = []
    for path in sorted(markdown_files(root)):
        text = path.read_text(encoding="utf-8")
        meta = frontmatter(text)
        relative = path.relative_to(root).as_posix()
        note_id = hashlib.sha256(relative.encode("utf-8")).hexdigest()[:16]
        links = note_links(text)
        for target in links:
            edges.append({"source": relative, "target": target.strip()})
        notes.append(
            {
                "id": note_id,
                "path": relative,
                "title": meta.get("title") or path.stem,
                "type": meta.get("type", "note"),
                "status": meta.get("status"),
                "source": meta.get("source"),
                "source_locator": meta.get("source_locator"),
                "source_kind": meta.get("source_kind"),
                "source_id": meta.get("source_id"),
                "provider": meta.get("provider"),
                "app": meta.get("app"),
                "projects": meta.get("projects", []),
                "areas": meta.get("areas", []),
                "analysis_status": meta.get("analysis_status"),
                "content_access": meta.get("content_access"),
                "updated": meta.get("updated"),
                "aliases": meta.get("aliases", []),
                "modified": datetime.fromtimestamp(
                    path.stat().st_mtime, tz=timezone.utc
                ).isoformat(),
                "links": links,
            }
        )
    return {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "root_name": root.name,
        "note_count": len(notes),
        "edge_count": len(edges),
        "notes": notes,
        "edges": edges,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("vault", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--replace", action="store_true", help="Explicitly replace an existing derived JSON index")
    args = parser.parse_args()
    root = args.vault.expanduser().resolve()
    output = args.output or root / "vault-index.json"
    try:
        if output.suffix.lower() != ".json" or output.is_symlink():
            raise ValueError("Output must be a regular JSON index, not a symlink")
        if output.exists() and not args.replace:
            raise ValueError("Existing output: use --replace only for a derived index")
        if output.exists():
            previous = json.loads(output.read_text(encoding='utf-8'))
            if (not isinstance(previous, dict) or previous.get('schema_version') != '1.0'
                    or not isinstance(previous.get('notes'), list) or not isinstance(previous.get('edges'), list)):
                raise ValueError('Existing JSON is not an FDE derived index')
        data = build(root)
        write_json(output, data, replace=args.replace)
    except (OSError, UnicodeError, ValueError) as error:
        print(json.dumps({"status": "error", "error": str(error)}, ensure_ascii=False))
        return 2
    print(json.dumps({"output": str(output), "notes": data["note_count"], "edges": data["edge_count"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
