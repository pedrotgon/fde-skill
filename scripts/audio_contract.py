"""Bind audio, full timed transcription, bounded evidence and source review.

Hashes prove identity/integrity, never that an operator listened honestly.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import re

AUDIO = {'.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac', '.aiff', '.opus'}
VIDEO = {'.mp4', '.mov', '.mkv', '.webm', '.avi'}
TRANSCRIPT_SCHEMA = 'fde-audio-transcription-1'
REVIEW_SCHEMA = 'fde-audio-review-1'
LIMIT = 200 * 1024 * 1024


def digest(path, limit=LIMIT):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError('Áudio ou recibo deve ser arquivo regular, sem symlink')
    if path.stat().st_size > limit:
        raise ValueError(f'Áudio ou recibo acima do teto de {limit // (1024 * 1024)} MB')
    value = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            value.update(chunk)
    return value.hexdigest()


def number(value):
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
        raise ValueError('Tempo/diagnóstico de áudio inválido')
    return float(value)


def inspect(transcript, allow_attempts=True):
    """Recalculate findings from preserved segments; do not trust erased warnings."""
    if transcript.get('schema_version') != TRANSCRIPT_SCHEMA:
        raise ValueError('Transcrição sem contrato de origem e tempo')
    if transcript.get('processed_entire_recording') is not True:
        raise ValueError('Transcrição não processou a gravação inteira')
    for key in ('engine', 'model', 'language', 'source_sha256'):
        if not isinstance(transcript.get(key), str) or not transcript[key].strip():
            raise ValueError('Proveniência da transcrição incompleta: ' + key)
    if not re.fullmatch(r'[0-9a-f]{64}', transcript['source_sha256']):
        raise ValueError('Identidade SHA-256 do áudio inválida')
    duration = number(transcript.get('duration_seconds'))
    if duration <= 0:
        raise ValueError('Duração do áudio precisa ser comprovada')
    segments = transcript.get('segments')
    if not isinstance(segments, list) or not segments:
        raise ValueError('Sem transcrição textual: áudio permanece pendente')
    findings, previous_end, previous_text = [], 0.0, ''
    def add(identifier, start, end, reason):
        findings.append(dict(id=identifier, start_seconds=start, end_seconds=end, reason=reason))
    if transcript.get('model_id'):
        from audio_policy import CATALOG, PROFILES
        spec = json.loads(CATALOG.read_text())['models'].get(transcript['model_id'])
        parameters = transcript.get('parameters', {})
        if (not spec or transcript.get('engine') != spec['engine'] or transcript.get('model_revision') != spec['revision']
                or transcript['model_id'] not in PROFILES.get(parameters.get('profile'), ()) or transcript['language'] != 'pt'):
            raise ValueError('Transcrição fora da política de modelos/idioma')
        if transcript['model_id'] == 'mlx-qwen3-asr-1.7b':
            covered = 0.0
            for chunk_index, interval in enumerate(parameters.get('processed_intervals', []), 1):
                start, end = number(interval.get('start_seconds')), number(interval.get('end_seconds'))
                if abs(start - covered) > .01 or end <= start or end > duration + .01:
                    raise ValueError('Qwen não comprova todos os blocos de áudio')
                if not any(segment.get('start_seconds') == start and segment.get('end_seconds') == end
                           for segment in segments):
                    add(f'gap:qwen-{chunk_index}', start, end, 'Bloco Qwen sem texto; conferir silêncio ou omissão')
                covered = end
            if abs(covered - duration) > .01:
                raise ValueError('Qwen cortou a gravação ou não comprova os blocos processados')
    attempts = transcript.get('previous_attempts', [])
    if not isinstance(attempts, list):
        raise ValueError('Histórico de tentativas inválido')
    if attempts and not allow_attempts:
        raise ValueError('Histórico de fallback aninhado/cíclico não permitido')
    if attempts:
        add('attempts:comparison', 0, duration, 'Fallback não prova correção; conferir gravação e tentativa anterior')
    for attempt in attempts:
        if not isinstance(attempt, dict):
            raise ValueError('Tentativa de áudio inválida')
        if 'path' in attempt:
            previous, _ = load_transcription(attempt, allow_attempts=False)
            if previous['source_sha256'] != transcript['source_sha256']:
                raise ValueError('Tentativa anterior pertence a outro áudio')
    for index, segment in enumerate(segments, 1):
        start, end = number(segment.get('start_seconds')), number(segment.get('end_seconds'))
        if start < 0 or end <= start or end > duration + .1 or start < previous_end - .5:
            raise ValueError('Segmentos de áudio fora de ordem/duração')
        text = segment.get('text')
        if not isinstance(text, str) or not text.strip():
            raise ValueError('Segmento sem texto precisa de disposição explícita')
        if start - previous_end > 2:
            add(f'gap:{index}', previous_end, start, 'Intervalo sem texto; conferir silêncio ou omissão')
        tokens = re.findall(r'\w+', text.casefold())
        if len(tokens) >= 20 and len(set(tokens)) / len(tokens) < .25:
            add(f'segment:{index}:repetition', start, end, 'Repetição suspeita')
        if text.strip().casefold() == previous_text and len(tokens) >= 4:
            add(f'segment:{index}:duplicate', start, end, 'Segmentos consecutivos repetidos')
        metrics = segment.get('diagnostics', {})
        if not isinstance(metrics, dict):
            raise ValueError('Diagnósticos de áudio inválidos')
        if not all(key in metrics for key in ('avg_logprob', 'no_speech_prob', 'compression_ratio')):
            add(f'segment:{index}:diagnostics', start, end, 'Diagnósticos de reconhecimento ausentes')
        else:
            if number(metrics['avg_logprob']) < -1:
                add(f'segment:{index}:confidence', start, end, 'Confiança baixa no reconhecimento')
            if number(metrics['compression_ratio']) > 2.4:
                add(f'segment:{index}:compression', start, end, 'Compressão textual suspeita')
            if number(metrics['no_speech_prob']) > .6:
                add(f'segment:{index}:no_speech', start, end, 'Texto reconhecido em provável ausência de fala')
        previous_end, previous_text = end, text.strip().casefold()
    if duration - previous_end > 2:
        add('gap:tail', previous_end, duration, 'Final sem texto; conferir silêncio ou omissão')
    return findings


def requires_audio(source, evidence):
    suffix = Path(source).suffix.lower()
    if suffix in AUDIO:
        return True
    if suffix in VIDEO:
        # Unknown audio availability is not proof that a video is silent.
        return not all(result.get('audio_present') is False for result in evidence)
    return False


def load_transcription(reference, source=None, allow_attempts=True, limit=LIMIT):
    if not isinstance(reference, dict) or not reference.get('path') or not reference.get('sha256'):
        raise ValueError('Transcrição integral vinculada obrigatória para áudio')
    path = Path(reference['path'])
    if digest(path) != reference['sha256']:
        raise ValueError('Transcrição mudou; preserve versão e refaça a revisão')
    data = json.loads(path.read_text())
    findings = inspect(data, allow_attempts)
    if source is not None and digest(source, limit=limit) != data['source_sha256']:
        raise ValueError('Transcrição pertence a outro áudio ou a uma versão alterada')
    return data, findings


def verify_batches(results, transcript):
    """Reconstruct all characters/units and compare directly to the raw transcript."""
    segments = transcript['segments']
    expected_unit, expected_char = 1, 0
    for result in results:
        for section in result.get('sections', []):
            if expected_unit > len(segments):
                raise ValueError('Evidência contém segmentos extras')
            segment = segments[expected_unit - 1]
            if section.get('unit') != expected_unit or section.get('char_start') != expected_char:
                raise ValueError('Transcrição com lacuna, duplicação ou ordem incorreta')
            end = section.get('char_end')
            if not isinstance(end, int) or isinstance(end, bool) or not expected_char < end <= len(segment['text']):
                raise ValueError('Intervalo textual do áudio inválido')
            if section.get('text') != segment['text'][expected_char:end]:
                raise ValueError('Texto da evidência diverge da transcrição preservada')
            if (section.get('start_seconds'), section.get('end_seconds')) != (segment['start_seconds'], segment['end_seconds']):
                raise ValueError('Localizador temporal diverge da transcrição')
            expected_char = end
            if end == len(segment['text']):
                expected_unit, expected_char = expected_unit + 1, 0
    if expected_unit != len(segments) + 1 or expected_char:
        raise ValueError('Leitura da transcrição integral ainda incompleta')


def validate(results, source, review=None, notes=None, limit=LIMIT):
    if not requires_audio(source, results):
        return
    references = [r.get('transcription') for r in results]
    if not references or any(ref != references[0] for ref in references):
        raise ValueError('Lotes de áudio sem transcrição única consistente')
    transcript, findings = load_transcription(references[0], source, limit=limit)
    verify_batches(results, transcript)
    if not review or not isinstance(review, dict) or not review.get('path'):
        raise ValueError('Áudio exige revisão documentada; confirm-reviewed sozinho não libera')
    path = Path(review['path'])
    if digest(path) != review.get('sha256'):
        raise ValueError('Recibo de revisão de áudio alterado')
    receipt = json.loads(path.read_text())
    if receipt.get('schema_version') != REVIEW_SCHEMA:
        raise ValueError('Recibo de revisão de áudio incompatível')
    if receipt.get('source_sha256') != transcript['source_sha256'] or receipt.get('transcript_sha256') != references[0]['sha256']:
        raise ValueError('Revisão não corresponde ao áudio e à transcrição atuais')
    if receipt.get('method') != 'source_listening' or not str(receipt.get('reviewer', '')).strip():
        raise ValueError('Revisão precisa identificar conferência contra a gravação')
    if receipt.get('uncertainties') != []:
        raise ValueError('Incertezas do áudio permanecem abertas')
    intervals = receipt.get('reviewed_intervals', [])
    covered = 0.0
    for interval in intervals:
        start, end = number(interval.get('start_seconds')), number(interval.get('end_seconds'))
        if start < 0 or start > covered + .1 or end <= start or end > transcript['duration_seconds'] + .1:
            raise ValueError('Revisão da gravação com lacunas/tempos inválidos')
        covered = max(covered, end)
    if covered < transcript['duration_seconds'] - .1:
        raise ValueError('Revisão não cobre integralmente a gravação')
    resolutions = receipt.get('findings', [])
    ids = [entry.get('id') for entry in resolutions]
    if len(set(ids)) != len(ids) or set(ids) != {finding['id'] for finding in findings}:
        raise ValueError('Alertas recalculados do áudio não foram todos reconciliados')
    for entry in resolutions:
        if entry.get('resolution') not in {'confirmed_from_audio', 'confirmed_silence'} or not str(entry.get('reason', '')).strip():
            raise ValueError('Alerta exige resolução conferida; erro precisa de nova transcrição')
        if entry['resolution'] == 'confirmed_silence' and not entry['id'].startswith('gap:'):
            raise ValueError('Silêncio não resolve texto suspeito')
    if not notes or receipt.get('notes') != notes:
        raise ValueError('Revisão não vincula as notas atuais conferidas contra o áudio')


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Inspeciona identidade, tempos e alertas de transcrição; não aprova fidelidade')
    parser.add_argument('transcript', type=Path)
    parser.add_argument('--source', type=Path, required=True)
    args = parser.parse_args()
    try:
        data, findings = load_transcription(dict(path=str(args.transcript), sha256=digest(args.transcript)), args.source)
        print(json.dumps(dict(source_sha256=data['source_sha256'], transcript_sha256=digest(args.transcript),
                             duration_seconds=data['duration_seconds'], segments=len(data['segments']),
                             findings=findings, eligible=False,
                             limit='Alertas são heurísticos; ausência não comprova fidelidade. Revisão da fonte permanece obrigatória.'), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps(dict(error=str(error), eligible=False), ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
