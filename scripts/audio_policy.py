"""Explicit local ASR choices, pinned weights and host gates; no network."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import platform
import subprocess

CATALOG = Path(__file__).resolve().parents[1] / 'assets/audio-models.json'
REGISTRY = Path.home() / '.local/share/fde/audio-models.json'
PROFILES = {'macbook': ('mlx-whisper-turbo', 'mlx-qwen3-asr-1.7b'),
            'portable': ('portable-whisper-small',)}


def host():
    name, memory = '', 0
    if platform.system() == 'Darwin':
        try:
            name = subprocess.check_output(['sysctl', '-n', 'machdep.cpu.brand_string'], text=True, timeout=5).strip()
            memory = int(subprocess.check_output(['sysctl', '-n', 'hw.memsize'], text=True, timeout=5))
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    return dict(system=platform.system(), machine=platform.machine(), processor=name, memory_bytes=memory)


def profile(requested='auto', info=None):
    info = host() if info is None else info
    is_m5 = info['system'] == 'Darwin' and info['machine'] == 'arm64' and info['processor'].startswith('Apple M5')
    selected = 'macbook' if is_m5 else 'portable'
    if requested not in {'auto', selected}:
        raise ValueError('Perfil incompatível com o equipamento; M5 aceita somente Turbo e Qwen via MLX')
    if selected == 'macbook' and info['memory_bytes'] < 12 * 1024**3:
        raise ValueError('Memória insuficiente para o perfil M5; não trocar silenciosamente de motor')
    return selected


def choice(selected, option='primary'):
    if option not in {'primary', 'fallback'}:
        raise ValueError('Opção de áudio inválida')
    models = PROFILES[selected]
    if option == 'fallback' and len(models) == 1:
        raise ValueError('Perfil portátil possui somente Faster-Whisper Small')
    return models[option == 'fallback']


def file_hash(path, expected):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError('Modelo exige arquivos regulares, sem symlink: ' + str(path))
    value = hashlib.sha256() if len(expected) == 64 else hashlib.sha1()
    if len(expected) == 40:
        value.update(f'blob {path.stat().st_size}\0'.encode())
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            value.update(chunk)
    return value.hexdigest()


def verify_model(identifier, registry=REGISTRY):
    registry = Path(registry).expanduser().absolute()
    if registry.is_symlink() or not registry.is_file():
        raise ValueError('Registro local de modelos ausente; execute speech_models.py prepare')
    data = json.loads(registry.read_text())
    if data.get('schema_version') != 'fde-audio-models-1':
        raise ValueError('Registro de modelos incompatível')
    entry = data.get('models', {}).get(identifier)
    return verify_entry(identifier, entry)


def verify_entry(identifier, entry):
    """Validate a prepared model before its registry can be published."""
    spec = json.loads(CATALOG.read_text())['models'].get(identifier)
    if not spec or not isinstance(entry, dict) or entry.get('revision') != spec['revision'] or entry.get('repo') != spec['repo']:
        raise ValueError('Modelo/revisão fora das opções autorizadas: ' + identifier)
    directory = Path(entry['path'])
    if not directory.is_absolute() or directory.is_symlink() or not directory.is_dir():
        raise ValueError('Diretório de modelo inválido')
    for filename, expected in spec['files'].items():
        if file_hash(directory / filename, expected) != expected:
            raise ValueError('Modelo incompleto ou corrompido: ' + filename)
    for path in directory.rglob('*'):
        if '.cache' in path.relative_to(directory).parts:
            continue
        if path.is_symlink() or path.is_file() and path.relative_to(directory).as_posix() not in spec['files']:
            raise ValueError('Arquivo extra no modelo: ' + str(path))
    for filename in spec['files']:
        if filename.endswith('.json'):
            contents = json.loads((directory / filename).read_text())
            if 'auto_map' in contents:
                raise ValueError('Código remoto não é permitido para transcrição')
    return {**spec, 'id': identifier, 'path': str(directory)}
