#!/usr/bin/env python3
"""Rank files for human review from an FDE inventory; never delete files."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import PurePosixPath


REVIEW_FORMATS = {
    ".pdf", ".docx", ".odt", ".xlsx", ".xls", ".ods", ".pptx",
    ".odp", ".md", ".txt", ".csv", ".png", ".jpg", ".jpeg",
    ".heic", ".mp3", ".m4a", ".wav", ".mp4", ".mov", ".webm",
}
GENERATED_PARTS = {"node_modules", ".git", ".venv", "dist", "build", ".build", "__pycache__"}
CONTEXT_WORDS = {"contrato", "proposta", "cliente", "projeto", "project", "reuniao", "reunião", "financeiro", "estrategia", "estratégia"}


def rank(entry: dict, now: datetime) -> dict:
    path = str(entry["path"])
    parts = {part.casefold() for part in PurePosixPath(path).parts}
    name = PurePosixPath(path).name.casefold()
    suffix = str(entry.get("extension", "")).casefold()
    score = 0
    reasons = []

    if suffix in REVIEW_FORMATS:
        score += 2
        reasons.append("formato de conteúdo")
    if any(word in name for word in CONTEXT_WORDS):
        score += 2
        reasons.append("nome sugere contexto de trabalho")
    modified = entry.get("modified")
    if modified:
        try:
            parsed = datetime.fromisoformat(modified.replace('Z', '+00:00'))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            age_days = (now - parsed).days
            if 0 <= age_days <= 90:
                score += 1
                reasons.append("alterado nos últimos 90 dias")
        except (ValueError, TypeError, AttributeError):
            pass
    if parts & GENERATED_PARTS:
        score -= 4
        reasons.append("pasta gerada ou técnica")

    return {"path": path, "score": score, "reasons": reasons}


def main() -> int:
    parser = argparse.ArgumentParser(description="Triagem FDE somente leitura")
    parser.add_argument("inventory", help="JSON do inventory.py, ou - para stdin")
    parser.add_argument("--top", type=int, default=50, help="quantos candidatos mostrar")
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top deve ser positivo")
    if args.inventory == "-":
        source = json.load(sys.stdin)
    else:
        with open(args.inventory, encoding="utf-8") as handle:
            source = json.load(handle)
    entries = source.get("entries")
    if not isinstance(entries, list):
        parser.error("o inventário precisa ser gerado com --entries")
    now = datetime.now(timezone.utc)
    candidates = [rank(entry, now) for entry in entries if entry.get("kind") == "file"]
    candidates.sort(key=lambda item: (-item["score"], item["path"].casefold()))
    result = {
        "schema_version": "fde-triage-1",
        "read_only": True,
        "root": source.get("root"),
        "coverage_complete": bool(source.get("coverage_complete", False)) and not source.get("entries_truncated", False),
        "candidates_total": len(candidates),
        "candidates_truncated": len(candidates) > args.top,
        "note": "Pontuação indica ordem de revisão; não mede importância nem autoriza limpeza.",
        "candidates": candidates[:args.top],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
