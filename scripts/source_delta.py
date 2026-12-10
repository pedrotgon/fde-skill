#!/usr/bin/env python3
"""Plan bounded UTF-8 increments; commit only explicitly processed batches."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import stat

from json_output import state_digest, write_json

SCHEMA = 'fde-source-checkpoint-1'
PLAN_SCHEMA = 'fde-source-plan-1'


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def plan_identity(plan: dict) -> str:
    content = {key: value for key, value in plan.items() if key != 'plan_id'}
    return digest(json.dumps(content, sort_keys=True, ensure_ascii=False).encode('utf-8'))


def read_source(path: Path, max_file_mb: int):
    path = path.expanduser().absolute()
    if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):
        raise ValueError('Fonte deve ser arquivo regular, sem link simbólico')
    before = path.stat()
    if before.st_size > max_file_mb * 1024 * 1024:
        raise ValueError('Fonte excede --max-file-mb; delimite a exportação')
    with path.open('rb') as handle:
        data = handle.read(max_file_mb * 1024 * 1024 + 1)
    after = path.stat()
    if len(data) > max_file_mb * 1024 * 1024:
        raise ValueError('Fonte excede --max-file-mb')
    if (before.st_ino, before.st_size, before.st_mtime_ns) != (after.st_ino, after.st_size, after.st_mtime_ns):
        raise ValueError('Fonte mudou durante a leitura; refaça o plano')
    data.decode('utf-8-sig', errors='strict')
    return path.resolve(), data


def read_checkpoint(path: Path, source_id: str):
    checksum = state_digest(path)
    if checksum is None:
        return None, None
    state = json.loads(path.read_text(encoding='utf-8'))
    if (not isinstance(state, dict) or state.get('schema_version') != SCHEMA
            or state.get('source_id') != source_id):
        raise ValueError('Checkpoint pertence a outra fonte ou esquema')
    count = state.get('processed_bytes')
    prefix = state.get('prefix_sha256')
    if (type(count) is not int or count < 0 or not isinstance(prefix, str)
            or len(prefix) != 64 or any(c not in '0123456789abcdef' for c in prefix)):
        raise ValueError('Checkpoint inválido')
    return state, checksum


def make_plan(source: Path, source_id: str, state_path: Path, *, max_chars=20000,
              max_units=200, context_lines=3, max_file_mb=50, restart=False):
    if not source_id.strip() or min(max_chars, max_units, max_file_mb) < 1 or context_lines < 0:
        raise ValueError('Identidade e limites inválidos')
    state_path = state_path.expanduser().absolute()
    if state_path.suffix.lower() != '.json' or state_path.resolve() == source.expanduser().resolve():
        raise ValueError('Checkpoint precisa ser JSON separado da fonte')
    source, raw = read_source(source, max_file_mb)
    previous, previous_hash = read_checkpoint(state_path, source_id)
    consumed = previous['processed_bytes'] if previous else 0
    base = {'schema_version': PLAN_SCHEMA, 'read_only': True, 'source': str(source),
            'source_id': source_id, 'source_sha256': digest(raw), 'source_bytes': len(raw),
            'state_path': str(state_path), 'previous_state_sha256': previous_hash,
            'max_file_mb': max_file_mb, 'restart': restart}
    changed = previous is not None and (consumed > len(raw) or digest(raw[:consumed]) != previous['prefix_sha256'])
    if changed and not restart:
        plan = {**base, 'status': 'changed', 'sections': [], 'context': [],
                'proposed_checkpoint': None, 'has_more': True,
                'reason': 'Prefixo processado mudou ou foi removido. Rever notas afetadas; use --restart somente para reanálise autorizada.'}
        return {**plan, 'plan_id': plan_identity(plan)}
    if restart:
        consumed = 0
    bom = 3 if raw.startswith(b'\xef\xbb\xbf') else 0
    if consumed and consumed < bom:
        raise ValueError('Checkpoint corta o BOM da fonte')
    prefix = raw[:consumed].decode('utf-8-sig', errors='strict')
    text = raw.decode('utf-8-sig', errors='strict')
    start = len(prefix)
    sections = []
    position, remaining, end = 0, max_chars, start
    for line_number, line in enumerate(text.splitlines(keepends=True), 1):
        line_end = position + len(line)
        if line_end <= start:
            position = line_end
            continue
        if len(sections) >= max_units or remaining == 0:
            break
        offset = max(0, start - position)
        part = line[offset:offset + remaining]
        sections.append({'locator': f'linha {line_number}', 'line': line_number,
                         'char_start': offset, 'char_end': offset + len(part), 'text': part})
        end = position + offset + len(part)
        remaining -= len(part)
        position = line_end
    processed_bytes = bom + len(text[:end].encode('utf-8'))
    context_text = ''.join(prefix.splitlines(keepends=True)[-context_lines:]) if context_lines else ''
    checkpoint = {'schema_version': SCHEMA, 'source_id': source_id, 'source': str(source),
                  'processed_bytes': processed_bytes, 'prefix_sha256': digest(raw[:processed_bytes]),
                  'snapshot_sha256': digest(raw)}
    plan = {**base, 'status': 'pending' if sections else 'unchanged',
            'processed_bytes_before': consumed, 'sections': sections,
            'context': [{'text': context_text[-2000:], 'role': 'previously_processed'}] if context_text else [],
            'context_truncated': len(context_text) > 2000,
            'has_more': processed_bytes < len(raw), 'proposed_checkpoint': checkpoint,
            'limits': 'Hash confirma prefixo dos bytes; não extrai decisões nem valida notas. UTF-8 estrito. Mudanças no trecho ainda não processado entram no próximo lote.'}
    return {**plan, 'plan_id': plan_identity(plan)}


def prepare_commit(plan: dict, state_path: Path):
    if (not isinstance(plan, dict) or plan.get('schema_version') != PLAN_SCHEMA
            or plan.get('plan_id') != plan_identity(plan) or plan.get('status') != 'pending'):
        raise ValueError('Plano inválido, alterado ou sem lote pendente')
    state_path = state_path.expanduser().absolute()
    if str(state_path) != plan['state_path']:
        raise ValueError('Checkpoint não corresponde ao plano')
    previous, checksum = read_checkpoint(state_path, plan['source_id'])
    if checksum != plan['previous_state_sha256']:
        raise ValueError('Checkpoint mudou desde o plano; não repita o commit')
    _, raw = read_source(Path(plan['source']), plan['max_file_mb'])
    if digest(raw) != plan['source_sha256']:
        raise ValueError('Fonte mudou desde o plano; processe o lote atualizado')
    proposed = plan['proposed_checkpoint']
    count = proposed['processed_bytes']
    if (type(count) is not int or count < 0 or count > len(raw)
            or digest(raw[:count]) != proposed['prefix_sha256']
            or proposed['source_id'] != plan['source_id']
            or proposed['schema_version'] != SCHEMA):
        raise ValueError('Checkpoint proposto não corresponde à fonte')
    state = {**proposed, 'committed_plan_id': plan['plan_id']}
    return state, previous, checksum


def commit(plan: dict, state_path: Path):
    state, previous, checksum = prepare_commit(plan, state_path)
    count = state['processed_bytes']
    write_json(state_path, state, replace=previous is not None, expected=checksum)
    return {'status': 'committed', 'state_path': str(state_path), 'processed_bytes': count,
            'has_more': count < plan['source_bytes'], 'limits': 'Confirmação declarada pelo operador; não comprova compreensão ou notas corretas.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    planner = commands.add_parser('plan')
    planner.add_argument('source', type=Path)
    planner.add_argument('--source-id', required=True)
    planner.add_argument('--state', type=Path, required=True)
    planner.add_argument('--max-chars', type=int, default=20000)
    planner.add_argument('--max-units', type=int, default=200)
    planner.add_argument('--context-lines', type=int, default=3)
    planner.add_argument('--max-file-mb', type=int, default=50)
    planner.add_argument('--restart', action='store_true')
    confirmer = commands.add_parser('commit')
    confirmer.add_argument('plan', type=Path)
    confirmer.add_argument('--state', type=Path, required=True)
    confirmer.add_argument('--confirm-processed', action='store_true', required=True,
                           help='declara análise do lote e persistência autorizada já verificadas')
    args = parser.parse_args()
    try:
        if args.command == 'plan':
            result = make_plan(args.source, args.source_id, args.state, max_chars=args.max_chars,
                               max_units=args.max_units, context_lines=args.context_lines,
                               max_file_mb=args.max_file_mb, restart=args.restart)
        else:
            result = commit(json.loads(args.plan.read_text(encoding='utf-8')), args.state)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if result.get('status') == 'changed' else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({'status': 'error', 'error': str(error)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
