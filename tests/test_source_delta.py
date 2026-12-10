"""Technical incremental ingestion tests. No model or live client data."""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from source_delta import make_plan, commit


class SourceDeltaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='fde-delta-')
        self.root = Path(self.temp.name)
        self.source = self.root / 'Chat.md'
        self.state = self.root / 'checkpoint.json'

    def tearDown(self):
        self.temp.cleanup()

    def plan(self, **options):
        return make_plan(self.source, 'chat-123', self.state, **options)

    def test_plan_is_read_only_and_restart_before_commit_repeats_unprocessed_batch(self):
        self.source.write_text('Primeira decisão.\nCorreção intermediária.\n', encoding='utf-8')
        before = self.source.read_bytes()
        first = self.plan(max_units=1)
        repeated = self.plan(max_units=1)
        self.assertEqual(first, repeated)
        self.assertFalse(self.state.exists())
        self.assertEqual(self.source.read_bytes(), before)
        self.assertTrue(first['has_more'])
        self.assertEqual(first['sections'][0]['locator'], 'linha 1')

    def test_initial_full_capture_then_append_only_reads_new_content(self):
        original = 'Usuário: preservar a fonte.\nIA: sugestão não confirmada.\n'
        self.source.write_text(original, encoding='utf-8')
        plan = self.plan()
        commit(plan, self.state)
        self.assertEqual(self.plan()['status'], 'unchanged')
        addition = 'Usuário: corrigindo, continuar o trabalho.\n'
        self.source.write_text(original + addition, encoding='utf-8')
        next_plan = self.plan()
        self.assertEqual(''.join(s['text'] for s in next_plan['sections']), addition)
        self.assertEqual(next_plan['sections'][0]['locator'], 'linha 3')
        self.assertIn('preservar a fonte', next_plan['context'][0]['text'])
        commit(next_plan, self.state)
        self.assertEqual(self.plan()['status'], 'unchanged')
        self.assertEqual(self.source.read_text(encoding='utf-8'), original + addition)

    def test_exact_reconstruction_with_utf8_bom_and_long_lines(self):
        text = 'ação ' * 9 + '\r\nsegunda linha sem quebra'
        self.source.write_bytes(b'\xef\xbb\xbf' + text.encode('utf-8'))
        before = self.source.read_bytes()
        pieces = []
        for _ in range(100):
            plan = self.plan(max_chars=7, max_units=1)
            pieces.extend(section['text'] for section in plan['sections'])
            if plan['status'] == 'unchanged':
                break
            commit(plan, self.state)
        else:
            self.fail('Leitura incremental não terminou')
        self.assertEqual(''.join(pieces), text)
        self.assertEqual(json.loads(self.state.read_text())['processed_bytes'], len(before))
        self.assertEqual(self.source.read_bytes(), before)

    def test_append_inside_last_unterminated_line_keeps_exact_cursor(self):
        self.source.write_text('Decisão: preparar', encoding='utf-8')
        commit(self.plan(), self.state)
        self.source.write_text('Decisão: preparar protótipo\n', encoding='utf-8')
        plan = self.plan()
        self.assertEqual(plan['sections'][0]['text'], ' protótipo\n')
        self.assertEqual(plan['sections'][0]['char_start'], len('Decisão: preparar'))

    def test_changed_or_shortened_processed_prefix_does_not_advance_state(self):
        self.source.write_text('Antigo compromisso.\n', encoding='utf-8')
        commit(self.plan(), self.state)
        before = self.state.read_bytes()
        for changed in ['Novo compromisso.\n', 'Antigo']:
            self.source.write_text(changed, encoding='utf-8')
            plan = self.plan()
            self.assertEqual(plan['status'], 'changed')
            self.assertIsNone(plan['proposed_checkpoint'])
            with self.assertRaises(ValueError):
                commit(plan, self.state)
            self.assertEqual(self.state.read_bytes(), before)
        refreshed = self.plan(restart=True)
        self.assertEqual(''.join(s['text'] for s in refreshed['sections']), 'Antigo')
        commit(refreshed, self.state)
        self.assertEqual(self.plan()['status'], 'unchanged')

    def test_source_changed_after_plan_refuses_commit(self):
        self.source.write_text('primeiro\n', encoding='utf-8')
        plan = self.plan()
        self.source.write_text('primeiro\nacréscimo\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Fonte mudou'):
            commit(plan, self.state)
        self.assertFalse(self.state.exists())

    def test_state_change_duplicate_commit_and_wrong_identity_are_refused(self):
        self.source.write_text('conteúdo', encoding='utf-8')
        plan = self.plan()
        commit(plan, self.state)
        before = self.state.read_bytes()
        with self.assertRaisesRegex(ValueError, 'Checkpoint mudou'):
            commit(plan, self.state)
        with self.assertRaisesRegex(ValueError, 'outra fonte'):
            make_plan(self.source, 'chat-outra-fonte', self.state)
        self.assertEqual(self.state.read_bytes(), before)

    def test_plan_tampering_and_state_pointing_to_source_are_refused(self):
        self.source.write_text('não alterar', encoding='utf-8')
        plan = copy.deepcopy(self.plan())
        plan['sections'][0]['text'] = 'falso'
        with self.assertRaisesRegex(ValueError, 'alterado'):
            commit(plan, self.state)
        with self.assertRaisesRegex(ValueError, 'separado'):
            make_plan(self.source, 'chat-123', self.source)
        self.assertEqual(self.source.read_text(encoding='utf-8'), 'não alterar')

    def test_corrupt_text_and_state_do_not_turn_into_empty_success(self):
        self.source.write_bytes(b'corrompido\xff')
        with self.assertRaises(UnicodeError):
            self.plan()
        self.source.write_text('válido', encoding='utf-8')
        self.state.write_text('{', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.plan()

    def test_relocated_export_with_same_id_reuses_confirmed_prefix(self):
        self.source.write_text('versão preservada\n', encoding='utf-8')
        commit(self.plan(), self.state)
        moved = self.root / 'Outro caminho.md'
        self.source.rename(moved)
        with moved.open('a', encoding='utf-8') as handle:
            handle.write('novo trecho\n')
        plan = make_plan(moved, 'chat-123', self.state)
        self.assertEqual(plan['sections'][0]['text'], 'novo trecho\n')

    def test_fresh_cli_processes_capture_commit_append_and_recover_note(self):
        scripts = Path(__file__).resolve().parents[1] / 'scripts'
        def run(script, *args):
            process = subprocess.run([sys.executable, '-B', str(scripts / script), *map(str, args)],
                                     capture_output=True, text=True, timeout=30, cwd=self.root)
            self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
            return json.loads(process.stdout)
        self.source.write_text('Usuário: a entrega será um protótipo.\n', encoding='utf-8')
        plan = run('source_delta.py', 'plan', self.source, '--source-id', 'chat-123', '--state', self.state)
        plan_path = self.root / 'lote.json'
        plan_path.write_text(json.dumps(plan, ensure_ascii=False), encoding='utf-8')
        vault = self.root / 'Vault'
        vault.mkdir()
        card = vault / 'Protótipo.md'
        # Synthetic agent output. This verifies plumbing, never model understanding.
        card.write_text(f'---\ntype: sidecar\nsource: "{self.source}"\nsource_locator: "linha 1"\n'
                        'source_id: chat-123\n---\nDecisão: entregar protótipo.\n', encoding='utf-8')
        run('source_delta.py', 'commit', plan_path, '--state', self.state, '--confirm-processed')
        with self.source.open('a', encoding='utf-8') as handle:
            handle.write('Usuário: conferir tolerância antes da fabricação.\n')
        updated = run('source_delta.py', 'plan', self.source, '--source-id', 'chat-123', '--state', self.state)
        self.assertEqual(updated['sections'][0]['locator'], 'linha 2')
        self.assertNotIn('entrega será', ''.join(s['text'] for s in updated['sections']))
        with card.open('a', encoding='utf-8') as handle:
            handle.write('Pendência: conferir tolerância, fonte linha 2.\n')
        plan_path.write_text(json.dumps(updated, ensure_ascii=False), encoding='utf-8')
        run('source_delta.py', 'commit', plan_path, '--state', self.state, '--confirm-processed')
        run('build_vault_index.py', vault)
        found = run('search_vault.py', vault, 'tolerância')
        self.assertEqual(found['results'][0]['path'], 'Protótipo.md')
        self.assertEqual(run('source_delta.py', 'plan', self.source, '--source-id', 'chat-123', '--state', self.state)['status'], 'unchanged')

    @unittest.skipIf(os.name == 'nt', 'Symlinks exigem privilégios Windows')
    def test_source_and_state_symlinks_refused(self):
        external = self.root / 'Externo.md'
        external.write_text('fonte protegida', encoding='utf-8')
        self.source.symlink_to(external)
        with self.assertRaises(ValueError):
            self.plan()
        self.source.unlink()
        self.source.write_text('regular', encoding='utf-8')
        self.state.symlink_to(external)
        with self.assertRaises(ValueError):
            self.plan()
        self.assertEqual(external.read_text(), 'fonte protegida')


if __name__ == '__main__':
    unittest.main()
