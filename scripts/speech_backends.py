"""Offline, bounded ASR adapters. Recognition never approves source fidelity."""
from __future__ import annotations

import importlib.metadata
import importlib
import gc
import json
import os
from pathlib import Path
import subprocess
import tempfile
import wave

from audio_contract import TRANSCRIPT_SCHEMA, digest, inspect
from audio_policy import REGISTRY, choice, profile, verify_model
from json_output import write_json

MAX_DURATION = 4 * 60 * 60
QWEN_TOKENS = 1024


def decode(source, target, duration):
    if not 0 < duration <= MAX_DURATION:
        raise ValueError('Gravação sem duração válida ou acima de quatro horas; encaminhamento pendente')
    process = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(source), '-map', '0:a:0',
                              '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', '-n', str(target)],
                             capture_output=True, text=True, timeout=120, check=False)
    if process.returncode:
        raise ValueError('FFmpeg não decodificou a faixa: ' + process.stderr[-300:])
    if target.stat().st_size > 512 * 1024**2:
        raise ValueError('Áudio decodificado acima do limite; resultado pendente')
    with wave.open(str(target), 'rb') as wav:
        decoded_duration = wav.getnframes() / wav.getframerate()
        if wav.getnchannels() != 1 or wav.getsampwidth() != 2 or wav.getframerate() != 16000:
            raise ValueError('PCM de áudio incompatível')
    if abs(duration - decoded_duration) > .5:
        raise ValueError('Duração decodificada diverge da origem; conferir a faixa de áudio')
    return decoded_duration


def normalize(segment, offset=0):
    return dict(start_seconds=float(segment['start']) + offset, end_seconds=float(segment['end']) + offset,
                text=segment['text'].strip(), diagnostics={key: segment[key] for key in
                ('avg_logprob', 'no_speech_prob', 'compression_ratio') if key in segment})


def whisper_mlx(model, pcm, duration):
    import mlx_whisper
    raw = mlx_whisper.transcribe(str(pcm), path_or_hf_repo=model['path'], language='pt', task='transcribe',
                                condition_on_previous_text=False, fp16=True, word_timestamps=True, verbose=False)
    if raw.get('language') != 'pt':
        raise ValueError('Reconhecimento mudou o idioma solicitado')
    segments = [normalize(s) for s in raw['segments'] if s['text'].strip()]
    return segments, dict(condition_on_previous_text=False, word_timestamps=True, task='transcribe')


def qwen_mlx(model, pcm, duration):
    import numpy as np
    from mlx_audio.stt import load
    recognizer = load(Path(model['path']), strict=True)
    segments, intervals = [], []
    with wave.open(str(pcm), 'rb') as wav:
        frames, rate, cursor = wav.getnframes(), wav.getframerate(), 0
        while cursor < frames:
            size = min(rate * 30, frames - cursor)
            data = wav.readframes(size)
            if len(data) != size * 2:
                raise ValueError('PCM cortado; não declarar transcrição integral')
            samples = np.frombuffer(data, dtype='<i2').astype(np.float32) / 32768
            result = recognizer.generate(samples, language='Portuguese', max_tokens=QWEN_TOKENS,
                                         temperature=0, chunk_duration=30, batch_size=1, verbose=False)
            count = getattr(result, 'generation_tokens', None)
            if not isinstance(count, int) or count >= QWEN_TOKENS:
                raise ValueError('Limite de tokens atingido ou não comprovado; transcrição pendente')
            languages = getattr(result, 'language', None)
            if languages and any(str(lang).casefold() not in {'portuguese', 'pt', 'português'} for lang in
                                 (languages if isinstance(languages, list) else [languages])):
                raise ValueError('Qwen mudou o idioma solicitado')
            start, end = cursor / rate, (cursor + size) / rate
            intervals.append(dict(start_seconds=start, end_seconds=end))
            if result.text.strip():
                segments.append(dict(start_seconds=start, end_seconds=end, text=result.text.strip(),
                                     diagnostics=dict(generation_tokens=count),
                                     time_basis='chunk_boundary_not_word_alignment'))
            cursor += size
    return segments, dict(max_tokens_per_chunk=QWEN_TOKENS, chunk_seconds=30, temperature=0,
                          timestamp_granularity='audio_chunk', processed_intervals=intervals)


def portable(model, pcm, duration):
    from faster_whisper import WhisperModel
    recognizer = WhisperModel(model['path'], device='cpu', compute_type='int8',
                              cpu_threads=max(1, min(4, os.cpu_count() or 1)), num_workers=1, local_files_only=True)
    raw, info = recognizer.transcribe(str(pcm), language='pt', task='transcribe', beam_size=5,
                                     condition_on_previous_text=False, vad_filter=True,
                                     vad_parameters=dict(min_silence_duration_ms=2000, speech_pad_ms=400))
    segments = [normalize(dict(start=s.start, end=s.end, text=s.text, avg_logprob=s.avg_logprob,
                               no_speech_prob=s.no_speech_prob, compression_ratio=s.compression_ratio))
                for s in raw if s.text.strip()]
    if info.language != 'pt':
        raise ValueError('Reconhecimento mudou o idioma solicitado')
    return segments, dict(device='cpu', compute_type='int8', beam_size=5, batch_size=1,
                          condition_on_previous_text=False, vad_filter=True,
                          vad_parameters=dict(min_silence_duration_ms=2000, speech_pad_ms=400))


ADAPTERS = {'mlx-whisper-turbo': whisper_mlx, 'mlx-qwen3-asr-1.7b': qwen_mlx,
            'portable-whisper-small': portable}


def release_mlx():
    """Avoid retaining Whisper weights while allocating the fallback."""
    try:
        module = importlib.import_module('mlx_whisper.transcribe')
        module.ModelHolder.model = None
        module.ModelHolder.model_path = None
        import mlx.core as mx
        gc.collect()
        mx.clear_cache()
    except ImportError:
        pass


def transcribe(source, output, duration, requested='auto', option='primary', registry=REGISTRY, language='pt'):
    if language != 'pt':
        raise ValueError('Este perfil foi preparado para português; outro idioma exige configuração explícita revisada')
    selected = profile(requested)
    first = choice(selected, option)
    identifiers = [first]
    if selected == 'macbook' and option == 'primary':
        identifiers.append(choice(selected, 'fallback'))
    for key in ('HF_HUB_OFFLINE', 'TRANSFORMERS_OFFLINE'):
        os.environ[key] = '1'
    source_sha = digest(source)
    attempts = []
    with tempfile.TemporaryDirectory(prefix='fde-audio-') as temporary:
        pcm = Path(temporary) / 'source.wav'
        decoded_duration = decode(source, pcm, duration)
        for index, identifier in enumerate(identifiers):
            if index:
                release_mlx()
            model = None
            try:
                model = verify_model(identifier, registry)
                segments, parameters = ADAPTERS[identifier](model, pcm, decoded_duration)
                if digest(source) != source_sha:
                    raise ValueError('Áudio mudou durante a transcrição')
                document = dict(schema_version=TRANSCRIPT_SCHEMA, source=str(source), source_sha256=source_sha,
                                engine=model['engine'], model=model['path'], model_id=identifier,
                                model_revision=model['revision'], language='pt', duration_seconds=decoded_duration,
                                processed_entire_recording=True, parameters={**parameters, 'profile': selected,
                                'packages': {p: importlib.metadata.version(p) for p in
                                ([model['engine']] if model['engine'] != 'mlx-audio' else ['mlx-audio', 'mlx'])}},
                                segments=segments, previous_attempts=attempts)
                findings = inspect(document)
                suspicious = any(f['id'].endswith((':repetition', ':duplicate', ':confidence', ':compression', ':no_speech'))
                                 for f in findings)
                if index + 1 < len(identifiers) and suspicious:
                    attempt = output.with_name(output.stem + '.attempt-1.json')
                    write_json(attempt, document)
                    attempts.append(dict(model_id=identifier, reason='Alertas de reconhecimento',
                                         path=str(attempt), sha256=digest(attempt)))
                    continue
                return document
            except (ImportError, OSError, ValueError, RuntimeError, KeyError) as error:
                attempts.append(dict(model_id=identifier, error=type(error).__name__ + ': ' + str(error)))
                if index + 1 == len(identifiers):
                    failure = output.with_name(output.stem + '.failed.json')
                    write_json(failure, dict(status='not_analyzed', source_sha256=source_sha, attempts=attempts))
                    raise ValueError('Transcrição pendente; tentativas preservadas em ' + str(failure)) from error
    raise ValueError('Nenhuma transcrição integral produzida')
