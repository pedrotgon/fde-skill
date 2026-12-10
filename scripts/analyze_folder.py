#!/usr/bin/env python3
"""Read-only first pass over a selected project; explicit per-file coverage."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import subprocess
import sys

from inventory import scan

SUPPORTED = {'.txt', '.md', '.csv', '.tsv', '.docx', '.xlsx', '.xlsm', '.pdf'}


def main():
    p = argparse.ArgumentParser(description='Primeira leitura limitada dos documentos de uma pasta')
    p.add_argument('path', type=Path)
    p.add_argument('--max-files', type=int, default=5)
    p.add_argument('--max-chars', type=int, default=6000)
    p.add_argument('--max-units', type=int, default=30)
    p.add_argument('--timeout', type=int, default=60, help='segundos por arquivo')
    args = p.parse_args()
    if min(args.max_files, args.max_chars, args.max_units, args.timeout) < 1:
        p.error('limites devem ser positivos')
    try:
        inventory = scan(args.path, list_entries=True, entry_limit=2000, max_items=10000, max_seconds=30)
    except (OSError, ValueError) as exc:
        print(json.dumps({'status': 'error', 'read_only': True, 'error': str(exc)}, ensure_ascii=False))
        return 2
    root = Path(inventory['root'])
    candidates = [e for e in inventory['entries'] if e['kind'] == 'file' and e['extension'] in SUPPORTED]
    results = []
    for entry in candidates[:args.max_files]:
        source = root / entry['path'] if root.is_dir() else root
        command = [sys.executable, '-B', str(Path(__file__).with_name('read_file.py')), str(source),
                   '--max-chars', str(args.max_chars), '--max-units', str(args.max_units), '--timeout', str(args.timeout)]
        proc = subprocess.run(command, capture_output=True, text=True)
        try:
            evidence = json.loads(proc.stdout)
        except ValueError:
            evidence = {'source': str(source), 'status': 'error', 'warnings': ['Leitor não retornou JSON válido']}
        results.append(evidence)
    complete = (inventory['coverage_complete'] and not inventory['entries_truncated']
                and len(candidates) == inventory['files'] and len(results) == len(candidates)
                and all(r.get('status') == 'extracted' and not r.get('truncated')
                        and not r.get('requires_visual_review') and not r.get('warnings') for r in results))
    summary = {k: inventory[k] for k in ('root', 'files', 'directories', 'coverage_complete',
               'skipped_counts', 'errors', 'stopped_by', 'entries_truncated')}
    result = {'schema_version': 'fde-batch-1', 'read_only': True,
        'inventory': summary, 'documents_available_in_listing': len(candidates),
        'documents_examined': len(results), 'complete': complete,
        'pending_paths': [e['path'] for e in candidates[args.max_files:args.max_files+100]],
        'results': results,
        'next_action': 'Continue cada next_cursor; leia documentos pendentes e confira avisos/elementos visuais. Não repetir só o primeiro lote.'}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if any(r.get('status') == 'error' for r in results) else 0


if __name__ == '__main__':
    raise SystemExit(main())
