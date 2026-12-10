#!/usr/bin/env python3
"""Bounded filesystem metadata inventory. Content is opened only with --hash."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import mimetypes
import os
from pathlib import Path
import stat
import time

DEFAULT_SKIPS = {'.git', '.hg', '.svn', 'node_modules', '.venv', 'venv', '__pycache__',
                 'dist', 'build', '.next', '.cache', 'Library', 'AppData', '$RECYCLE.BIN'}
SENSITIVE = {'.ssh', '.aws', '.azure', '.gnupg', '.env', 'id_rsa', 'id_ed25519'}


def iso_time(value):
    return datetime.fromtimestamp(value, tz=timezone.utc).isoformat()


def digest(path, deadline=None):
    h = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            if deadline and time.monotonic() >= deadline:
                raise TimeoutError('tempo de hash atingido')
            h.update(chunk)
    return h.hexdigest()


def scan(root, max_depth=None, include_generated=False, with_hash=False,
         list_entries=False, entry_limit=300, entry_offset=0, max_items=100000,
         max_seconds=60, include_sensitive=False):
    root = root.expanduser().absolute()
    if root.is_symlink():
        raise ValueError('Raiz é link simbólico; indique o destino explicitamente')
    root = root.resolve(strict=True)
    if not (root.is_file() or root.is_dir()):
        raise ValueError('Raiz não é arquivo nem diretório regular')
    errors, skipped, entries = [], [], []
    skip_reasons, extensions = Counter(), Counter()
    name_groups, hash_groups = defaultdict(list), defaultdict(list)
    files = directories = total_bytes = visited = entries_total = error_count = 0
    oldest = newest = None
    stopped = None
    deadline = time.monotonic() + max_seconds
    stack = [(root, 0)] if root.is_file() else []
    if root.is_dir():
        stack = [(root, -1)]

    def error(path, exc):
        nonlocal error_count
        error_count += 1
        if len(errors) < 200:
            errors.append({'path': str(path), 'error': str(exc)})

    def skip(path, reason):
        skip_reasons[reason] += 1
        if len(skipped) < 300:
            skipped.append(str(path))

    while stack:
        if visited >= max_items or time.monotonic() >= deadline:
            stopped = 'max_items' if visited >= max_items else 'max_seconds'
            break
        path, depth = stack.pop()
        visited += 1
        try:
            s = path.lstat()
            reparse = getattr(s, 'st_file_attributes', 0) & 0x400
            if stat.S_ISLNK(s.st_mode) or reparse:
                skip(path, 'link_or_reparse')
                continue
            if not include_sensitive and (path.name in SENSITIVE or path.name.startswith('.env.')):
                skip(path, 'sensitive')
                continue
            directory = stat.S_ISDIR(s.st_mode)
            if not directory and not stat.S_ISREG(s.st_mode):
                skip(path, 'special_file')
                continue
            if directory and depth >= 0 and not include_generated and path.name in DEFAULT_SKIPS:
                skip(path, 'generated_or_system')
                continue
            if path != root or root.is_file():
                item = {'path': path.name if root.is_file() else path.relative_to(root).as_posix(),
                        'kind': 'directory' if directory else 'file', 'modified': iso_time(s.st_mtime)}
                if directory:
                    directories += 1
                else:
                    files += 1
                    total_bytes += s.st_size
                    suffix = path.suffix.lower() or '[sem_extensão]'
                    extensions[suffix] += 1
                    item.update(bytes=s.st_size, extension=suffix, mime_guess=mimetypes.guess_type(path.name)[0])
                    name_groups[(path.name.casefold(), s.st_size)].append(str(path))
                    if with_hash and s.st_size > 200 * 1024 * 1024:
                        item['hash_status'] = 'not_read_size_limit'
                    if with_hash and s.st_size <= 200 * 1024 * 1024:
                        h = digest(path, deadline)
                        after = path.stat()
                        if (s.st_size, s.st_mtime_ns, s.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
                            error(path, 'arquivo mudou durante o hash')
                        else:
                            hash_groups[(h, s.st_size)].append(str(path))
                            item['sha256'] = h
                    oldest = s.st_mtime if oldest is None else min(oldest, s.st_mtime)
                    newest = s.st_mtime if newest is None else max(newest, s.st_mtime)
                if list_entries and entry_offset <= entries_total < entry_offset + entry_limit:
                    entries.append(item)
                entries_total += 1
            if directory:
                if max_depth is not None and depth >= max_depth:
                    skip(path, 'depth')
                    continue
                children = sorted(path.iterdir(), key=lambda p: (p.name.casefold(), p.name), reverse=True)
                stack.extend((child, depth + 1) for child in children)
        except (OSError, ValueError) as exc:
            error(path, exc)
    possible = [{'name': name, 'bytes': size, 'paths': paths[:50],
                 'path_count': len(paths), 'paths_truncated': len(paths) > 50}
                for (name, size), paths in name_groups.items() if len(paths) > 1]
    duplicates = [{'sha256': h, 'bytes': size, 'paths': paths[:50],
                   'path_count': len(paths), 'paths_truncated': len(paths) > 50}
                  for (h, size), paths in hash_groups.items() if len(paths) > 1]
    result = {'schema_version': 'fde-inventory-2', 'root': str(root), 'read_only': True,
        'files': files, 'directories': directories, 'bytes': total_bytes,
        'extensions': dict(sorted(extensions.items())),
        'modified': {'oldest': iso_time(oldest) if oldest is not None else None,
                     'newest': iso_time(newest) if newest is not None else None},
        'possible_duplicates': possible[:100], 'content_duplicates': duplicates[:100],
        'duplicates_truncated': len(possible) > 100 or len(duplicates) > 100 or any(g['paths_truncated'] for g in possible + duplicates),
        'skipped': skipped, 'skipped_counts': dict(skip_reasons),
        'errors': errors, 'error_count': error_count,
        'coverage_complete': not (skip_reasons or error_count or stopped),
        'stopped_by': stopped, 'visited': visited,
        'note': 'Datas de modificação não provam atualidade. Arquivos em nuvem podem não estar locais.'}
    if list_entries:
        end = entry_offset + len(entries)
        result.update(entries=entries, entries_total=entries_total,
                      entry_offset=entry_offset, entries_truncated=entry_offset > 0 or end < entries_total,
                      next_entry_offset=end if end < entries_total else None)
    return result


def main():
    p = argparse.ArgumentParser(description='Inventário FDE somente leitura')
    p.add_argument('path', type=Path)
    p.add_argument('--max-depth', type=int)
    p.add_argument('--include-generated', action='store_true')
    p.add_argument('--include-sensitive', action='store_true', help='inclui nomes normalmente omitidos; exige escopo apropriado')
    p.add_argument('--hash', action='store_true', help='abre conteúdo para SHA-256; pode baixar arquivos sob demanda')
    p.add_argument('--entries', action='store_true')
    p.add_argument('--entry-limit', type=int, default=300)
    p.add_argument('--entry-offset', type=int, default=0)
    p.add_argument('--max-items', type=int, default=100000)
    p.add_argument('--max-seconds', type=int, default=60)
    p.add_argument('--compact', action='store_true')
    args = p.parse_args()
    if min(args.entry_limit, args.max_items, args.max_seconds) < 1 or args.entry_offset < 0 or (args.max_depth is not None and args.max_depth < 0):
        p.error('limites inválidos')
    try:
        result = scan(args.path, args.max_depth, args.include_generated, args.hash,
            args.entries, args.entry_limit, args.entry_offset, args.max_items,
            args.max_seconds, args.include_sensitive)
    except (OSError, ValueError) as exc:
        print(json.dumps({'status': 'error', 'read_only': True, 'errors': [str(exc)]}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=None if args.compact else 2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
