#!/usr/bin/env python3
"""Conversation coverage gate over source_delta; never proves model comprehension."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from json_output import state_digest, write_json
from source_delta import digest, make_plan, prepare_commit, read_checkpoint, read_source

RECEIPT = 'fde-conversation-receipt-1'
LEDGER = 'fde-conversation-review-1'
NOTE_RECEIPT = 'fde-conversation-notes-review-1'


def section_identity(section):
    return {'line': section['line'], 'char_start': section['char_start'],
            'char_end': section['char_end'],
            'text_sha256': digest(section['text'].encode('utf-8'))}


def require_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(label + ': texto obrigatório')


def ledger_check(state):
    if not state:
        return
    records = state.get('conversation_review')
    if not isinstance(records, dict) or records.get('schema_version') != LEDGER:
        raise ValueError('Checkpoint sem registro de revisão; recomece em um estado novo')
    end = 0
    batches = records.get('batches')
    if not isinstance(batches, list) or not batches:
        raise ValueError('Registro de lotes ausente')
    for batch in batches:
        if (type(batch.get('start')) is not int or type(batch.get('end')) is not int
                or batch['start'] != end or batch['end'] <= end):
            raise ValueError('Lacuna ou sobreposição na cobertura dos lotes')
        if not batch.get('receipt_sha256'):
            raise ValueError('Lote sem registro de conferência')
        end = batch['end']
    if end != state['processed_bytes']:
        raise ValueError('Registro de lotes diverge do cursor')


def plan(source, source_id, state_path, **options):
    state, _ = read_checkpoint(state_path, source_id)
    if not options.get('restart'):
        ledger_check(state)
    result = make_plan(source, source_id, state_path, **options)
    # Separate adapter metadata, preserving the underlying immutable plan identity.
    return {'plan': result, 'required_sections': [section_identity(s) for s in result['sections']],
            'receipt_schema': RECEIPT,
            'limits': 'Registro obrigatório não comprova leitura mental nem conteúdo correto.'}


def commit_review(planned, state_path, receipt_path):
    state, previous, checksum = prepare_commit(planned, state_path)
    if not planned.get('restart'):
        ledger_check(previous)
    receipt_checksum = state_digest(receipt_path)
    if receipt_checksum is None:
        raise ValueError('Registro de revisão ausente')
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    if (receipt.get('schema_version') != RECEIPT or receipt.get('plan_id') != planned['plan_id']):
        raise ValueError('Registro pertence a outro lote ou esquema')
    expected = [section_identity(s) for s in planned['sections']]
    if receipt.get('reviewed_sections') != expected:
        raise ValueError('Seções ausentes, reordenadas ou diferentes do lote')
    require_text(receipt.get('summary'), 'summary')
    for field in ['uncertainties', 'conflicts', 'source_gaps']:
        if not isinstance(receipt.get(field), list):
            raise ValueError(field + ': lista explícita obrigatória')
    disposition = receipt.get('disposition')
    notes = receipt.get('notes')
    if not isinstance(notes, list):
        raise ValueError('notes: lista obrigatória')
    if disposition == 'notes_updated':
        if not notes:
            raise ValueError('Lote sem notas conferidas')
    elif disposition == 'no_relevant_content':
        require_text(receipt.get('reason'), 'reason')
        if notes:
            raise ValueError('Descarte não deve alegar notas atualizadas')
    else:
        raise ValueError('Destino do conteúdo não declarado')
    fresh_notes = {}
    for note in notes:
        path = Path(note['path']).expanduser().absolute()
        if path.suffix.lower() != '.md' or path.resolve() in {Path(planned['source']).resolve(), state_path.resolve(), receipt_path.resolve()}:
            raise ValueError('Nota precisa ser Markdown separado dos registros e fonte')
        current = state_digest(path)
        if current is None or current != note.get('sha256'):
            raise ValueError('Nota ausente ou alterada desde a conferência')
        require_text(note.get('locator'), 'locator da nota')
        fresh_notes[str(path)] = current
    if state_digest(receipt_path) != receipt_checksum:
        raise ValueError('Registro mudou durante a leitura')
    old = previous.get('conversation_review', {}) if previous and not planned.get('restart') else {}
    start = 0 if planned.get('restart') else planned['processed_bytes_before']
    batch = {'plan_id': planned['plan_id'], 'start': start, 'end': state['processed_bytes'],
             'receipt_path': str(receipt_path.absolute()), 'receipt_sha256': receipt_checksum,
             'source_gaps': receipt['source_gaps'], 'uncertainties': receipt['uncertainties'],
             'conflicts': receipt['conflicts']}
    state['conversation_review'] = {'schema_version': LEDGER,
        'batches': old.get('batches', []) + [batch],
        'notes': {**old.get('notes', {}), **fresh_notes},
        'note_reviews': old.get('note_reviews', [])}
    ledger_check(state)
    write_json(state_path, state, replace=previous is not None, expected=checksum)
    return {'status': 'committed', 'processed_bytes': state['processed_bytes'],
            'has_more': state['processed_bytes'] < planned['source_bytes'],
            'semantic_verification': 'declared_not_proven'}


def reviewed_source(source, source_id, state_path, max_file_mb=200):
    _, raw = read_source(source, max_file_mb)
    state, checksum = read_checkpoint(state_path, source_id)
    if state is None:
        raise ValueError('Sem revisão registrada')
    ledger_check(state)
    if state['snapshot_sha256'] != digest(raw) or state['processed_bytes'] != len(raw):
        raise ValueError('Fonte alterada ou ainda existem bytes pendentes')
    ledger = state['conversation_review']
    pending = []
    for batch in ledger['batches']:
        if state_digest(Path(batch['receipt_path'])) != batch['receipt_sha256']:
            raise ValueError('Registro de revisão ausente ou alterado')
        if batch['source_gaps']:
            raise ValueError('Fonte contém lacunas registradas; cobertura integral bloqueada')
        pending.extend(batch['uncertainties'] + batch['conflicts'])
    for record in ledger.get('note_reviews', []):
        if state_digest(Path(record['receipt_path'])) != record['receipt_sha256']:
            raise ValueError('Registro de reconferência ausente ou alterado')
        pending.extend(record.get('uncertainties', []))
    return state, checksum, raw, pending


def revise_notes(source, source_id, state_path, receipt_path, max_file_mb=200):
    """Register a reviewed note revision without rereading unchanged conversation batches."""
    state, checksum, raw, _ = reviewed_source(source, source_id, state_path, max_file_mb)
    if receipt_path.suffix.lower() != '.json':
        raise ValueError('Reconferência deve usar registro JSON separado')
    receipt_sha = state_digest(receipt_path)
    if receipt_sha is None:
        raise ValueError('Registro de reconferência ausente')
    if receipt_path.resolve() in {source.resolve(), state_path.resolve()}:
        raise ValueError('Registro deve ser separado da fonte e do estado')
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    if (receipt.get('schema_version') != NOTE_RECEIPT or receipt.get('source_id') != source_id
            or receipt.get('source_sha256') != digest(raw) or receipt.get('state_sha256') != checksum):
        raise ValueError('Reconferência não corresponde à fonte e ao estado atuais')
    require_text(receipt.get('reviewer'), 'reviewer')
    require_text(receipt.get('reason'), 'reason')
    uncertainties = receipt.get('uncertainties')
    if not isinstance(uncertainties, list) or any(not isinstance(x, str) for x in uncertainties):
        raise ValueError('uncertainties: lista de textos obrigatória')
    notes = receipt.get('notes')
    if not isinstance(notes, list) or not notes:
        raise ValueError('Reconferência exige notas afetadas')
    updates = {}
    ledger = state['conversation_review']
    for note in notes:
        path = Path(note['path']).expanduser().absolute()
        name = str(path)
        if name in updates or name not in ledger['notes'] or path.suffix.lower() != '.md':
            raise ValueError('Nota duplicada ou fora da cobertura anterior')
        if path.resolve() in {source.resolve(), state_path.resolve(), receipt_path.resolve()}:
            raise ValueError('Nota deve ser separada dos registros e fonte')
        require_text(note.get('locator'), 'locator da fonte reconferida')
        require_text(note.get('reason'), 'reason da alteração')
        if note.get('previous_sha256') != ledger['notes'][name]:
            raise ValueError('Versão anterior da nota diverge do registro')
        current = state_digest(path)
        if current is None or current != note.get('sha256') or current == note['previous_sha256']:
            raise ValueError('Nota ausente, sem alteração ou diferente da versão reconferida')
        updates[name] = current
    for name, previous_sha in ledger['notes'].items():
        if name not in updates and state_digest(Path(name)) != previous_sha:
            raise ValueError('Outra nota mudou e também exige reconferência')
    if state_digest(receipt_path) != receipt_sha:
        raise ValueError('Registro mudou durante a conferência')
    _, latest = read_source(source, max_file_mb)
    if digest(latest) != digest(raw) or any(state_digest(Path(n)) != h for n, h in updates.items()):
        raise ValueError('Fonte ou nota mudou durante a conferência')
    ledger['notes'].update(updates)
    ledger.setdefault('note_reviews', []).append(dict(receipt_path=str(receipt_path.absolute()),
        receipt_sha256=receipt_sha, uncertainties=uncertainties))
    write_json(state_path, state, replace=True, expected=checksum)
    return dict(status='note_revision_recorded', notes=len(updates), processed_bytes=state['processed_bytes'],
                semantic_verification='declared_not_proven')


def finish(source, source_id, state_path, max_file_mb=200):
    state, _, raw, pending = reviewed_source(source, source_id, state_path, max_file_mb)
    ledger = state['conversation_review']
    for name, sha in ledger['notes'].items():
        if state_digest(Path(name)) != sha:
            raise ValueError('Nota mudou após a última conferência registrada')
    return {'status': 'coverage_complete', 'source_bytes': len(raw), 'batches': len(ledger['batches']),
            'pending_items': pending, 'semantic_verification': 'declared_not_proven',
            'original_history_coverage': 'unknown_without_export_provenance',
            'limits': 'Cobre o arquivo fornecido e registros declarados, não mensagens omitidas na exportação. Não altera analysis_status nem homologa memória.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    planner = sub.add_parser('plan')
    planner.add_argument('source', type=Path)
    planner.add_argument('--source-id', required=True)
    planner.add_argument('--state', type=Path, required=True)
    planner.add_argument('--max-chars', type=int, default=12000)
    planner.add_argument('--max-units', type=int, default=100)
    planner.add_argument('--max-file-mb', type=int, default=200)
    planner.add_argument('--restart', action='store_true')
    confirmer = sub.add_parser('commit')
    confirmer.add_argument('plan', type=Path)
    confirmer.add_argument('--state', type=Path, required=True)
    confirmer.add_argument('--receipt', type=Path, required=True)
    final = sub.add_parser('finish')
    final.add_argument('source', type=Path)
    final.add_argument('--source-id', required=True)
    final.add_argument('--state', type=Path, required=True)
    final.add_argument('--max-file-mb', type=int, default=200)
    revision = sub.add_parser('revise-notes')
    revision.add_argument('source', type=Path)
    revision.add_argument('--source-id', required=True)
    revision.add_argument('--state', type=Path, required=True)
    revision.add_argument('--receipt', type=Path, required=True)
    revision.add_argument('--max-file-mb', type=int, default=200)
    args = parser.parse_args()
    try:
        if args.command == 'plan':
            result = plan(args.source, args.source_id, args.state, max_chars=args.max_chars,
                          max_units=args.max_units, max_file_mb=args.max_file_mb, restart=args.restart)
        elif args.command == 'commit':
            data = json.loads(args.plan.read_text(encoding='utf-8'))
            result = commit_review(data['plan'], args.state, args.receipt)
        elif args.command == 'revise-notes':
            result = revise_notes(args.source, args.source_id, args.state, args.receipt, args.max_file_mb)
        else:
            result = finish(args.source, args.source_id, args.state, args.max_file_mb)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if result.get('plan', {}).get('status') == 'changed' else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({'status': 'blocked', 'error': str(error)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
