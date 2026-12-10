"""Visual review of silent videos. Preserve the reader's original evidence."""
from __future__ import annotations

import hashlib
import json
import math
import io
import shutil
import subprocess
from pathlib import Path


def digest(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError('Recibo ou quadro visual deve ser arquivo regular sem symlink')
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_frame(source, frame):
    try:
        from PIL import Image
    except ImportError as error:
        raise ValueError('Pillow necessário para conferir pixels do quadro') from error
    executable = shutil.which('ffmpeg')
    if executable is None:
        raise ValueError('ffmpeg necessário para conferir quadro contra o vídeo original')
    decoded = subprocess.run(
        [executable, '-v', 'error', '-ss', str(frame['second']), '-i', str(source),
         '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', 'pipe:1'],
        capture_output=True, timeout=120, check=False)
    if decoded.returncode != 0 or not decoded.stdout:
        raise ValueError('Não foi possível extrair o quadro na fonte atual')
    with Image.open(io.BytesIO(decoded.stdout)) as actual, Image.open(frame['path']) as stored:
        if actual.size != stored.size or actual.convert('RGB').tobytes() != stored.convert('RGB').tobytes():
            raise ValueError('Pixels do quadro não correspondem ao vídeo no tempo declarado; use PNG sem recompressão')


def validate(results, source, reference, notes):
    last = results[-1]
    silent_video = (last.get('requires_visual_review') is True
                    and last.get('audio_present') is False)
    if not silent_video:
        if reference is not None:
            raise ValueError('Recibo visual deste fluxo só atende vídeo sem áudio')
        return
    if reference is None:
        raise ValueError('Vídeo sem áudio exige recibo visual separado; não inserir texto na extração')
    path = Path(reference['path'])
    if digest(path) != reference['sha256']:
        raise ValueError('Recibo visual alterado')
    review = json.loads(path.read_text())
    if (review.get('schema_version') != 'fde-visual-review-1'
            or review.get('approved') is not True
            or review.get('coverage_status') != 'complete'
            or not isinstance(review.get('reviewer'), str)
            or not review['reviewer'].strip()):
        raise ValueError('Revisão visual completa, identificada e aprovada obrigatória')
    if (review.get('source_version') != last['source_version']
            or review.get('source_sha256') != digest(source)):
        raise ValueError('Recibo visual não corresponde à versão atual da fonte')
    source_name = str(Path(source).absolute())
    if review.get('source_path') != source_name:
        raise ValueError('Caminho da fonte mudou; reconcilie o recibo visual sem apagar a proveniência')
    if review.get('method') not in {'direct_playback', 'event_scan_and_visual_review'}:
        raise ValueError('Método de revisão visual não reconhecido')
    if review.get('unresolved_material_gaps') != []:
        raise ValueError('Lacunas materiais impedem aprovação visual')
    expected_notes = {(n['path'], n['sha256']) for n in notes}
    recorded_notes = {(n['path'], n['sha256']) for n in review.get('notes', [])}
    if not expected_notes or not expected_notes.issubset(recorded_notes):
        raise ValueError('Recibo visual não vincula as notas atuais')
    duration = float(last['metadata']['format']['duration'])
    reviewed_duration = float(review.get('duration_seconds', -1))
    if (not math.isfinite(duration) or not math.isfinite(reviewed_duration)
            or duration <= 0 or abs(reviewed_duration - duration) > 0.05):
        raise ValueError('Duração visual diverge da fonte')
    intervals = review.get('intervals')
    if not isinstance(intervals, list) or not intervals:
        raise ValueError('Revisão visual exige intervalos observados')
    end = 0.0
    for interval in intervals:
        start, stop = float(interval['start_seconds']), float(interval['end_seconds'])
        if (not math.isfinite(start) or not math.isfinite(stop)
                or abs(start - end) > 0.05 or stop <= start or stop > duration + 0.05):
            raise ValueError('Cobertura visual tem lacuna, sobreposição ou tempo inválido')
        facts = interval.get('observed_facts')
        if not isinstance(facts, list) or not facts or any(not isinstance(f, str) or not f.strip() for f in facts):
            raise ValueError('Intervalo sem observações visuais explícitas')
        frames = interval.get('frames')
        if not isinstance(frames, list) or not frames:
            raise ValueError('Intervalo sem quadro de evidência')
        for frame in frames:
            second = float(frame['second'])
            if (not math.isfinite(second) or not start <= second <= stop
                    or digest(frame['path']) != frame['sha256']):
                raise ValueError('Quadro alterado ou fora do intervalo observado')
            verify_frame(source, frame)
        end = stop
    if abs(end - duration) > 0.05:
        raise ValueError('Cobertura visual não chega ao fim da fonte')

