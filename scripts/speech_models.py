#!/usr/bin/env python3
"""Prepare the host's pinned ASR weights only with explicit --apply."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import shutil
import sys

from audio_policy import CATALOG, REGISTRY, PROFILES, file_hash, profile, verify_model, verify_entry
from json_output import state_digest, write_json


def prepare(root, registry, requested='auto', apply=False):
    selected = profile(requested)
    catalog = json.loads(CATALOG.read_text())['models']
    ids = PROFILES[selected]
    before = state_digest(registry)
    data = json.loads(registry.read_text()) if before else dict(schema_version='fde-audio-models-1', models={})
    if data.get('schema_version') != 'fde-audio-models-1':
        raise ValueError('Registro anterior incompatível; preserve e escolha nova saída')
    if root.is_symlink() or root.exists() and not root.is_dir():
        raise ValueError('Escolha diretório regular para os modelos')
    plan = dict(profile=selected, models=list(ids), apply=apply, ready=False)
    if not apply:
        return plan
    from huggingface_hub import hf_hub_download
    disk_parent = root
    while not disk_parent.exists():
        disk_parent = disk_parent.parent
    if shutil.disk_usage(disk_parent).free < (6 if selected == 'macbook' else 2) * 1024**3:
        raise ValueError('Espaço insuficiente para preparar os modelos')
    root.mkdir(parents=True, exist_ok=True)
    for identifier in ids:
        spec = catalog[identifier]
        target = root / identifier / spec['revision']
        if target.is_symlink():
            raise ValueError('Destino de modelo não pode ser symlink')
        target.mkdir(parents=True, exist_ok=True)
        for filename, expected in spec['files'].items():
            output = target / filename
            if output.exists() and file_hash(output, expected) != expected:
                raise ValueError('Arquivo anterior divergente; preserve e escolha outra raiz: ' + str(output))
            if not output.exists():
                hf_hub_download(spec['repo'], filename, revision=spec['revision'], local_dir=str(target))
            if file_hash(output, expected) != expected:
                raise ValueError('Download não corresponde à revisão fixada')
        data['models'][identifier] = dict(path=str(target), repo=spec['repo'], revision=spec['revision'])
        verify_entry(identifier, data['models'][identifier])
    registry.parent.mkdir(parents=True, exist_ok=True)
    write_json(registry, data, replace=before is not None, expected=before)
    for identifier in ids:
        verify_model(identifier, registry)
    return {**plan, 'ready': True, 'registry': str(registry)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'check'])
    parser.add_argument('--profile', choices=['auto', 'macbook', 'portable'], default='auto')
    parser.add_argument('--models-root', type=Path, default=Path.home()/'.local/share/fde/models')
    parser.add_argument('--registry', type=Path, default=REGISTRY)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    try:
        root, registry = args.models_root.expanduser().absolute(), args.registry.expanduser().absolute()
        if args.action == 'prepare':
            result = prepare(root, registry, args.profile, args.apply)
        else:
            selected = profile(args.profile)
            result = dict(profile=selected, models=[verify_model(i, registry)['id'] for i in PROFILES[selected]], ready=True)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, ImportError) as error:
        print(json.dumps(dict(ready=False, error=str(error)), ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
