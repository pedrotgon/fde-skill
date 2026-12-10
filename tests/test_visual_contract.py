import hashlib, json, subprocess, tempfile, unittest
from pathlib import Path
from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/acervo.py'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

class VisualReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='fde-visual-contract-')
        self.root = Path(self.temp.name).resolve()
        self.source = self.root / 'blue.mkv'
        self.state = self.root / 'state.json'
        self.note = self.root / 'note.md'
        self.frame = self.root / 'frame.png'
        self.review = self.root / 'review.json'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                        'color=c=blue:s=64x64:r=2:d=1', '-an', '-c:v', 'ffv1',
                        str(self.source)], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-ss', '0', '-i', str(self.source),
                        '-frames:v', '1', str(self.frame)], check=True)
        self.note.write_text('# Cena azul\nVídeo sintético estático de um segundo, sem áudio.\n')
        self.run_cli('init', '--state', self.state, self.source)
        self.run_cli('discover', '--state', self.state)
        self.run_cli('read', '--state', self.state, self.source)
        d = json.loads(self.state.read_text())['files'][str(self.source)]
        self.evidence_path = Path(d['evidence'][0]['path'])
        self.raw_hash = sha(self.evidence_path)
        raw = json.loads(self.evidence_path.read_text())
        self.assertEqual(raw['status'], 'needs_review')
        self.assertEqual(raw['sections'], [])
        self.receipt = {
            'schema_version': 'fde-visual-review-1', 'approved': True,
            'coverage_status': 'complete', 'reviewer': 'Operador do caso sintético conhecido',
            'source_path': str(self.source), 'source_version': d['version'],
            'source_sha256': sha(self.source), 'method': 'direct_playback',
            'duration_seconds': float(raw['metadata']['format']['duration']),
            'unresolved_material_gaps': [],
            'notes': [{'path': str(self.note), 'sha256': sha(self.note)}],
            'intervals': [{'start_seconds': 0, 'end_seconds': 1,
                           'observed_facts': ['Cena azul estática na fonte sintética conhecida.'],
                           'frames': [{'path': str(self.frame), 'sha256': sha(self.frame), 'second': 0}]}]
        }
        self.save_review()

    def tearDown(self):
        self.temp.cleanup()

    def save_review(self):
        self.review.write_text(json.dumps(self.receipt))

    def run_cli(self, *args, expect=0):
        process = subprocess.run(['python3', str(SCRIPT), *map(str, args)], capture_output=True, text=True)
        self.assertEqual(process.returncode, expect, process.stdout + process.stderr)
        return json.loads(process.stdout)

    def analyze(self, expect=0):
        return self.run_cli('analyze', '--state', self.state, self.source,
                            '--notes', self.note, '--visual-review', self.review,
                            '--confirm-analyzed', '--confirm-reviewed', expect=expect)

    def test_without_visual_receipt_stays_blocked(self):
        self.run_cli('analyze', '--state', self.state, self.source, '--notes', self.note,
                     '--confirm-analyzed', '--confirm-reviewed', expect=2)
        self.run_cli('check', '--state', self.state, self.source, expect=2)

    def test_valid_receipt_keeps_raw_extraction_unchanged(self):
        self.analyze()
        self.assertTrue(self.run_cli('check', '--state', self.state, self.source)['eligible'])
        self.assertEqual(sha(self.evidence_path), self.raw_hash)

    def test_source_change_blocks(self):
        self.analyze()
        with self.source.open('ab') as stream:
            stream.write(b'changed')
        self.run_cli('check', '--state', self.state, self.source, expect=2)

    def test_wrong_frame_still_blocks_after_rehash(self):
        Image.new('RGB', (64, 64), 'red').save(self.frame)
        self.receipt['intervals'][0]['frames'][0]['sha256'] = sha(self.frame)
        self.save_review()
        self.analyze(expect=2)

    def test_manual_text_and_rehashed_state_do_not_bypass(self):
        raw = json.loads(self.evidence_path.read_text())
        raw['status'] = 'extracted'
        raw['sections'] = [{'text': 'Resumo manual da cena', 'locator': '0 a 1 segundo'}]
        self.evidence_path.write_text(json.dumps(raw))
        d = json.loads(self.state.read_text())
        item = d['files'][str(self.source)]
        item['status'] = 'extracted'
        item['evidence'][0]['sha256'] = sha(self.evidence_path)
        self.state.write_text(json.dumps(d))
        self.analyze(expect=2)

    def test_partial_coverage_blocks(self):
        self.receipt['intervals'][0]['end_seconds'] = 0.5
        self.save_review()
        self.analyze(expect=2)

if __name__ == '__main__':
    unittest.main(verbosity=2)
