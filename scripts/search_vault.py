#!/usr/bin/env python3
"""Search a Markdown vault transparently without a database."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path
from build_vault_index import markdown_files

WORD_RE = re.compile(r"[\wÀ-ÿ-]+", re.UNICODE)
STOPWORDS = {"a", "as", "de", "do", "da", "e", "em", "o", "os", "para", "por", "que", "um", "uma"}


def normalized(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in value if not unicodedata.combining(char))


def terms(query: str) -> list[str]:
    found = [item for item in WORD_RE.findall(normalized(query)) if item not in STOPWORDS]
    return [item[:4] if len(item) > 5 else item for item in found]


def search(root: Path, query: str, limit: int) -> list[dict[str, object]]:
    if not root.is_dir():
        raise ValueError("Vault must be an existing directory")
    if limit < 1:
        raise ValueError("Limit must be positive")
    wanted = terms(query)
    if not wanted:
        return []
    results = []
    for path in markdown_files(root):
        text = path.read_text(encoding="utf-8")
        body = normalized(text)
        yaml_title = re.search(r'(?m)^title:\s*["\']?([^\n"\']+)', text)
        title = normalized(path.stem + " " + (yaml_title.group(1) if yaml_title else ""))
        if not all(term in body or term in title for term in wanted):
            continue
        score = sum(8 if term in title else min(body.count(term), 5) for term in wanted)
        normalized_lines = [normalized(line) for line in text.splitlines()]
        if any(all(term in line for term in wanted) for line in normalized_lines):
            score += 10
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        snippet = next(
            (line for line in lines if any(term in normalized(line) for term in wanted)),
            lines[0] if lines else "",
        )
        results.append({
            "path": path.relative_to(root).as_posix(),
            "score": score,
            "snippet": snippet[:280],
        })
    return sorted(results, key=lambda item: (-int(item["score"]), str(item["path"])))[:limit]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("vault", type=Path)
    parser.add_argument("query")
    parser.add_argument("--limit", type=int, default=8)
    args = parser.parse_args()
    root = args.vault.expanduser().resolve()
    try:
        results = search(root, args.query, args.limit)
    except (OSError, UnicodeError, ValueError) as error:
        print(json.dumps({"status": "error", "error": str(error)}, ensure_ascii=False))
        return 2
    print(json.dumps({"query": args.query, "results": results}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
