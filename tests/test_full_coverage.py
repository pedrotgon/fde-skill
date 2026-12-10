"""Synthetic full-content oracles; these are not memory or LLM benchmarks."""
import json
import unittest
import test_pipeline as base
from test_pipeline import available, run, sha


class CoverageTests(unittest.TestCase):
    setUp = base.PipelineTests.setUp
    tearDown = base.PipelineTests.tearDown
    file = base.PipelineTests.file

    def read_all(self, path, max_units):
        initial = sha(path)
        cursor, sections = None, []
        for _ in range(100):
            args = ['--max-units', max_units, '--max-chars', 10000]
            if cursor:
                args += ['--start-unit', cursor['start_unit'], '--start-char', cursor['start_char'],
                         '--expected-version', cursor['source_version']]
            result = run('read_file.py', path, *args)
            self.assertTrue(result['source_unchanged'])
            sections.extend(result['sections'])
            cursor = result['next_cursor']
            if cursor is None:
                self.assertEqual(initial, sha(path))
                return sections
        self.fail('Leitura não terminou em 100 lotes')

    def test_text_2000_lines_exact_reconstruction(self):
        expected = ''.join(f'{i:04d}: Ação e informação verificável, conteúdo de referência.\n' for i in range(2000))
        path = self.file('texto.txt', expected)
        self.assertEqual(''.join(s['text'] for s in self.read_all(path, 500)), expected)

    @unittest.skipUnless(available('openpyxl'), 'openpyxl ausente')
    def test_xlsx_1000_rows_exact_reconstruction(self):
        from openpyxl import Workbook
        path = self.root / 'mil.xlsx'; book = Workbook()
        for i in range(1, 1001): book.active.append([i, f'linha {i}'])
        book.save(path)
        sections = self.read_all(path, 250)
        # A row can be split by max_chars: reconstruct each unit before parsing.
        rebuilt = {}
        for s in sections: rebuilt[s['unit']] = rebuilt.get(s['unit'], '') + s['text']
        actual = [[c['value'] for c in json.loads(t)] for t in rebuilt.values()]
        self.assertEqual(actual, [[i, f'linha {i}'] for i in range(1, 1001)])

    @unittest.skipUnless(available('pypdf') and available('reportlab'), 'PDF dependências ausentes')
    def test_pdf_100_pages_all_markers_in_order(self):
        from reportlab.pdfgen.canvas import Canvas
        path = self.root / 'cem.pdf'; canvas = Canvas(str(path))
        for i in range(1, 101):
            canvas.drawString(50, 700, f'FDE-PAGINA-{i:04d}'); canvas.showPage()
        canvas.save()
        sections = self.read_all(path, 25)
        self.assertEqual([s['text'].strip() for s in sections],
                         [f'FDE-PAGINA-{i:04d}' for i in range(1, 101)])
        self.assertEqual([s['locator'] for s in sections], [f'página {i}' for i in range(1, 101)])
