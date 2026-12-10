#!/usr/bin/env python3
"""Preview dependency installation; --apply creates/uses an explicit isolated venv."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import venv

PROFILES = {
    'text': [],
    'vault': ['PyYAML>=6,<7'],
    'documents': ['pypdf>=6,<7', 'openpyxl>=3.1,<4'],
    'pdf-tables': ['pypdf>=6,<7', 'pdfplumber>=0.11,<0.12'],
    'images': ['Pillow>=11,<13'],
    'speech': ['faster-whisper==1.2.1'],
    'speech-mlx': ['mlx-whisper==0.4.3', 'mlx-audio==0.5.7'],
}


def main():
    p = argparse.ArgumentParser(description='Preparação explícita do ambiente FDE')
    p.add_argument('profile', choices=PROFILES)
    p.add_argument('--venv', required=True, type=Path)
    p.add_argument('--apply', action='store_true', help='executa instalação previamente autorizada')
    args = p.parse_args()
    target = args.venv.expanduser().absolute()
    executable = target / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    requirements = PROFILES[args.profile]
    if args.profile == 'speech-mlx':
        from audio_policy import profile
        if profile() != 'macbook':
            p.error('Perfil speech-mlx reservado ao MacBook M5')
    plan = {'schema_version': 'fde-setup-1', 'apply': args.apply, 'venv': str(target),
            'requirements': requirements, 'downloads_models': False,
            'command': [str(executable), '-m', 'pip', 'install', '--disable-pip-version-check', *requirements] if requirements else [],
            'system_tools': 'FFmpeg/Poppler/Tesseract/Python são instalados separadamente pelo agente, quando necessários e autorizados.'}
    if args.apply:
        if sys.version_info < (3, 10):
            p.error('Use Python 3.10+ para criar o ambiente')
        if target.is_symlink() or (target.exists() and not (target / 'pyvenv.cfg').is_file()):
            p.error('Destino existente não é um venv; escolha uma pasta nova')
        if not target.exists():
            venv.EnvBuilder(with_pip=True).create(target)
        if requirements:
            result = subprocess.run(plan['command'], capture_output=True, text=True, timeout=600)
            if result.returncode:
                plan.update(status='error', detail=result.stderr[-2000:])
                print(json.dumps(plan, ensure_ascii=False, indent=2))
                return 2
        plan['status'] = 'ready'
    else:
        plan['status'] = 'preview_only'
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
