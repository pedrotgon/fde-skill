#!/usr/bin/env python3
"""Resumable local discovery, evidence batches and explicit analysis receipts. Never moves sources."""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
from inventory import DEFAULT_SKIPS, SENSITIVE
from json_output import write_json, state_digest
from read_file import source_version
from audio_contract import validate as validate_audio, requires_audio, digest as audio_digest
from visual_contract import validate as validate_visual, digest as visual_digest

SCHEMA = 'fde-acervo-1'
LIMIT = 200 * 1024 * 1024


def regular(path):
    if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):
        raise ValueError('Arquivo regular sem symlink obrigatório')
    return path


def source_limit(data, source_path, item=None):
    path_str = str(Path(source_path).absolute())
    auth = data.get('authorized_sources', {}).get(path_str)
    if auth:
        if auth.get('version') and item and item.get('version') and auth['version'] != item['version']:
            return LIMIT
        return auth.get('max_bytes', LIMIT)
    return LIMIT


def load(path):
    before = state_digest(path)
    data = json.loads(regular(path).read_text())
    if data.get('schema_version') != SCHEMA:
        raise ValueError('Estado não pertence ao acervo FDE')
    if Path(data['state']) != path.absolute():
        raise ValueError('Estado mudou de caminho; preserve o local original')
    return data, before


def save(path, data, before=None):
    write_json(path, data, replace=before is not None, expected=before)


def init(path, roots, include_generated=False):
    roots = [p.expanduser().absolute() for p in roots]
    for p in roots:
        if p.is_symlink() or not p.exists():
            raise ValueError('Raiz ausente ou symlink; indique destino autorizado')
        if path.absolute().is_relative_to(p) or p == path.absolute():
            raise ValueError('Estado e evidências devem ficar fora das raízes inventariadas')
    roots = [p.resolve(strict=True) for p in roots]
    unique = []
    for p in sorted(set(roots), key=lambda p: len(p.parts)):
        if not any(p.is_relative_to(parent) for parent in unique):
            unique.append(p)
    data = dict(schema_version=SCHEMA, state=str(path.absolute()), roots=[str(p) for p in unique],
                queue=[str(p) for p in unique], files={}, excluded=[], errors=[],
                include_generated=include_generated, limit_bytes=LIMIT, authorized_sources={}, started=time.time())
    save(path, data)
    return data


def discover(path, max_items=1000, seconds=30):
    data, before = load(path)
    deadline = time.monotonic() + seconds
    visited = 0
    while data['queue'] and visited < max_items and time.monotonic() < deadline:
        name = data['queue'].pop(0)
        p = Path(name)
        visited += 1
        try:
            st = p.lstat()
            if stat.S_ISLNK(st.st_mode) or getattr(st, 'st_file_attributes', 0) & 0x400:
                data['excluded'].append(dict(path=name, reason='link_or_reparse'))
            elif p.name in SENSITIVE or p.name.startswith('.env.'):
                data['excluded'].append(dict(path=name, reason='sensitive'))
            elif stat.S_ISDIR(st.st_mode):
                children = sorted(str(c.absolute()) for c in p.iterdir())
                data['queue'].extend(children)
            elif stat.S_ISREG(st.st_mode):
                old = data['files'].get(name)
                version = source_version(p)
                if not old or old['version'] != version:
                    limit = source_limit(data, name, dict(version=version))
                    data['files'][name] = dict(version=version, size_bytes=st.st_size,
                        modified_ns=st.st_mtime_ns, status='not_analyzed_size' if st.st_size > limit else 'pending_read',
                        analysis_status='not_analyzed', evidence=[], cursor=None, notes=[], content_read=False,
                        technical_candidate=any(part in DEFAULT_SKIPS for part in p.parts),
                        content_kind='unknown')
            else:
                data['excluded'].append(dict(path=name, reason='special_file'))
        except (OSError, ValueError) as exc:
            data['errors'].append(dict(path=name, error=str(exc)))
        save(path, data, before)
        before = state_digest(path)
    return report(data)


def read_one(path, source, chars=20000, units=30, timeout=120, ocr=False, model=None, transcript=None, language=None,
             audio_profile='auto', audio_option='primary', audio_models=None):
    data, before = load(path)
    source = regular(source.expanduser().absolute()).resolve(strict=True)
    item = data['files'].get(str(source))
    if item is None:
        raise ValueError('Fonte não inventariada neste estado')
    regular(source)
    if item['status'] == 'excluded_read_technical':
        raise ValueError('Leitura excluída por confirmação de conteúdo recriável; reclassifique antes de ler')
    limit = source_limit(data, source, item)
    if source.stat().st_size > limit:
        item.update(status='not_analyzed_size', analysis_status='not_analyzed', content_read=False)
        save(path, data, before)
        return report(data)
    if item['version'] != source_version(source):
        item.update(status='changed', analysis_status='not_analyzed')
        save(path, data, before)
        return report(data)
    if item['status'] in {'extracted', 'analyzed'}:
        raise ValueError('Extração já concluída; não repetir sem nova versão')
    if item['status'] == 'changed':
        raise ValueError('Fonte alterada: faça refresh e reinicie a leitura')
    folder = path.parent / (path.stem + '-evidence')
    if folder.is_symlink():
        raise ValueError('Pasta de evidência não pode ser symlink')
    folder.mkdir(exist_ok=True)
    cursor = item['cursor'] or {'start_unit': 1, 'start_char': 0}
    cmd = [sys.executable, '-B', str(Path(__file__).with_name('read_file.py')), str(source),
           '--max-chars', str(chars), '--max-units', str(units), '--timeout', str(timeout),
           '--max-file-mb', str(limit // (1024 * 1024)), '--expected-version', item['version'],
           '--start-unit', str(cursor['start_unit']), '--start-char', str(cursor['start_char'])]
    if ocr:
        cmd.append('--ocr')
    if model:
        cmd.extend(['--whisper-model', str(model)])
    if transcript:
        cmd.extend(['--audio-transcript', str(transcript)])
    if language:
        cmd.extend(['--audio-language', language])
    if audio_profile != 'auto':
        cmd.extend(['--audio-profile', audio_profile])
    if audio_option != 'primary':
        cmd.extend(['--audio-option', audio_option])
    if audio_models:
        cmd.extend(['--audio-models', str(audio_models)])
    options = {'ocr': ocr, 'model': str(model) if model else None}
    if transcript:
        options['transcript'] = str(transcript)
    if language:
        options['language'] = language
    if source.suffix.lower() in {'.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac', '.aiff', '.opus', '.mp4', '.mov', '.mkv', '.webm', '.avi'}:
        options.update(audio_profile=audio_profile, audio_option=audio_option,
                       audio_models=str(audio_models) if audio_models else None)
    if item.get('reader_options', options) != options:
        raise ValueError('Preserve OCR/modelo ao continuar a leitura')
    process = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 15)
    result = json.loads(process.stdout)
    if source_version(source) != item['version']:
        item.update(status='changed', analysis_status='not_analyzed')
        save(path, data, before)
        return report(data)
    key = hashlib.sha256((str(source) + item['version']).encode()).hexdigest()
    output = folder / (key + '-' + str(len(item['evidence'])) + '.json')
    if output.exists():
        # Recovery after evidence publication followed by interrupted state commit.
        if json.loads(regular(output).read_text()) != result:
            raise ValueError('Evidência órfã divergente; reconcilie antes de retomar')
    else:
        write_json(output, result)
    item['evidence'].append(dict(path=str(output), sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
                                 start_unit=cursor['start_unit'], start_char=cursor['start_char']))
    item.update(status=result['status'], analysis_status='not_analyzed',
                content_read=result.get('content_read', False), cursor=result.get('next_cursor'),
                reader_options=options)
    item['review_required'] = any(result.get(k) for k in ('warnings', 'requires_visual_review', 'requires_audio_review'))
    item['review_required'] = item['review_required'] or any(
        json.loads(Path(e['path']).read_text()).get('requires_audio_review') or
        json.loads(Path(e['path']).read_text()).get('requires_visual_review') or
        json.loads(Path(e['path']).read_text()).get('warnings') for e in item['evidence'])
    save(path, data, before)
    return dict(evidence=str(output), status=item['status'], analysis_status='not_analyzed',
                next_cursor=item['cursor'], review_required=item['review_required'])


def check_evidence(item, visual_review=None):
    if not item['evidence'] or item['cursor'] is not None:
        raise ValueError('Extração incompleta')
    results = []
    for entry in item['evidence']:
        p = regular(Path(entry['path']))
        if hashlib.sha256(p.read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError('Evidência alterada')
        result = json.loads(p.read_text())
        if result.get('audio_present') is False and result.get('requires_visual_review'):
            if result.get('sections'):
                raise ValueError('Texto inserido em extração de vídeo sem áudio; preserve o resultado do leitor e use recibo visual separado')
        results.append(result)
        if result.get('source_version') != item['version'] or not result.get('source_unchanged'):
            raise ValueError('Evidência sem versão consistente')
    last = json.loads(Path(item['evidence'][-1]['path']).read_text())
    visual_pending = (last['status'] == 'needs_review' and last.get('audio_present') is False
                      and last.get('requires_visual_review') is True
                      and (visual_review or item.get('visual_review')) is not None)
    if (last['status'] != 'extracted' and not visual_pending) or last.get('truncated'):
        raise ValueError('Leitura com erro ou truncada')
    return results


def analyze(path, source, notes, confirmed=False, reviewed=False, audio_review=None, visual_review=None):
    data, before = load(path)
    source = regular(source.expanduser().absolute()).resolve(strict=True)
    item = data['files'].get(str(source))
    if not confirmed or not notes:
        raise ValueError('Exige notas e confirmação explícita de análise integral')
    if not item or item['status'] not in {'extracted', 'analyzed', 'needs_review'}:
        raise ValueError('Fonte não extraída integralmente')
    if source_version(regular(source)) != item['version']:
        raise ValueError('Fonte mudou: reinicie a análise')
    results = check_evidence(item, visual_review)
    if item.get('review_required') and not reviewed:
        raise ValueError('Avisos ou conteúdo visual exigem conferência explícita')
    records = []
    for p in notes:
        p = p.expanduser().absolute()
        if p.suffix.lower() != '.md' or not regular(p).read_text().strip():
            raise ValueError('Nota Markdown útil e regular obrigatória')
        if p == source:
            raise ValueError('Original não substitui nota de análise')
        records.append(dict(path=str(p), sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    limit = source_limit(data, source, item)
    review = None
    if audio_review is not None:
        review = dict(path=str(audio_review.expanduser().absolute()), sha256=audio_digest(audio_review, limit=limit))
    validate_audio(results, source, review, records, limit=limit)
    item['audio_review'] = review
    v_review = None
    if visual_review is not None:
        v_review = dict(path=str(visual_review.expanduser().absolute()), sha256=visual_digest(visual_review))
    validate_visual(results, source, v_review, records)
    item['visual_review'] = v_review
    item.update(status='analyzed', analysis_status='analyzed', notes=records,
                confirmed_at=time.time(), review_confirmed=reviewed)
    save(path, data, before)
    return dict(status='analyzed', source=str(source), notes=[r['path'] for r in records],
                audio_review=review, visual_review=v_review)
    return dict(status='analysis_recorded', limit='Declaração do operador; não prova compreensão semântica')


def eligible(path, source):
    data, _ = load(path)
    source = regular(source.expanduser().absolute()).resolve(strict=True)
    item = data['files'].get(str(source))
    if not item or item['analysis_status'] != 'analyzed':
        raise ValueError('NÃO ANALISADO: saída do Inbox bloqueada')
    if source_version(regular(source)) != item['version']:
        raise ValueError('Versão mudou; saída bloqueada')
    limit = source_limit(data, source, item)
    results = check_evidence(item)
    validate_audio(results, source, item.get('audio_review'), item['notes'], limit=limit)
    for entry in item['notes']:
        p = regular(Path(entry['path']))
        if hashlib.sha256(p.read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError('Nota mudou; reconfirme a análise')
    return dict(eligible=True, source=str(source), moves_files=False,
                limit='Elegibilidade técnica baseada na confirmação do operador; não concede autorização de movimentação')


def classify(path, source, kind, reason, confirmed=False):
    data, before = load(path)
    source = source.expanduser().absolute()
    if source.is_symlink():
        raise ValueError('Symlink não pode definir política de leitura')
    source = source.resolve(strict=True)
    if not any(source == Path(root) or source.is_relative_to(Path(root)) for root in data['roots']):
        raise ValueError('Fonte fora das raízes inventariadas')
    if kind not in {'recreatable', 'personal', 'uncertain'} or not reason.strip():
        raise ValueError('Tipo e motivo explícitos obrigatórios')
    if kind == 'recreatable' and not confirmed:
        raise ValueError('Nome de pasta não prova conteúdo recriável; exige confirmação explícita')
    selected = [(name, item) for name, item in data['files'].items()
                if Path(name) == source or (source.is_dir() and Path(name).is_relative_to(source))]
    if not selected:
        raise ValueError('Não há arquivos inventariados neste alvo')
    for name, item in selected:
        if source_version(regular(Path(name))) != item['version']:
            raise ValueError('Versão mudou; refaça descoberta antes de classificar')
    for name, item in selected:
        item.update(content_kind=kind, classification_reason=reason, classified_at=time.time())
        if kind == 'recreatable':
            item.update(status='excluded_read_technical', analysis_status='not_analyzed')
        elif item['status'] == 'excluded_read_technical':
            item.update(status='pending_read', analysis_status='not_analyzed', evidence=[], cursor=None, notes=[])
    save(path, data, before)
    return dict(classified=len(selected), kind=kind, content_analyzed=False,
        note='Política aplicada somente às versões já inventariadas; não exclui arquivos futuros automaticamente')


def refresh(path):
    data, before = load(path)
    data['queue'] = list(data['roots'])
    data['excluded'] = []
    data['errors'] = []
    # Missing or changed files must not retain a valid analysis receipt.
    for name, item in data['files'].items():
        try:
            if source_version(regular(Path(name))) != item['version']:
                item.update(status='changed', analysis_status='not_analyzed')
        except (OSError, ValueError):
            item.update(status='missing', analysis_status='not_analyzed')
    save(path, data, before)
    return report(data)


def restart(path, source, reason, confirmed=False):
    """Archive the old receipt and reopen extraction without touching originals."""
    data, before = load(path)
    source = regular(source.expanduser().absolute()).resolve(strict=True)
    item = data['files'].get(str(source))
    if item is None or not confirmed or not reason.strip():
        raise ValueError('Reinício exige fonte inventariada, motivo e confirmação explícita')
    history = list(item.get('history', []))
    previous = {key: value for key, value in item.items() if key != 'history'}
    history.append(dict(reason=reason, restarted_at=time.time(), previous=previous))
    size = source.stat().st_size
    limit = source_limit(data, source, item)
    item.update(version=source_version(source), size_bytes=size, modified_ns=source.stat().st_mtime_ns,
                status='not_analyzed_size' if size > limit else 'pending_read',
                analysis_status='not_analyzed', evidence=[], cursor=None, notes=[], content_read=False,
                reader_options=None, audio_review=None, review_required=False, history=history)
    item.pop('reader_options')
    save(path, data, before)
    return dict(status=item['status'], previous_receipts=len(history), moves_files=False)


def authorize(path, source, max_mb, version=None, reason='', confirmed=False):
    data, before = load(path)
    source = regular(source.expanduser().absolute()).resolve(strict=True)
    if not confirmed:
        raise ValueError('Autorização de exceção de tamanho exige confirmação explícita (--confirm-authorize)')
    if 'authorized_sources' not in data:
        data['authorized_sources'] = {}
    current_version = source_version(source)
    if version and version != current_version:
        raise ValueError('Versão informada diverge da versão atual da fonte')
    max_bytes = max_mb * 1024 * 1024
    if max_bytes < source.stat().st_size:
        raise ValueError('Teto autorizado em MB menor que o tamanho atual da fonte')
    data['authorized_sources'][str(source)] = {
        'max_bytes': max_bytes,
        'version': current_version,
        'reason': reason or 'Autorização explícita do operador',
        'authorized_at': time.time(),
    }
    item = data['files'].get(str(source))
    if item and item.get('status') == 'not_analyzed_size' and item.get('version') == current_version:
        item['status'] = 'pending_read'
    save(path, data, before)
    return dict(status='authorized', source=str(source), max_bytes=max_bytes, version=current_version)


def report(data):
    counts = Counter()
    pending = []
    read_exclusions = []
    for name, item in data['files'].items():
        status = item['status']
        analyzed = item['analysis_status'] == 'analyzed'
        reason = status
        try:
            if source_version(regular(Path(name))) != item['version']:
                analyzed, status, reason = False, 'changed', 'source_version_changed'
            elif analyzed:
                limit = source_limit(data, name, item)
                results = check_evidence(item, item.get('visual_review'))
                validate_audio(results, Path(name), item.get('audio_review'), item['notes'], limit=limit)
                validate_visual(results, Path(name), item.get('visual_review'), item['notes'])
                for entry in item['notes']:
                    p = regular(Path(entry['path']))
                    if hashlib.sha256(p.read_bytes()).hexdigest() != entry['sha256']:
                        raise ValueError('Nota mudou')
        except (OSError, ValueError, KeyError, TypeError):
            analyzed, status, reason = False, 'needs_review', 'source_or_receipt_unavailable_or_changed'
        counts[status] += 1
        if status == 'excluded_read_technical':
            read_exclusions.append(dict(source=name, reason=item.get('classification_reason'), label='NÃO ANALISADO: LEITURA TÉCNICA EXCLUÍDA'))
        if not analyzed:
            pending.append(dict(source=name, status=status, reason=reason,
                label='NÃO ANALISADO' if status != 'partial' else 'LEITURA PARCIAL, NÃO ANALISADO',
                size_bytes=item['size_bytes'], next_step='Concluir leitura/análise e conferir notas; não liberar Inbox'))
    return dict(schema_version=SCHEMA, discovery_finished=not data['queue'],
        coverage_complete=not(data['queue'] or data['errors'] or data['excluded']),
        analysis_complete=not(data['queue'] or data['errors'] or data['excluded'] or pending),
        read_exclusions=read_exclusions, states=dict(counts), queue_remaining=len(data['queue']), excluded=data['excluded'],
        errors=data['errors'], pending=pending, limit_bytes=LIMIT,
        authorized_sources=data.get('authorized_sources', {}),
        scope='Somente raízes locais autorizadas; alterações posteriores exigem refresh')


def main():
    p = argparse.ArgumentParser(description='FDE: varredura local retomável e recibos de análise')
    sub = p.add_subparsers(dest='action', required=True)
    for name in ('init', 'discover', 'read', 'analyze', 'check', 'report', 'refresh', 'classify', 'restart', 'authorize'):
        a = sub.add_parser(name)
        a.add_argument('--state', type=Path, required=True)
        if name == 'init':
            a.add_argument('roots', type=Path, nargs='+')
            a.add_argument('--include-generated', action='store_true')
        if name == 'discover':
            a.add_argument('--max-items', type=int, default=1000)
            a.add_argument('--seconds', type=int, default=30)
        if name in ('read', 'analyze', 'check', 'classify', 'restart', 'authorize'):
            a.add_argument('source', type=Path)
        if name == 'authorize':
            a.add_argument('--max-mb', type=int, required=True)
            a.add_argument('--version')
            a.add_argument('--reason', default='Autorização explícita do operador')
            a.add_argument('--confirm-authorize', action='store_true')
        if name == 'read':
            a.add_argument('--max-chars', type=int, default=20000)
            a.add_argument('--max-units', type=int, default=30)
            a.add_argument('--timeout', type=int, default=120)
            a.add_argument('--ocr', action='store_true')
            a.add_argument('--whisper-model', type=Path)
            a.add_argument('--audio-transcript', type=Path)
            a.add_argument('--audio-language')
            a.add_argument('--audio-profile', choices=['auto', 'macbook', 'portable'], default='auto')
            a.add_argument('--audio-option', choices=['primary', 'fallback'], default='primary')
            a.add_argument('--audio-models', type=Path)
        if name == 'restart':
            a.add_argument('--reason', required=True)
            a.add_argument('--confirm-restart', action='store_true')
        if name == 'classify':
            a.add_argument('--kind', choices=['recreatable','personal','uncertain'], required=True)
            a.add_argument('--reason', required=True)
            a.add_argument('--confirm-recreatable', action='store_true')
        if name == 'analyze':
            a.add_argument('--notes', type=Path, nargs='+', required=True)
            a.add_argument('--confirm-analyzed', action='store_true')
            a.add_argument('--confirm-reviewed', action='store_true')
            a.add_argument('--audio-review', type=Path)
            a.add_argument('--visual-review', type=Path)
    args = p.parse_args()
    try:
        if any(getattr(args, k, 1) < 1 for k in ('max_items', 'seconds', 'max_chars', 'max_units', 'timeout')):
            raise ValueError('Limites devem ser positivos')
        if args.action == 'init': result = report(init(args.state, args.roots, args.include_generated))
        elif args.action == 'discover': result = discover(args.state, args.max_items, args.seconds)
        elif args.action == 'read': result = read_one(args.state, args.source, args.max_chars, args.max_units, args.timeout, args.ocr, args.whisper_model, args.audio_transcript, args.audio_language, args.audio_profile, args.audio_option, args.audio_models)
        elif args.action == 'analyze': result = analyze(args.state, args.source, args.notes, args.confirm_analyzed, args.confirm_reviewed, args.audio_review, args.visual_review)
        elif args.action == 'check': result = eligible(args.state, args.source)
        elif args.action == 'restart': result = restart(args.state, args.source, args.reason, args.confirm_restart)
        elif args.action == 'refresh': result = refresh(args.state)
        elif args.action == 'classify': result = classify(args.state, args.source, args.kind, args.reason, args.confirm_recreatable)
        elif args.action == 'authorize': result = authorize(args.state, args.source, args.max_mb, args.version, args.reason, args.confirm_authorize)
        else: result = report(load(args.state)[0])
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        print(json.dumps(dict(status='error', message=str(exc), moves_files=False), ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
