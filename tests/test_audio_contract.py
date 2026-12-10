from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import acervo
import audio_contract as audio
from readers.common import evidence
from readers import media
from read_file import source_version


class AudioTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        self.root = self.base / 'files'; self.root.mkdir()
        self.source = self.root / 'recording.m4a'
        self.source.write_bytes(b'synthetic source fixture, not an actual recording')
        self.transcript = self.base / 'transcript.json'
        self.note = self.base / 'note.md'; self.note.write_text('Síntese sintética para testar integridade, não fidelidade.')
        self.review = self.base / 'review.json'
        self.document = dict(schema_version=audio.TRANSCRIPT_SCHEMA, source_sha256=audio.digest(self.source),
            engine='fixture', model='fixture-model', language='pt', duration_seconds=10,
            processed_entire_recording=True, segments=[
                dict(start_seconds=0, end_seconds=5, text='Primeiro trecho da gravação com contexto específico.',
                     diagnostics=dict(avg_logprob=-.2, no_speech_prob=.1, compression_ratio=1)),
                dict(start_seconds=5, end_seconds=10, text='Segundo trecho preserva uma decisão diferente do anterior.',
                     diagnostics=dict(avg_logprob=-.2, no_speech_prob=.1, compression_ratio=1))])
        self.publish()

    def tearDown(self): self.temp.cleanup()

    def publish(self):
        self.transcript.write_text(json.dumps(self.document))
        self.reference = dict(path=str(self.transcript), sha256=audio.digest(self.transcript))
        self.results=[]; cursor=dict(start_unit=1,start_char=0)
        while True:
            batch=evidence(self.document['segments'],max_chars=17,max_units=1,**cursor)
            batch.update(transcription=self.reference,status='partial' if batch['truncated'] else 'extracted',
                         source_version=source_version(self.source),source_unchanged=True)
            self.results.append(batch)
            if not batch['next_cursor']: break
            cursor=batch['next_cursor']
        self.notes=[dict(path=str(self.note),sha256=audio.digest(self.note))]
        self.receipt=dict(schema_version=audio.REVIEW_SCHEMA, source_sha256=audio.digest(self.source),
            transcript_sha256=self.reference['sha256'],method='source_listening',reviewer='synthetic fixture',
            uncertainties=[], reviewed_intervals=[dict(start_seconds=0,end_seconds=10)],
            findings=[],notes=self.notes)
        self.publish_review()

    def publish_review(self):
        self.review.write_text(json.dumps(self.receipt))
        self.review_ref=dict(path=str(self.review),sha256=audio.digest(self.review))

    def validate(self): audio.validate(self.results,self.source,self.review_ref,self.notes)

    def state(self):
        state=self.base/'state.json'
        acervo.init(state,[self.root]); acervo.discover(state)
        data,before=acervo.load(state); item=data['files'][str(self.source)]
        entries=[]
        for index,result in enumerate(self.results):
            output=self.base/f'evidence-{index}.json'; output.write_text(json.dumps(result))
            entries.append(dict(path=str(output),sha256=audio.digest(output)))
        item.update(status='extracted',evidence=entries,cursor=None,review_required=True)
        acervo.save(state,data,before)
        return state

    def test_full_timed_batches_and_source_review(self): self.validate()

    def test_boolean_confirmation_is_insufficient(self):
        state=self.state()
        with self.assertRaisesRegex(ValueError,'revisão documentada'):
            acervo.analyze(state,self.source,[self.note],True,True)
        acervo.analyze(state,self.source,[self.note],True,True,self.review)
        self.assertTrue(acervo.eligible(state,self.source)['eligible'])
        self.assertTrue(acervo.report(acervo.load(state)[0])['analysis_complete'])

    def test_old_receipt_with_recomputed_hashes_is_blocked(self):
        state=self.state(); data,before=acervo.load(state); item=data['files'][str(self.source)]
        for entry in item['evidence']:
            path=Path(entry['path']); result=json.loads(path.read_text())
            result.pop('transcription'); result['warnings']=[]
            path.write_text(json.dumps(result));entry['sha256']=audio.digest(path)
        item.update(status='analyzed',analysis_status='analyzed',notes=self.notes,review_required=False)
        acervo.save(state,data,before)
        with self.assertRaises(ValueError): acervo.eligible(state,self.source)
        self.assertFalse(acervo.report(acervo.load(state)[0])['analysis_complete'])

    def test_another_source_or_changed_recording_is_blocked(self):
        self.source.write_bytes(b'different recording')
        with self.assertRaisesRegex(ValueError,'outro áudio'): self.validate()

    def test_plain_old_text_cannot_replace_transcription(self):
        self.transcript.write_text(json.dumps(dict(text='An older call transcript.')))
        self.reference['sha256']=audio.digest(self.transcript)
        with self.assertRaisesRegex(ValueError,'contrato'): self.validate()

    def test_erased_warnings_do_not_erase_repetition(self):
        self.document['segments'][0]['text']='vamos falar agora ' * 15
        self.publish()
        for result in self.results: result['warnings']=[]
        self.assertTrue(audio.inspect(self.document))
        with self.assertRaisesRegex(ValueError,'Alertas recalculados'): self.validate()
        self.receipt['findings']=[dict(id=finding['id'],resolution='confirmed_from_audio',
            reason='Synthetic disposition for gate testing only.') for finding in audio.inspect(self.document)]
        self.publish_review(); self.validate()

    def test_missing_duplicate_and_different_characters_are_blocked(self):
        original=list(self.results)
        for results in (original[1:], original[:1]+original, original[:-1]):
            self.results=results
            with self.assertRaises(ValueError): self.validate()
        self.results=original
        self.results[0]['sections'][0]['text']='Fabricated text'
        with self.assertRaisesRegex(ValueError,'diverge'): self.validate()

    def test_review_must_cover_recording_and_resolve_uncertainty(self):
        self.receipt['reviewed_intervals'][0]['end_seconds']=5; self.publish_review()
        with self.assertRaisesRegex(ValueError,'integralmente'): self.validate()
        self.receipt['reviewed_intervals'][0]['end_seconds']=10
        self.receipt['uncertainties']=['unresolved passage'];self.publish_review()
        with self.assertRaisesRegex(ValueError,'Incertezas'): self.validate()

    def test_review_must_bind_transcript_and_notes(self):
        self.receipt['transcript_sha256']='0'*64;self.publish_review()
        with self.assertRaisesRegex(ValueError,'não corresponde'): self.validate()
        self.receipt['transcript_sha256']=self.reference['sha256'];self.publish_review()
        self.notes=[dict(path=str(self.note),sha256='0'*64)]
        with self.assertRaisesRegex(ValueError,'notas atuais'): self.validate()

    def test_gaps_require_explicit_disposition(self):
        self.document['segments'][0]['end_seconds']=1
        self.publish()
        with self.assertRaisesRegex(ValueError,'Alertas recalculados'): self.validate()
        self.receipt['findings']=[dict(id=f['id'],resolution='confirmed_silence',reason='Synthetic silence interval')
                                  for f in audio.inspect(self.document)]
        self.publish_review();self.validate()

    def test_restart_preserves_previous_receipts_and_original(self):
        state=self.state(); previous=acervo.load(state)[0]['files'][str(self.source)]
        original=self.source.read_bytes()
        with self.assertRaises(ValueError): acervo.restart(state,self.source,'Retry')
        acervo.restart(state,self.source,'Bad recognition, retry with another model',True)
        item=acervo.load(state)[0]['files'][str(self.source)]
        self.assertEqual(item['analysis_status'],'not_analyzed');self.assertEqual(item['evidence'],[])
        self.assertEqual(item['history'][0]['previous']['evidence'],previous['evidence'])
        self.assertTrue(all(Path(entry['path']).exists() for entry in previous['evidence']))
        self.assertEqual(self.source.read_bytes(),original)

    def test_unknown_audio_track_requires_transcription(self):
        video=self.source.with_suffix('.mp4')
        self.assertTrue(audio.requires_audio(video,[dict(audio_present=None)]))
        self.assertFalse(audio.requires_audio(video,[dict(audio_present=False)]))

    def test_reader_preserves_entire_artifact_and_reuses_it_for_cursor(self):
        self.transcript.unlink()
        probe=SimpleNamespace(returncode=0,stdout=json.dumps(dict(format=dict(duration='10'),
            streams=[dict(codec_type='audio')])),stderr='')
        with patch.object(media.speech_backends, 'transcribe', return_value=self.document) as backend, \
             patch.object(media.shutil,'which',return_value='ffprobe'), patch.object(media.subprocess,'run',return_value=probe):
            first=media.read(self.source,17,audio_transcript=self.transcript,audio_language='pt')
            self.assertTrue(first['truncated']);self.assertTrue(first['requires_audio_review'])
            self.assertEqual(len(json.loads(self.transcript.read_text())['segments']),2)
            backend.side_effect=AssertionError('Model loaded twice')
            second=media.read(self.source,17,audio_transcript=self.transcript,
                              audio_language='pt',**first['next_cursor'])
            self.assertEqual(second['transcription'],first['transcription'])


if __name__=='__main__': unittest.main()
