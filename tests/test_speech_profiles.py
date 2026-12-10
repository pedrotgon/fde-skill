from pathlib import Path
import hashlib
import json
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import wave
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import audio_policy as policy
import audio_contract as contract
import speech_backends as speech
import speech_models
from readers import media

M5 = dict(system='Darwin', machine='arm64', processor='Apple M5', memory_bytes=16 * 1024**3)
PC = dict(system='Linux', machine='x86_64', processor='', memory_bytes=0)


class SpeechProfiles(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.source = self.base / 'source.wav'
        with wave.open(str(self.source), 'wb') as wav:
            wav.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
            wav.writeframes(b'\0\0' * 16000)
        self.output = self.base / 'transcript.json'
        self.catalog = json.loads(policy.CATALOG.read_text())['models']

    def tearDown(self):
        self.temp.cleanup()

    def model(self, identifier, registry=None):
        return {**self.catalog[identifier], 'id': identifier, 'path': str(self.base / identifier)}

    def segment(self, text='Conteúdo sintético preservado para testar contratos e origem.'):
        return [dict(start_seconds=0, end_seconds=1, text=text,
                     diagnostics=dict(avg_logprob=-.2, no_speech_prob=.1, compression_ratio=1))]

    def run_transcription(self, adapters, option='primary', info=M5):
        with patch.object(policy, 'host', return_value=info), \
             patch.object(speech, 'verify_model', side_effect=self.model), \
             patch.object(speech, 'decode', return_value=1), \
             patch.object(speech, 'release_mlx'), patch.dict(speech.ADAPTERS, adapters), \
             patch.object(speech.importlib.metadata, 'version', return_value='test-fixture'):
            return speech.transcribe(self.source, self.output, 1, option=option)

    def test_host_enforces_two_m5_choices_and_one_portable_choice(self):
        self.assertEqual(policy.profile(info=M5), 'macbook')
        self.assertEqual(policy.profile(info=PC), 'portable')
        self.assertEqual(policy.choice('macbook', 'fallback'), 'mlx-qwen3-asr-1.7b')
        for requested, info in [('portable', M5), ('macbook', PC)]:
            with self.assertRaises(ValueError): policy.profile(requested, info)
        with self.assertRaises(ValueError): policy.choice('portable', 'fallback')
        with self.assertRaises(ValueError): policy.profile(info={**M5, 'memory_bytes': 8 * 1024**3})

    def test_pinned_model_detects_modified_weights_extra_code_and_symlinks(self):
        directory = self.base / 'model'; directory.mkdir()
        weights = directory / 'model.bin'; weights.write_bytes(b'test weights')
        config = directory / 'config.json'; config.write_text('{}')
        spec = dict(repo='fixture', revision='fixed', engine='fixture', files={
            'model.bin': hashlib.sha256(weights.read_bytes()).hexdigest(),
            'config.json': hashlib.sha256(config.read_bytes()).hexdigest()})
        catalog = self.base / 'catalog.json'; catalog.write_text(json.dumps(dict(models=dict(fixture=spec))))
        registry = self.base / 'registry.json'; registry.write_text(json.dumps(dict(schema_version='fde-audio-models-1',
            models=dict(fixture=dict(repo='fixture', revision='fixed', path=str(directory))))))
        with patch.object(policy, 'CATALOG', catalog):
            self.assertEqual(policy.verify_model('fixture', registry)['id'], 'fixture')
            weights.write_bytes(b'modified')
            with self.assertRaisesRegex(ValueError, 'corrompido'): policy.verify_model('fixture', registry)
            weights.write_bytes(b'test weights')
            extra = directory / 'model.py'; extra.write_text('untrusted code')
            with self.assertRaisesRegex(ValueError, 'extra'): policy.verify_model('fixture', registry)
            extra.unlink(); weights.unlink(); weights.symlink_to(self.source)
            with self.assertRaisesRegex(ValueError, 'symlink'): policy.verify_model('fixture', registry)

    def test_primary_success_does_not_run_fallback(self):
        calls = []
        def primary(*args): calls.append('primary'); return self.segment(), {}
        def fallback(*args): self.fail('Fallback must not run after an unflagged result')
        result = self.run_transcription({'mlx-whisper-turbo': primary, 'mlx-qwen3-asr-1.7b': fallback})
        self.assertEqual(calls, ['primary']); self.assertEqual(result['previous_attempts'], [])
        self.assertFalse(self.output.exists())

    def test_first_portable_install_creates_missing_model_and_registry_parents(self):
        contents = b'synthetic pinned weights'
        catalog = self.base / 'install-catalog.json'
        catalog.write_text(json.dumps(dict(models={'portable-whisper-small':dict(repo='fixture',
            revision='fixed', files={'model.bin':hashlib.sha256(contents).hexdigest()})})))
        root = self.base / 'new' / 'deep' / 'models'
        registry = self.base / 'other' / 'config' / 'models.json'
        def download(repo, filename, revision, local_dir):
            (Path(local_dir)/filename).write_bytes(contents)
        hub = SimpleNamespace(hf_hub_download=download)
        with patch.object(speech_models, 'profile', return_value='portable'), \
             patch.object(speech_models, 'CATALOG', catalog), patch.object(policy, 'CATALOG', catalog), \
             patch.object(speech_models.shutil, 'disk_usage', return_value=SimpleNamespace(free=10 * 1024**3)), \
             patch.dict(sys.modules, {'huggingface_hub':hub}):
            result = speech_models.prepare(root,registry,apply=True)
        self.assertTrue(result['ready']);self.assertTrue(registry.is_file())

    def test_quality_fallback_preserves_primary_and_requires_comparison(self):
        result = self.run_transcription({'mlx-whisper-turbo': lambda *args: (self.segment('vamos falar agora ' * 20), {}),
            'mlx-qwen3-asr-1.7b': lambda *args: (self.segment(), dict(processed_intervals=[dict(start_seconds=0,end_seconds=1)]))})
        self.assertEqual(result['model_id'], 'mlx-qwen3-asr-1.7b')
        self.assertTrue(self.output.with_name('transcript.attempt-1.json').is_file())
        self.assertIn('attempts:comparison', [f['id'] for f in contract.inspect(result)])
        self.output.with_name('transcript.attempt-1.json').write_text('{}')
        with self.assertRaisesRegex(ValueError, 'mudou'): contract.inspect(result)

    def test_two_failed_attempts_remain_pending_and_are_preserved(self):
        calls = []
        def failed(model, *args): calls.append(model['id']); raise RuntimeError('synthetic failure')
        with self.assertRaisesRegex(ValueError, 'pendente'):
            self.run_transcription({'mlx-whisper-turbo': failed, 'mlx-qwen3-asr-1.7b': failed})
        failure = json.loads(self.output.with_name('transcript.failed.json').read_text())
        self.assertEqual(len(calls), 2); self.assertEqual(failure['status'], 'not_analyzed')
        self.assertFalse(self.output.exists())

    def test_portable_never_calls_mlx(self):
        result = self.run_transcription({'portable-whisper-small': lambda *args: (self.segment(), {})}, info=PC)
        self.assertEqual(result['model_id'], 'portable-whisper-small')

    def test_qwen_processes_all_chunks_with_per_chunk_budget_and_real_boundaries(self):
        pcm = self.base / 'chunks.wav'
        with wave.open(str(pcm), 'wb') as wav:
            wav.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
            wav.writeframes(b'\0\0' * (31 * 16000))
        calls = []
        def generate(samples, **kwargs):
            calls.append((len(samples), kwargs))
            return SimpleNamespace(text='Conteúdo sintético.', generation_tokens=6, language=['Portuguese'])
        backend = SimpleNamespace(load=lambda *args, **kwargs: SimpleNamespace(generate=generate))
        with patch.dict(sys.modules, {'mlx_audio.stt': backend}):
            segments, parameters = speech.qwen_mlx(self.model('mlx-qwen3-asr-1.7b'), pcm, 31)
        self.assertEqual([n for n, _ in calls], [30 * 16000, 16000])
        self.assertTrue(all(options['max_tokens'] == 1024 for _, options in calls))
        self.assertEqual([(s['start_seconds'], s['end_seconds']) for s in segments], [(0, 30), (30, 31)])
        self.assertEqual(parameters['processed_intervals'][-1]['end_seconds'], 31)
        self.assertNotIn('avg_logprob', segments[0]['diagnostics'])

    def test_qwen_token_exhaustion_cannot_claim_complete_transcription(self):
        backend = SimpleNamespace(load=lambda *args, **kwargs: SimpleNamespace(generate=lambda *args, **kw:
            SimpleNamespace(text='Partial', generation_tokens=1024)))
        with patch.dict(sys.modules, {'mlx_audio.stt': backend}), self.assertRaisesRegex(ValueError, 'tokens'):
            speech.qwen_mlx(self.model('mlx-qwen3-asr-1.7b'), self.source, 1)

    def test_missing_qwen_chunks_and_false_model_revision_are_rejected(self):
        result = self.run_transcription({'mlx-qwen3-asr-1.7b': lambda *args: (self.segment(),
            dict(processed_intervals=[dict(start_seconds=0, end_seconds=1)]))}, option='fallback')
        result['parameters']['processed_intervals'] = []
        with self.assertRaisesRegex(ValueError, 'blocos'): contract.inspect(result)
        result['model_revision'] = 'wrong'
        with self.assertRaisesRegex(ValueError, 'política'): contract.inspect(result)

    def test_fallback_cycles_are_rejected_without_recursion(self):
        original = dict(schema_version=contract.TRANSCRIPT_SCHEMA, engine='fixture', model='fixture', language='pt',
                        source_sha256=contract.digest(self.source), duration_seconds=1, processed_entire_recording=True,
                        segments=self.segment(), previous_attempts=[dict(error='synthetic')])
        first = self.base / 'first.json'; first.write_text(json.dumps(original))
        original['previous_attempts'] = [dict(path=str(first), sha256=contract.digest(first))]
        with self.assertRaisesRegex(ValueError, 'aninhado'): contract.inspect(original)

    def test_short_empty_qwen_chunk_requires_source_review(self):
        result = self.run_transcription({'mlx-qwen3-asr-1.7b': lambda *args: (self.segment(),
            dict(processed_intervals=[dict(start_seconds=0, end_seconds=1)]))}, option='fallback')
        result['duration_seconds'] = 2
        result['parameters']['processed_intervals'].append(dict(start_seconds=1, end_seconds=2))
        self.assertIn('gap:qwen-2', [finding['id'] for finding in contract.inspect(result)])

    def test_portable_uses_cpu_int8_and_preserves_silence_filter_configuration(self):
        calls = {}
        def load(*args, **kwargs):
            calls['load'] = kwargs
            def recognize(*args, **kwargs):
                calls['transcribe'] = kwargs
                return iter([SimpleNamespace(start=0, end=1, text='Teste', avg_logprob=-.1,
                    no_speech_prob=.1, compression_ratio=1)]), SimpleNamespace(language='pt')
            return SimpleNamespace(transcribe=recognize)
        with patch.dict(sys.modules, {'faster_whisper': SimpleNamespace(WhisperModel=load)}):
            _, parameters = speech.portable(self.model('portable-whisper-small'), self.source, 1)
        self.assertEqual(calls['load']['device'], 'cpu'); self.assertEqual(calls['load']['compute_type'], 'int8')
        self.assertTrue(calls['load']['local_files_only']); self.assertTrue(parameters['vad_filter'])
        self.assertEqual(calls['transcribe']['beam_size'], 5)

    def test_legacy_model_flag_cannot_generate_another_model(self):
        probe = SimpleNamespace(returncode=0, stdout=json.dumps(dict(format=dict(duration='1'),
                                streams=[dict(codec_type='audio')])), stderr='')
        with patch.object(media.shutil, 'which', return_value='ffprobe'), \
             patch.object(media.subprocess, 'run', return_value=probe), patch.object(speech, 'transcribe') as backend:
            result = media.read(self.source, 1000, whisper_model=self.source, audio_transcript=self.output)
        backend.assert_not_called(); self.assertIsNone(result['transcription'])
        self.assertTrue(any('legado' in warning for warning in result['warnings']))


if __name__ == '__main__': unittest.main()
