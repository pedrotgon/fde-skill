"""Coverage mechanics on fictional conversations, never a semantic model evaluation."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from conversation_review import RECEIPT, NOTE_RECEIPT, commit_review, digest, finish, plan, revise_notes
from source_delta import commit as legacy_commit


class ConversationReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='fde-conversation-')
        self.root = Path(self.temp.name)
        self.source = self.root / 'Conversa.txt'
        self.state = self.root / 'estado.json'
        self.note = self.root / 'Nota.md'
        self.source.write_text('Usuário: prazo terça.\nUsuário: corrigindo, sexta.\n')
        self.note.write_text('Prazo corrigido para sexta; fonte: linha 2.\n')
        self.sequence = 0

    def tearDown(self):
        self.temp.cleanup()

    def planned(self, **options):
        return plan(self.source, 'c1', self.state, **options)

    def receipt(self, batch):
        self.sequence += 1
        receipt = {'schema_version': RECEIPT, 'plan_id': batch['plan']['plan_id'],
            'reviewed_sections': batch['required_sections'], 'summary': 'Registro fictício conferido.',
            'uncertainties': [], 'conflicts': [], 'source_gaps': [],
            'disposition': 'notes_updated',
            'notes': [{'path': str(self.note), 'sha256': digest(self.note.read_bytes()),
                       'locator': 'linha 1 a 2 da conversa'}]}
        path = self.root / f'revisao-{self.sequence}.json'
        path.write_text(json.dumps(receipt))
        return path

    def test_full_ordered_reconstruction_with_utf8_and_small_batches(self):
        self.source.write_text('ação ' * 12 + '\nCorreção: sexta.\n')
        chunks = []
        for _ in range(100):
            batch = self.planned(max_chars=9, max_units=1)
            if batch['plan']['status'] == 'unchanged':
                break
            chunks.extend(s['text'] for s in batch['plan']['sections'])
            commit_review(batch['plan'], self.state, self.receipt(batch))
        self.assertEqual(''.join(chunks), self.source.read_text())
        self.assertEqual(finish(self.source, 'c1', self.state)['status'], 'coverage_complete')
        self.assertEqual(finish(self.source, 'c1', self.state)['semantic_verification'], 'declared_not_proven')

    def test_partial_review_cannot_finish(self):
        batch = self.planned(max_units=1)
        commit_review(batch['plan'], self.state, self.receipt(batch))
        with self.assertRaisesRegex(ValueError, 'pendentes'):
            finish(self.source, 'c1', self.state)

    def test_missing_or_reordered_section_receipt_never_advances(self):
        batch = self.planned()
        path = self.receipt(batch)
        receipt = json.loads(path.read_text())
        receipt['reviewed_sections'].reverse()
        path.write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError, 'Seções'):
            commit_review(batch['plan'], self.state, path)
        self.assertFalse(self.state.exists())
        with self.assertRaisesRegex(ValueError, 'ausente'):
            commit_review(batch['plan'], self.state, self.root / 'inexistente.json')

    def test_legacy_cursor_or_duplicate_commit_cannot_skip_review(self):
        batch = self.planned(max_units=1)
        legacy_commit(batch['plan'], self.state)
        with self.assertRaisesRegex(ValueError, 'sem registro'):
            self.planned()
        self.state.unlink()
        batch = self.planned()
        path = self.receipt(batch)
        commit_review(batch['plan'], self.state, path)
        with self.assertRaisesRegex(ValueError, 'Checkpoint mudou'):
            commit_review(batch['plan'], self.state, path)

    def test_notes_are_verified_at_commit_and_finish(self):
        batch = self.planned()
        path = self.receipt(batch)
        self.note.write_text('Nota alterada sem conferência.')
        with self.assertRaisesRegex(ValueError, 'Nota ausente ou alterada'):
            commit_review(batch['plan'], self.state, path)
        self.assertFalse(self.state.exists())
        path = self.receipt(batch)
        commit_review(batch['plan'], self.state, path)
        self.note.write_text('Outra alteração.')
        with self.assertRaisesRegex(ValueError, 'Nota mudou'):
            finish(self.source, 'c1', self.state)

    def test_source_append_requires_next_batch_and_changed_prefix_blocks(self):
        batch = self.planned()
        commit_review(batch['plan'], self.state, self.receipt(batch))
        with self.source.open('a') as handle:
            handle.write('Nova decisão.\n')
        with self.assertRaisesRegex(ValueError, 'Fonte alterada'):
            finish(self.source, 'c1', self.state)
        batch = self.planned()
        self.assertEqual(batch['plan']['sections'][0]['text'], 'Nova decisão.\n')
        commit_review(batch['plan'], self.state, self.receipt(batch))
        self.source.write_text('Fonte substituída.')
        self.assertEqual(self.planned()['plan']['status'], 'changed')

    def test_registered_source_gap_blocks_full_coverage_and_receipt_tamper_blocks(self):
        batch = self.planned()
        path = self.receipt(batch)
        receipt = json.loads(path.read_text())
        receipt['source_gaps'] = ['Saída original truncada.']
        path.write_text(json.dumps(receipt))
        commit_review(batch['plan'], self.state, path)
        with self.assertRaisesRegex(ValueError, 'lacunas'):
            finish(self.source, 'c1', self.state)
        receipt['source_gaps'] = []
        path.write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError, 'Registro de revisão'):
            finish(self.source, 'c1', self.state)

    def test_discard_requires_reason_and_latest_note_revision_is_tracked(self):
        batch = self.planned(max_units=1)
        path = self.receipt(batch)
        receipt = json.loads(path.read_text())
        receipt.update(disposition='no_relevant_content', notes=[])
        path.write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError, 'reason'):
            commit_review(batch['plan'], self.state, path)
        receipt['reason'] = 'Saudação fora do propósito, em cenário fictício.'
        path.write_text(json.dumps(receipt))
        commit_review(batch['plan'], self.state, path)
        self.note.write_text('Síntese atualizada e conferida com a segunda linha.')
        batch = self.planned()
        commit_review(batch['plan'], self.state, self.receipt(batch))
        self.assertEqual(finish(self.source, 'c1', self.state)['batches'], 2)

    def note_revision(self):
        batch = self.planned()
        old_receipt = self.receipt(batch)
        commit_review(batch['plan'], self.state, old_receipt)
        previous = digest(self.note.read_bytes())
        self.note.write_text('Sexta é o prazo confirmado; terça foi corrigida. Fonte: linhas 1 e 2.')
        data = dict(schema_version=NOTE_RECEIPT, source_id='c1',
                    source_sha256=digest(self.source.read_bytes()), state_sha256=digest(self.state.read_bytes()),
                    reviewer='fixture', reason='Preservar correção com sua condição.', uncertainties=[],
                    notes=[dict(path=str(self.note), previous_sha256=previous,
                                sha256=digest(self.note.read_bytes()), locator='linhas 1 e 2',
                                reason='Explicitar decisão superada.')])
        receipt = self.root / 'reconferencia.json'
        receipt.write_text(json.dumps(data))
        return receipt, old_receipt

    def test_note_revision_preserves_batches_cursor_and_old_receipt(self):
        receipt, old = self.note_revision()
        before = json.loads(self.state.read_text())
        preserved = old.read_bytes()
        result = revise_notes(self.source, 'c1', self.state, receipt)
        after = json.loads(self.state.read_text())
        self.assertEqual(result['status'], 'note_revision_recorded')
        self.assertEqual(before['processed_bytes'], after['processed_bytes'])
        self.assertEqual(before['conversation_review']['batches'], after['conversation_review']['batches'])
        self.assertEqual(old.read_bytes(), preserved)
        self.assertEqual(finish(self.source, 'c1', self.state)['status'], 'coverage_complete')
        with self.assertRaisesRegex(ValueError, 'estado atuais'):
            revise_notes(self.source, 'c1', self.state, receipt)

    def test_note_revision_blocks_source_change_without_state_write(self):
        receipt, _ = self.note_revision()
        before = self.state.read_bytes()
        self.source.write_text(self.source.read_text() + 'Nova mensagem.\n')
        with self.assertRaisesRegex(ValueError, 'Fonte alterada'):
            revise_notes(self.source, 'c1', self.state, receipt)
        self.assertEqual(self.state.read_bytes(), before)

    def test_note_revision_blocks_unregistered_note_and_wrong_previous_version(self):
        receipt, _ = self.note_revision()
        data = json.loads(receipt.read_text())
        original = copy.deepcopy(data)
        data['notes'][0]['path'] = str(self.root / 'Alheia.md')
        receipt.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'fora da cobertura'):
            revise_notes(self.source, 'c1', self.state, receipt)
        data = original
        data['notes'][0]['previous_sha256'] = '0' * 64
        receipt.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'Versão anterior'):
            revise_notes(self.source, 'c1', self.state, receipt)

    def test_note_revision_receipt_tamper_blocks_finish_and_survives_append(self):
        receipt, _ = self.note_revision()
        revise_notes(self.source, 'c1', self.state, receipt)
        with self.source.open('a') as handle:
            handle.write('Mensagem adicional.\n')
        batch = self.planned()
        commit_review(batch['plan'], self.state, self.receipt(batch))
        self.assertEqual(len(json.loads(self.state.read_text())['conversation_review']['note_reviews']), 1)
        self.assertEqual(finish(self.source, 'c1', self.state)['status'], 'coverage_complete')
        receipt.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'reconferência'):
            finish(self.source, 'c1', self.state)

    def test_note_revision_rejects_unreviewed_other_notes_and_keeps_uncertainties(self):
        receipt, _ = self.note_revision()
        extra = self.root / 'Outra.md'
        extra.write_text('Nota registrada fictícia.')
        state = json.loads(self.state.read_text())
        state['conversation_review']['notes'][str(extra)] = digest(extra.read_bytes())
        self.state.write_text(json.dumps(state))
        data = json.loads(receipt.read_text())
        data['state_sha256'] = digest(self.state.read_bytes())
        data['uncertainties'] = ['Sentido ainda pendente.']
        receipt.write_text(json.dumps(data))
        extra.write_text('Alteração sem reconferência.')
        with self.assertRaisesRegex(ValueError, 'Outra nota mudou'):
            revise_notes(self.source, 'c1', self.state, receipt)
        extra.write_text('Nota registrada fictícia.')
        revise_notes(self.source, 'c1', self.state, receipt)
        self.assertIn('Sentido ainda pendente.', finish(self.source, 'c1', self.state)['pending_items'])

    def test_corrupted_ledger_gap_is_refused_without_advancing(self):
        batch = self.planned(max_units=1)
        commit_review(batch['plan'], self.state, self.receipt(batch))
        state = json.loads(self.state.read_text())
        state['conversation_review']['batches'][0]['start'] = 2
        self.state.write_text(json.dumps(state))
        before = self.state.read_bytes()
        with self.assertRaisesRegex(ValueError, 'Lacuna'):
            self.planned()
        self.assertEqual(before, self.state.read_bytes())


if __name__ == '__main__':
    unittest.main()
