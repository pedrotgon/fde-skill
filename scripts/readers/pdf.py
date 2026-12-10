from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from .common import evidence


def _ocr_page(path, number, language):
    # No output prefix: Poppler emits the PNG to stdout, not a file named '-.png'.
    render = subprocess.run(['pdftoppm', '-f', str(number), '-l', str(number),
        '-singlefile', '-r', '140', '-scale-to', '2400', '-png', str(path)],
        capture_output=True, timeout=60, check=True)
    result = subprocess.run(['tesseract', 'stdin', 'stdout', '-l', language],
        input=render.stdout, capture_output=True, timeout=60, check=True)
    return result.stdout.decode('utf-8', 'strict')


def read(path: Path, ocr=False, ocr_language='por+eng', tables=False, layout=False, **options):
    from pypdf import PdfReader
    warnings = ['Texto extraído não comprova layout, ordem de colunas ou significado de imagens.']
    metadata = {'reader': 'pypdf', 'pages_without_text': [], 'ocr_pages': [],
                'tables_requested': tables, 'tables_observed': 0}
    table_doc = None
    try:
        with path.open('rb') as handle:
            document = PdfReader(handle, strict=False)
            if document.is_encrypted and not document.decrypt(''):
                raise ValueError('PDF protegido: forneça uma cópia desbloqueada autorizada; senha não solicitada na linha de comando')
            metadata['pages'] = len(document.pages)
            if tables:
                import pdfplumber
                table_doc = pdfplumber.open(str(path))
                warnings.append('Tabelas detectadas por geometria; confira cabeçalhos, mesclas e valores no PDF.')
            def load_page(index):
                number = index + 1
                page = document.pages[index]
                stream = page.get_contents()
                if stream is not None and len(stream.get_data()) > 32 * 1024 * 1024:
                    raise ValueError(f'Página {number}: conteúdo descomprimido acima de 32 MB')
                content = page.extract_text(extraction_mode='layout' if layout else 'plain') or ''
                method = 'text'
                if not content.strip():
                    metadata['pages_without_text'].append(number)
                    warnings.append(f'Página {number}: sem texto; página vazia ou imagem, conferir visualmente.')
                    if ocr:
                        if not (shutil.which('pdftoppm') and shutil.which('tesseract')):
                            warnings.append('OCR indisponível: requer pdftoppm, Tesseract e idiomas solicitados.')
                        else:
                            content = _ocr_page(path, number, ocr_language)
                            method = 'ocr'
                            metadata['ocr_pages'].append(number)
                if table_doc is not None:
                    found = table_doc.pages[index].extract_tables()
                    metadata['tables_observed'] += len(found)
                    for table_index, rows in enumerate(found, 1):
                        content += f'\nTabela {table_index}: ' + json.dumps(rows, ensure_ascii=False)
                return {'text': content, 'method': method}
            def units():
                for index in range(len(document.pages)):
                    yield {'locator': f'página {index + 1}', '_load': lambda i=index: load_page(i)}
            return evidence(units(), metadata=metadata, warnings=warnings, visual=True, **options)
    finally:
        if table_doc is not None:
            table_doc.close()
