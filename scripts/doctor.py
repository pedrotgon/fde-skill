#!/usr/bin/env python3
"""Report the capabilities actually implemented by the bundled readers."""
from __future__ import annotations
import importlib.util
import json
import platform
import shutil
import sys

CAPABILITIES = {
    'inventory_text_csv_docx': ([], []),
    'vault_metadata': (['yaml'], []),
    'pdf_text': (['pypdf'], []),
    'pdf_tables': (['pypdf', 'pdfplumber'], []),
    'xlsx_xlsm': (['openpyxl'], []),
    'pptx_text': ([], []),
    'image_metadata': (['PIL'], []),
    'pdf_ocr': (['pypdf'], ['pdftoppm', 'tesseract']),
    'media_metadata': ([], ['ffprobe']),
    'video_frames': ([], ['ffmpeg']),
    'speech': (['faster_whisper'], ['ffmpeg', 'ffprobe']),
    'speech_mlx_whisper': (['mlx_whisper'], ['ffmpeg', 'ffprobe']),
    'speech_mlx_qwen': (['mlx_audio'], ['ffmpeg', 'ffprobe']),
}


def main():
    from audio_policy import host, profile
    info = host()
    try:
        selected, audio_error = profile(info=info), None
    except ValueError as error:
        selected, audio_error = None, str(error)
    capabilities = {}
    for name, (modules, commands) in CAPABILITIES.items():
        if name.startswith('speech') and ((selected == 'macbook' and name == 'speech')
                or (selected == 'portable' and name != 'speech') or selected is None):
            continue
        missing_python = [m for m in modules if importlib.util.find_spec(m) is None]
        missing_commands = [c for c in commands if shutil.which(c) is None]
        capabilities[name] = {'ready': not (missing_python or missing_commands),
            'missing_python': missing_python, 'missing_commands': missing_commands}
    print(json.dumps({'schema_version': 'fde-doctor-2', 'read_only': True,
        'platform': platform.system(), 'python': platform.python_version(),
        'audio_host': info, 'audio_profile': selected, 'audio_error': audio_error,
        'python_executable': sys.executable, 'python_recommended': sys.version_info >= (3, 10),
        'available_installers': [c for c in ('uv', 'brew', 'winget', 'choco', 'apt-get') if shutil.which(c)],
        'capabilities': capabilities,
        'limits': ['Speech requer também um modelo local; presença da biblioteca não confirma o modelo.',
                   'OCR requer idiomas instalados; conferir tesseract --list-langs.',
                   'Nenhuma conexão com Drive/Notion é criada por este diagnóstico.']}, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
