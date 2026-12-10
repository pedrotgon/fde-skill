from __future__ import annotations

import json
import posixpath
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

from .common import evidence

MEMBER_LIMIT = 32 * 1024 * 1024
TOTAL_LIMIT = 256 * 1024 * 1024


def check_archive(archive):
    infos = archive.infolist()
    if len(infos) > 20000 or sum(i.file_size for i in infos) > TOTAL_LIMIT:
        raise ValueError("Arquivo Office excede o limite de expansão seguro (256 MB/20.000 partes)")
    if len({i.filename for i in infos}) != len(infos):
        raise ValueError("Arquivo Office contém partes com nomes duplicados")
    if any(i.file_size > MEMBER_LIMIT for i in infos if i.filename.endswith('.xml')):
        raise ValueError("Parte XML acima de 32 MB; use seleção/exportação menor")


def xml(archive, name):
    data = archive.read(name)
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
        raise ValueError("Declaração XML externa não permitida")
    return ET.fromstring(data)


def tag(node):
    return node.tag.rsplit('}', 1)[-1]


def words(node):
    parts = []
    def visit(n):
        kind = tag(n)
        if kind == 't':
            parts.append(n.text or '')
        elif kind == 'tab':
            parts.append('\t')
        elif kind in {'br', 'cr'}:
            parts.append('\n')
        else:
            for child in n:
                visit(child)
            if kind == 'p':
                parts.append('\n')
    visit(node)
    return ''.join(parts).rstrip('\n')


def docx_units(root, prefix='corpo'):
    paragraph, table = 0, 0
    body = next((n for n in root if tag(n) == 'body'), root)
    for block in body:
        if tag(block) == 'p':
            paragraph += 1
            yield {'locator': f'{prefix}, parágrafo {paragraph}', 'text': words(block)}
        elif tag(block) == 'tbl':
            table += 1
            for row_id, row in enumerate((n for n in block if tag(n) == 'tr'), 1):
                cells = [words(n) for n in row if tag(n) == 'tc']
                yield {'locator': f'{prefix}, tabela {table}, linha {row_id}',
                       'text': json.dumps(cells, ensure_ascii=False)}
        elif tag(block) in {'sdt', 'sdtContent'}:
            yield from docx_units(block, prefix + ', bloco estruturado')


def read_docx(archive, **options):
    names = set(archive.namelist())
    root = xml(archive, 'word/document.xml')
    warnings = ['Paginação, layout, células mescladas e objetos visuais exigem conferência no documento.']
    revisions = any(tag(n) in {'ins', 'del', 'moveFrom', 'moveTo'} for n in root.iter())
    if revisions:
        warnings.append('Há revisões: texto inserido pode aparecer; exclusões não representam a versão final aprovada.')
    auxiliary = sorted(n for n in names if re.fullmatch(r'word/(header\d+|footer\d+|footnotes|endnotes|comments)\.xml', n))
    def units():
        yield from docx_units(root)
        for name in auxiliary:
            part = xml(archive, name)
            if name.endswith(('footnotes.xml', 'endnotes.xml', 'comments.xml')):
                for item in part:
                    ident = next((v for k, v in item.attrib.items() if k.endswith('}id')), '?')
                    yield {'locator': f'{name}, item {ident}', 'text': words(item)}
            else:
                yield from docx_units(part, name)
    return evidence(units(), metadata={'reader': 'OpenXML', 'tracked_changes': revisions,
        'auxiliary_parts': auxiliary, 'embedded_media': sum('/media/' in n for n in names)},
        warnings=warnings, visual=True, **options)


def read_xlsx(path, sheet=None, max_columns=256, **options):
    try:
        from openpyxl import load_workbook
    except ImportError as error:
        raise ImportError('openpyxl ausente; use setup.py documents no ambiente isolado') from error
    workbook = load_workbook(path, read_only=True, data_only=False, keep_links=False)
    cached = None
    try:
        cached = load_workbook(path, read_only=True, data_only=True, keep_links=False)
        selected = [workbook[sheet]] if sheet else workbook.worksheets
        metadata = {'reader': 'openpyxl', 'sheets': [
            {'name': ws.title, 'state': ws.sheet_state, 'declared_rows': ws.max_row,
             'declared_columns': ws.max_column} for ws in workbook.worksheets],
            'selection': sheet, 'max_columns': max_columns, 'formulas_observed': 0}
        warnings = ['Fórmulas não são executadas. Valores em cache podem faltar ou estar desatualizados.',
                    'Gráficos, estilos, comentários e regras visuais não estão incluídos na extração.']
        if path.suffix.lower() == '.xlsm':
            warnings.append('Macros presentes no formato XLSM não são executadas.')
        clipped = [ws.title for ws in selected if (ws.max_column or 0) > max_columns]
        if clipped:
            warnings.append(f'Colunas após {max_columns} omitidas em {clipped}; aumente --max-columns para cobrir.')
        metadata['columns_omitted'] = clipped
        def units():
            for ws in selected:
                values_ws = cached[ws.title]
                # Some exporters publish incorrect dimensions; stream actual XML rows.
                ws.reset_dimensions()
                values_ws.reset_dimensions()
                rows = ws.iter_rows()
                values = values_ws.iter_rows()
                for row_id, (row, value_row) in enumerate(zip(rows, values), 1):
                    # Declared dimensions can understate the real data extent.
                    if any(c.value is not None for c in row[max_columns:]) and ws.title not in clipped:
                        clipped.append(ws.title)
                        warnings.append(f'Colunas após {max_columns} omitidas em {ws.title}; aumente --max-columns para cobrir.')
                    cells = []
                    for cell, value_cell in zip(row[:max_columns], value_row[:max_columns]):
                        if cell.value is None:
                            continue
                        item = {'cell': cell.coordinate, 'type': cell.data_type}
                        if cell.data_type == 'f':
                            metadata['formulas_observed'] += 1
                            formula = cell.value if isinstance(cell.value, str) else getattr(cell.value, 'text', None)
                            item.update(formula=formula, cached_value=value_cell.value)
                            if not isinstance(cell.value, str):
                                item['formula_type'] = type(cell.value).__name__
                                item['formula_range'] = getattr(cell.value, 'ref', None)
                        else:
                            item['value'] = cell.value
                        cells.append(item)
                    yield {'locator': f'aba {ws.title}, linha {row_id}',
                           'text': json.dumps(cells, ensure_ascii=False, default=str)}
        return evidence(units(), metadata=metadata, warnings=warnings, visual=True, **options)
    finally:
        workbook.close()
        if cached is not None:
            cached.close()


def read_pptx(archive, **options):
    names = set(archive.namelist())
    rels = {}
    relname = 'ppt/_rels/presentation.xml.rels'
    if relname in names:
        for item in xml(archive, relname):
            if item.attrib.get('TargetMode') != 'External':
                target = item.attrib.get('Target', '')
                rels[item.attrib.get('Id')] = (target.lstrip('/') if target.startswith('/') else
                    posixpath.normpath(posixpath.join('ppt', target)))
    slides = []
    if 'ppt/presentation.xml' in names:
        for item in xml(archive, 'ppt/presentation.xml').iter():
            if tag(item) == 'sldId':
                rid = next((v for k, v in item.attrib.items() if k.endswith('}id')), None)
                if rid in rels:
                    slides.append(rels[rid])
    if not slides:
        slides = sorted((n for n in names if re.fullmatch(r'ppt/slides/slide\d+\.xml', n)),
                        key=lambda n: int(re.search(r'(\d+)\.xml$', n).group(1)))
    def units():
        for index, name in enumerate(slides, 1):
            root = xml(archive, name)
            paragraphs = [words(n) for n in root.iter() if tag(n) == 'p']
            yield {'locator': f'slide {index}', 'text': '\n'.join(paragraphs) or words(root)}
    return evidence(units(), metadata={'slides': len(slides)}, visual=True,
        warnings=['Notas do apresentador, gráficos e elementos visuais exigem leitura separada.'], **options)


def read(path: Path, **options):
    with ZipFile(path) as archive:
        check_archive(archive)
        if path.suffix.lower() in {'.xlsx', '.xlsm'}:
            return read_xlsx(path, **options)
        if path.suffix.lower() == '.docx':
            return read_docx(archive, **options)
        return read_pptx(archive, **options)
