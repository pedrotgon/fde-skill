"""Observed failure regressions across readers, metadata and JSON outputs."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest
from unittest import mock
from types import SimpleNamespace

import test_pipeline as base
from test_pipeline import run

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from build_vault_index import frontmatter, markdown_files
from readers import image, media


class DataIntegrityTests(unittest.TestCase):
    setUp = base.PipelineTests.setUp
    tearDown = base.PipelineTests.tearDown
    file = base.PipelineTests.file

    def test_yaml_flow_lists_escaped_quotes_and_date_are_preserved(self):
        self.file('Nota.md', '---\ntitle: "Fonte: contrato"\ntype: sidecar\n'
                  'source: "https://example.com/chat/1#parte"\nupdated: 2026-09-30\n'
                  'projects: [Projeto A, "Projeto B"]\nareas: []\naliases: ["Alias"]\n---\nContexto útil.\n')
        output = self.root / 'index.json'
        run('build_vault_index.py', self.root, '--output', output)
        note = json.loads(output.read_text())['notes'][0]
        self.assertEqual(note['projects'], ['Projeto A', 'Projeto B'])
        self.assertEqual(note['updated'], '2026-09-30')
        self.assertEqual(note['source'], 'https://example.com/chat/1#parte')

    def test_malformed_duplicate_unsafe_or_wrongly_typed_yaml_refused(self):
        for content in ('---\ntitle: [\n---\n', '---\ntitle: A\ntitle: B\n---\n',
                        '---\nprojects: Projeto\n---\n', '---\nsource: !!python/object:test {}\n---\n',
                        '---\ntitle: sem fechamento\n'):
            with self.subTest(content=content):
                with self.assertRaises(ValueError):
                    frontmatter(content)

    def test_bad_yaml_never_replaces_existing_derived_index(self):
        path = self.file('Nota.md', '---\ntitle: Correto\n---\nconteúdo\n')
        output = self.root / 'index.json'
        run('build_vault_index.py', self.root, '--output', output)
        before = output.read_bytes()
        path.write_text('---\nprojects: texto em vez de lista\n---\n', encoding='utf-8')
        run('build_vault_index.py', self.root, '--output', output, '--replace', expected=2)
        self.assertEqual(output.read_bytes(), before)
        report = run('audit_vault.py', self.root, expected=2)
        self.assertTrue(report['errors'])

    def test_index_and_audit_refuse_overwriting_unrelated_json_and_markdown(self):
        self.file('Nota.md', '# Contexto\n')
        original = self.file('Original.json', '{"conteúdo": "não sobrescrever"}')
        before = original.read_bytes()
        run('build_vault_index.py', self.root, '--output', original, '--replace', expected=2)
        run('audit_vault.py', self.root, '--output', original, '--replace', expected=2)
        note = self.root / 'Nota.md'
        note_before = note.read_bytes()
        run('audit_vault.py', self.root, '--output', note, '--replace', expected=2)
        self.assertEqual(note.read_bytes(), note_before)
        self.assertEqual(original.read_bytes(), before)

    def test_audit_existing_output_requires_explicit_replace(self):
        self.file('Nota.md', '# Contexto\n')
        output = self.root / 'audit.json'
        run('audit_vault.py', self.root, '--output', output)
        before = output.read_bytes()
        run('audit_vault.py', self.root, '--output', output, expected=2)
        self.assertEqual(output.read_bytes(), before)
        run('audit_vault.py', self.root, '--output', output, '--replace')

    def test_traversal_error_is_not_silently_reported_as_no_notes(self):
        def failed_walk(*args, **options):
            options['onerror'](PermissionError('pasta indisponível'))
            yield None
        with mock.patch('build_vault_index.os.walk', side_effect=failed_walk):
            with self.assertRaises(PermissionError):
                list(markdown_files(self.root))

    def test_beyond_end_cursor_is_error_not_complete_read(self):
        path = self.file('Texto.txt', 'uma linha\n')
        result = run('read_file.py', path, '--start-unit', '20', expected=2)
        self.assertEqual(result['status'], 'error')

    def test_image_ocr_continuation_reconstructs_text_without_loss(self):
        process = SimpleNamespace(returncode=0, stdout='ação e conteúdo completo', stderr='')
        path = self.file('Imagem.png', 'fixture sem imagem real')
        with mock.patch.object(image.shutil, 'which', return_value='tesseract'), mock.patch.object(image.subprocess, 'run', return_value=process):
            first = image.read(path, ocr=True, max_chars=8, max_units=1)
            cursor = first['next_cursor']
            second = image.read(path, ocr=True, max_chars=100, max_units=1, **cursor)
        self.assertTrue(first['truncated'])
        self.assertEqual(first['sections'][0]['text'] + second['sections'][0]['text'], process.stdout)
        self.assertIsNone(second['next_cursor'])

    def test_speech_respects_unit_limits_and_reports_cursor(self):
        source = self.file('Audio.wav', 'fixture')
        from audio_contract import TRANSCRIPT_SCHEMA, digest
        document = dict(schema_version=TRANSCRIPT_SCHEMA, source_sha256=digest(source),
            engine='fixture', model='fixture', language='pt', duration_seconds=4,
            processed_entire_recording=True, segments=[dict(start_seconds=i,
                end_seconds=i+1, text=str(i), diagnostics=dict(avg_logprob=-.2,
                no_speech_prob=.1, compression_ratio=1)) for i in range(4)])
        probe = SimpleNamespace(returncode=0, stdout=json.dumps(dict(format=dict(duration='4'),
            streams=[dict(codec_type='audio')])), stderr='')
        transcript=self.root/'full-transcript.json'
        with mock.patch.object(media.speech_backends, 'transcribe', return_value=document) as backend, mock.patch.object(media.shutil, 'which', return_value='ffprobe'), mock.patch.object(media.subprocess, 'run', return_value=probe):
            first = media.read(source, max_chars=100, max_units=2, audio_transcript=transcript)
            second = media.read(source, max_chars=100, max_units=2, audio_transcript=transcript, **first['next_cursor'])
        self.assertEqual(backend.call_count, 1)
        self.assertEqual([s['text'] for s in first['sections']], ['0', '1'])
        self.assertEqual([s['text'] for s in second['sections']], ['2', '3'])
        self.assertIsNone(second['next_cursor'])

    def test_validation_missing_root_and_corrupt_note_return_json_errors(self):
        result = run('validate.py', self.root / 'ausente', expected=2)
        self.assertFalse(result['valid'])
        (self.root / 'Corrompido.md').write_bytes(b'\xff')
        result = run('validate.py', self.root, expected=2)
        self.assertFalse(result['valid'])


if __name__ == '__main__':
    unittest.main()
