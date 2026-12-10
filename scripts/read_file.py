#!/usr/bin/env python3
"""Bounded local extraction, JSON evidence, explicit continuation; no source writes."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import stat
import subprocess
import sys
from pathlib import Path

from readers import image, media, office, pdf, text

TEXT = {'.txt', '.md', '.csv', '.tsv', '.json', '.yaml', '.yml', '.xml', '.html', '.svg',
        '.js', '.jsx', '.ts', '.tsx', '.py', '.css', '.log', '.eml', '.ics', '.ndjson'}
OFFICE = {'.docx', '.xlsx', '.xlsm', '.pptx'}
IMAGES = {'.png', '.jpg', '.jpeg', '.webp', '.tif', '.tiff', '.bmp', '.heic'}
MEDIA = {'.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac', '.aiff', '.opus', '.mp4', '.mov', '.mkv', '.webm', '.avi'}


def source_version(path):
    s = path.stat()
    value = [s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns]
    return hashlib.sha256(json.dumps(value).encode()).hexdigest()


def failure(path, message, status='error'):
    return {'schema_version': 'fde-evidence-2', 'source': str(path), 'format': path.suffix.lower(),
            'status': status, 'analysis_status': 'not_analyzed', 'content_read': False, 'source_unchanged': None, 'source_check': 'not_completed',
            'sections': [], 'metadata': {}, 'warnings': [message], 'truncated': False,
            'requires_visual_review': False, 'next_cursor': None}


def extract(args):
    path = args.path.expanduser().absolute()
    # Root symlinks are refused instead of silently reaching another scope.
    if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):
        raise ValueError('Selecione um arquivo regular, sem link simbólico')
    path = path.resolve()
    if path.stat().st_size > args.max_file_mb * 1024 * 1024:
        return {**failure(path, f'NÃO ANALISADO: arquivo acima do limite de {args.max_file_mb} MB; encaminhamento pendente', 'not_analyzed_size'), 'content_read': False, 'analysis_status': 'not_analyzed', 'size_bytes': path.stat().st_size, 'limit_bytes': args.max_file_mb * 1024 * 1024}
    version = source_version(path)
    if args.expected_version and args.expected_version != version:
        raise ValueError('A fonte mudou desde o trecho anterior; reinicie a leitura')
    suffix = path.suffix.lower()
    reader = (text if suffix in TEXT else pdf if suffix == '.pdf' else
              office if suffix in OFFICE else image if suffix in IMAGES else
              media if suffix in MEDIA else None)
    if reader is None:
        return failure(path, 'Formato sem leitor: use conector nativo ou exportação autorizada para um formato suportado', 'unsupported')
    options = {k: v for k, v in vars(args).items() if k not in {
        'path', 'worker', 'timeout', 'max_file_mb', 'expected_version'}}
    result = reader.read(path, **options)
    after = source_version(path)
    unchanged = version == after
    warnings = result.get('warnings', [])
    if not unchanged:
        warnings.append('Fonte mudou durante a leitura; evidência precisa ser refeita.')
    result.setdefault('next_cursor', None)
    if result['next_cursor'] is not None:
        result['next_cursor'].update(source_version=version, reader_options={
            k: options[k] for k in ('sheet', 'encoding', 'delimiter', 'tables', 'layout', 'ocr', 'ocr_language', 'max_columns', 'whisper_model', 'audio_transcript', 'audio_language', 'audio_profile', 'audio_option', 'audio_models')})
    status = 'partial' if result.get('truncated') else 'extracted'
    if not any(s.get('text', '').strip() for s in result['sections']):
        status = 'needs_review'
    if not unchanged:
        status = 'error'
    return {'schema_version': 'fde-evidence-2', 'source': str(path), 'format': suffix,
            'status': status, 'analysis_status': 'not_analyzed', 'content_read': True, 'source_unchanged': unchanged,
            'source_check': 'size_mtime_inode_before_after', 'source_version': version,
            **result, 'warnings': warnings}


def parser():
    p = argparse.ArgumentParser(description='FDE: lê um arquivo e retorna evidências em JSON')
    p.add_argument('path', type=Path)
    p.add_argument('--max-chars', type=int, default=20000)
    p.add_argument('--max-units', type=int, default=30, help='linhas, blocos, páginas ou linhas de planilha')
    p.add_argument('--start-unit', type=int, default=1, help='primeira unidade (começa em 1)')
    p.add_argument('--start-char', type=int, default=0, help='posição dentro da primeira unidade')
    p.add_argument('--expected-version', help='source_version do trecho anterior')
    p.add_argument('--sheet', help='nome exato da aba XLSX/XLSM')
    p.add_argument('--max-columns', type=int, default=256)
    p.add_argument('--encoding', help='codificação explícita, por exemplo cp1252')
    p.add_argument('--delimiter', help='separador CSV explícito')
    p.add_argument('--tables', action='store_true', help='extração geométrica de tabelas PDF com pdfplumber')
    p.add_argument('--layout', action='store_true', help='texto PDF com espaçamento aproximado')
    p.add_argument('--ocr', action='store_true')
    p.add_argument('--ocr-language', default='por+eng')
    p.add_argument('--whisper-model', type=Path, help='somente reutilização de transcrição histórica')
    p.add_argument('--audio-profile', choices=['auto', 'macbook', 'portable'], default='auto')
    p.add_argument('--audio-option', choices=['primary', 'fallback'], default='primary')
    p.add_argument('--audio-models', type=Path, help='registro local de modelos verificados')
    p.add_argument('--audio-transcript', type=Path, help='saída JSON integral autorizada; reutilizada sem retranscrever')
    p.add_argument('--audio-language', default='pt', help='perfil atual preparado para português, sem detecção automática')
    p.add_argument('--frames-output', type=Path, help='grava quadros somente na pasta autorizada')
    p.add_argument('--frame-step', type=int, default=30)
    p.add_argument('--max-file-mb', type=int, default=200)
    p.add_argument('--timeout', type=int, default=120, help='limite total em segundos')
    p.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    return p


def main():
    p = parser()
    args = p.parse_args()
    if min(args.max_chars, args.max_units, args.start_unit, args.max_columns,
           args.frame_step, args.timeout, args.max_file_mb) < 1 or args.start_char < 0:
        p.error('limites positivos; start_char pode ser zero')
    if args.max_file_mb > 200:
        p.error('Teto de 200 MB; encaminhe arquivo maior para capacidade previamente verificada')
    if args.delimiter is not None and len(args.delimiter) != 1:
        p.error('--delimiter deve ter um caractere')
    if args.worker:
        try:
            result = extract(args)
        except Exception as error:
            result = failure(args.path, f'{type(error).__name__}: {error}')
        print(json.dumps(result, ensure_ascii=False, default=str))
        return 2 if result['status'] in {'error', 'unsupported', 'not_analyzed_size'} else 0
    command = [sys.executable, '-B', str(Path(__file__).resolve()), *sys.argv[1:], '--worker']
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, start_new_session=os.name != 'nt')
    try:
        stdout, stderr = process.communicate(timeout=args.timeout)
    except subprocess.TimeoutExpired:
        if os.name == 'nt':
            subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                           capture_output=True, timeout=10, check=False)
            process.kill()
        else:
            os.killpg(process.pid, signal.SIGKILL)
        process.communicate()
        print(json.dumps(failure(args.path, 'Tempo limite atingido; reduza a seleção ou aumente --timeout conscientemente'), ensure_ascii=False))
        return 2
    try:
        result = json.loads(stdout)
    except (ValueError, TypeError):
        result = failure(args.path, f'Leitor encerrou sem JSON válido (código {process.returncode})')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if result['status'] in {'error', 'unsupported', 'not_analyzed_size'} else 0


if __name__ == '__main__':
    raise SystemExit(main())
