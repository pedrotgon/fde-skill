from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import acervo
from read_file import parser, extract


class AcervoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        self.root = self.base / 'files'
        self.root.mkdir()
        self.source = self.root / 'example.txt'
        self.source.write_text('Primeira linha de contexto.\nSegunda linha de contexto.\n')
        self.state = self.base / 'state.json'
        acervo.init(self.state, [self.root])

    def tearDown(self):
        self.temp.cleanup()

    def discover(self):
        while acervo.load(self.state)[0]['queue']:
            acervo.discover(self.state, 1)

    def read_all(self):
        while True:
            result = acervo.read_one(self.state, self.source, chars=10, units=1)
            if result['status'] != 'partial':
                return result

    def test_discovery_resume_and_read_all_not_analysis(self):
        first = acervo.discover(self.state, 1)
        self.assertFalse(first['discovery_finished'])
        self.discover()
        self.assertTrue(acervo.report(acervo.load(self.state)[0])['coverage_complete'])
        self.read_all()
        data = acervo.load(self.state)[0]
        item = data['files'][str(self.source)]
        self.assertEqual(item['analysis_status'], 'not_analyzed')
        self.assertGreater(len(item['evidence']), 1)
        import json
        content = ''.join(section['text'] for entry in item['evidence']
                          for section in json.loads(Path(entry['path']).read_text())['sections'])
        self.assertEqual(content, self.source.read_text())
        with self.assertRaises(ValueError): acervo.eligible(self.state, self.source)

    def test_receipt_requires_analysis_notes_and_current_version(self):
        self.discover()
        with self.assertRaises(ValueError): acervo.analyze(self.state, self.source, [], True)
        self.read_all()
        note = self.base / 'decision.md'
        note.write_text('Contexto interpretado e decisão relacionada à fonte.')
        with self.assertRaises(ValueError): acervo.analyze(self.state, self.source, [note])
        acervo.analyze(self.state, self.source, [note], True, True)
        self.assertTrue(acervo.eligible(self.state, self.source)['eligible'])
        note.write_text('Conteúdo modificado depois da confirmação.')
        with self.assertRaises(ValueError): acervo.eligible(self.state, self.source)
        acervo.analyze(self.state, self.source, [note], True, True)
        self.source.write_text('Nova versão da fonte.')
        with self.assertRaises(ValueError): acervo.eligible(self.state, self.source)
        acervo.refresh(self.state)
        self.discover()
        item = acervo.load(self.state)[0]['files'][str(self.source)]
        self.assertEqual(item['evidence'], [])
        self.assertEqual(item['status'], 'pending_read')

    def test_large_file_not_opened_and_explicit(self):
        with self.source.open('wb') as f: f.truncate(acervo.LIMIT + 1)
        self.discover()
        result = acervo.read_one(self.state, self.source)
        self.assertEqual(result['pending'][0]['label'], 'NÃO ANALISADO')
        self.assertFalse(acervo.load(self.state)[0]['files'][str(self.source)]['content_read'])
        args = parser().parse_args([str(self.source)])
        result = extract(args)
        self.assertEqual(result['status'], 'not_analyzed_size')
        self.assertEqual(result['sections'], [])
        self.assertFalse(result['content_read'])

    def test_source_change_during_continuation(self):
        self.discover()
        acervo.read_one(self.state, self.source, chars=4)
        self.source.write_text('Fonte modificada.')
        self.assertIn('changed', acervo.read_one(self.state, self.source)['states'])
        with self.assertRaises(ValueError): acervo.eligible(self.state, self.source)

    def test_symlink_excluded_and_output_inside_scope_refused(self):
        (self.root / 'alias').symlink_to(self.source)
        self.discover()
        self.assertFalse(acervo.report(acervo.load(self.state)[0])['coverage_complete'])
        with self.assertRaises(ValueError): acervo.init(self.root / 'state.json', [self.root])

    def test_unsupported_never_eligible(self):
        unknown = self.root / 'opaque.xyz'
        unknown.write_bytes(b'unknown content')
        self.discover()
        result = acervo.read_one(self.state, unknown)
        self.assertEqual(result['status'], 'unsupported')
        with self.assertRaises(ValueError): acervo.eligible(self.state, unknown)

    def test_visual_warning_requires_review_and_report_checks_notes(self):
        self.discover()
        self.read_all()
        data, before = acervo.load(self.state)
        data['files'][str(self.source)]['review_required'] = True
        acervo.save(self.state, data, before)
        note = self.base / 'review.md'
        note.write_text('Resultado da conferência da fonte e notas.')
        with self.assertRaises(ValueError): acervo.analyze(self.state, self.source, [note], True)
        acervo.analyze(self.state, self.source, [note], True, True)
        note.write_text('Nota alterada.')
        result = acervo.report(acervo.load(self.state)[0])
        self.assertFalse(result['analysis_complete'])
        self.assertEqual(result['pending'][0]['label'], 'NÃO ANALISADO')

    def test_technical_folder_is_inventoried_not_silently_excluded(self):
        folder=self.root/'node_modules';folder.mkdir()
        generated=folder/'library.txt';generated.write_text('Biblioteca com possível modificação local.')
        self.discover()
        data=acervo.load(self.state)[0]
        item=data['files'][str(generated)]
        self.assertTrue(item['technical_candidate'])
        self.assertEqual(item['status'],'pending_read')
        self.assertEqual(data['excluded'],[])

    def test_recreatable_requires_confirmation_and_does_not_release_inbox(self):
        self.discover()
        with self.assertRaises(ValueError):acervo.classify(self.state,self.source,'recreatable','Nome apenas')
        acervo.classify(self.state,self.source,'recreatable','Origem e reconstrução verificadas',True)
        with self.assertRaises(ValueError):acervo.read_one(self.state,self.source)
        with self.assertRaises(ValueError):acervo.eligible(self.state,self.source)
        report=acervo.report(acervo.load(self.state)[0])
        self.assertTrue(report['coverage_complete'])
        self.assertFalse(report['analysis_complete'])
        self.assertEqual(len(report['read_exclusions']),1)
        acervo.classify(self.state,self.source,'personal','Rascunho necessário identificado')
        self.assertEqual(acervo.read_one(self.state,self.source)['status'],'extracted')

    def test_changed_recreatable_source_reopens_and_new_files_not_excluded(self):
        self.discover()
        acervo.classify(self.state,self.root,'recreatable','Cópias reconstruíveis conferidas',True)
        self.source.write_text('Agora contém alteração local.')
        new=self.root/'new.txt';new.write_text('Arquivo novo.')
        acervo.refresh(self.state);self.discover()
        data=acervo.load(self.state)[0]
        self.assertEqual(data['files'][str(self.source)]['status'],'pending_read')
        self.assertEqual(data['files'][str(new)]['status'],'pending_read')

    def test_uncertain_content_stays_readable_and_outside_scope_refused(self):
        self.discover()
        acervo.classify(self.state,self.source,'uncertain','Função desconhecida')
        self.assertEqual(acervo.read_one(self.state,self.source)['status'],'extracted')
        outside=self.base/'outside.txt';outside.write_text('Fora do alcance')
        with self.assertRaises(ValueError):acervo.classify(self.state,outside,'recreatable','Não autorizado',True)

    def test_inventory_hash_does_not_open_large_file(self):
        import inventory
        from unittest.mock import patch
        with self.source.open('wb') as handle: handle.truncate(acervo.LIMIT + 1)
        with patch.object(inventory, 'digest', side_effect=AssertionError('Conteúdo aberto')):
            result = inventory.scan(self.root, with_hash=True, list_entries=True)
        entry = next(e for e in result['entries'] if e['kind'] == 'file')
        self.assertEqual(entry['hash_status'], 'not_read_size_limit')
        self.assertEqual(result['content_duplicates'], [])

    def test_evidence_tampering_blocked(self):
        self.discover()
        self.read_all()
        item = acervo.load(self.state)[0]['files'][str(self.source)]
        Path(item['evidence'][0]['path']).write_text('{}')
        note = self.base / 'note.md'
        note.write_text('Nota pertinente.')
        with self.assertRaises(ValueError): acervo.analyze(self.state, self.source, [note], True, True)

    def test_authorized_large_source_guards_and_validation(self):
        large = self.root / 'large_media.bin'
        with large.open('wb') as f:
            f.truncate(250 * 1024 * 1024)
        self.discover()
        item = acervo.load(self.state)[0]['files'][str(large)]
        self.assertEqual(item['status'], 'not_analyzed_size')
        result = acervo.read_one(self.state, large)
        self.assertEqual(result['pending'][0]['label'], 'NÃO ANALISADO')
        with self.assertRaises(ValueError):
            acervo.authorize(self.state, large, 300)
        with self.assertRaises(ValueError):
            acervo.authorize(self.state, large, 200, confirmed=True)
        with self.assertRaises(ValueError):
            acervo.authorize(self.state, large, 300, version='wrong_hash', confirmed=True)
        auth = acervo.authorize(self.state, large, 300, confirmed=True)
        self.assertEqual(auth['status'], 'authorized')
        self.assertEqual(acervo.load(self.state)[0]['files'][str(large)]['status'], 'pending_read')
        with self.assertRaises(ValueError):
            acervo.eligible(self.state, large)
        note = self.base / 'large_note.md'
        note.write_text('Nota sem evidência.')
        with self.assertRaises(ValueError):
            acervo.analyze(self.state, large, [note], confirmed=True, reviewed=True)
        with large.open('wb') as f:
            f.truncate(260 * 1024 * 1024)
        acervo.refresh(self.state)
        self.discover()
        self.assertEqual(acervo.load(self.state)[0]['files'][str(large)]['status'], 'not_analyzed_size')


if __name__ == '__main__': unittest.main()

