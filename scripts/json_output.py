"""Explicit JSON outputs: refuse source-like targets; publish atomically."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import tempfile


def state_digest(path: Path) -> str | None:
    if path.is_symlink():
        raise ValueError("Saída não pode ser link simbólico")
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError("Saída existente não é arquivo regular")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, data, *, replace=False, expected=None):
    path = path.expanduser().absolute()
    if path.suffix.lower() != '.json' or path.is_symlink():
        raise ValueError("Escolha uma saída JSON regular, sem link simbólico")
    if not path.parent.is_dir():
        raise ValueError("A pasta de saída deve existir no escopo autorizado")
    before = state_digest(path)
    if before is not None and not replace:
        raise ValueError("Saída existente: substituição exige --replace para um derivado")
    if expected is not None and before != expected:
        raise ValueError("Saída mudou desde a leitura; refaça o plano")
    rendered = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    descriptor, temporary = tempfile.mkstemp(prefix='.fde-json-', dir=path.parent)
    temp = Path(temporary)
    try:
        with os.fdopen(descriptor, 'w', encoding='utf-8') as handle:
            handle.write(rendered)
            handle.flush()
            os.fsync(handle.fileno())
        if state_digest(path) != before:
            raise ValueError("Saída mudou durante a escrita; não publicada")
        if before is None:
            # Exclusive creation avoids overwriting a destination created meanwhile.
            os.link(temp, path)
        else:
            os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()

