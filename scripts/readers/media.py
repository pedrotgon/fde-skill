from __future__ import annotations

import json
import contextlib
import shutil
import subprocess
import sys
from pathlib import Path
from .common import evidence
from audio_contract import AUDIO, TRANSCRIPT_SCHEMA, digest, inspect, load_transcription
from json_output import write_json
import speech_backends
from audio_policy import REGISTRY, choice, profile


VIDEO = {".mp4", ".mov", ".mkv", ".webm", ".avi"}


def read(
    path: Path, max_chars: int, max_units: int = 30,
    whisper_model: Path | None = None, frames_output: Path | None = None,
    frame_step: int = 30, audio_transcript: Path | None = None,
    audio_language: str | None = 'pt', audio_profile: str = 'auto',
    audio_option: str = 'primary', audio_models: Path | None = None, **options: object,
) -> dict:
    metadata = {}
    warnings = []
    transcript = iter(())
    frames = []
    is_video = path.suffix.lower() in VIDEO
    transcription = None
    audio_present = None

    if shutil.which("ffprobe"):
        process = subprocess.run(
            ["ffprobe", "-v", "error", "-show_format", "-show_streams",
             "-of", "json", str(path)], capture_output=True, text=True,
            timeout=120, check=False,
        )
        if process.returncode == 0:
            metadata = json.loads(process.stdout)
            audio_present = any(stream.get('codec_type') == 'audio' for stream in metadata.get('streams', []))
        else:
            warnings.append(f"ffprobe falhou: {process.stderr[-500:]}")
    else:
        warnings.append("ffprobe ausente; metadados de áudio/vídeo indisponíveis.")

    if path.suffix.lower() in AUDIO:
        audio_present = True
    if audio_present is not False:
        if audio_transcript is None:
            warnings.append('Transcrição integral obrigatória: indique saída JSON autorizada com --audio-transcript.')
        else:
            try:
                reference = {'path': str(audio_transcript.expanduser().absolute())}
                if audio_transcript.exists():
                    reference['sha256'] = digest(audio_transcript)
                    document, findings = load_transcription(reference, path)
                    if (whisper_model and document['model'] != str(whisper_model)) or (audio_language and document['language'] != audio_language):
                        raise ValueError('Preserve modelo/idioma ou use nova saída para retranscrição')
                    if document.get('model_id'):
                        selected = profile(audio_profile)
                        allowed = {choice(selected, audio_option)}
                        if selected == 'macbook' and audio_option == 'primary':
                            allowed.add(choice(selected, 'fallback'))
                        if document['model_id'] not in allowed:
                            raise ValueError('Preserve a opção ao continuar; use nova saída para outra transcrição')
                else:
                    duration = float(metadata.get('format', {}).get('duration', 0))
                    if duration <= 0:
                        raise ValueError('Sem duração comprovada; transcrição não pode alegar cobertura integral')
                    if whisper_model is not None:
                        raise ValueError('--whisper-model legado não gera novas transcrições; use o perfil de áudio autorizado')
                    with contextlib.redirect_stdout(sys.stderr):
                        document = speech_backends.transcribe(path, audio_transcript, duration, audio_profile,
                                                              audio_option, audio_models or REGISTRY, audio_language or 'pt')
                    findings = inspect(document)
                    write_json(audio_transcript, document)
                    reference['sha256'] = digest(audio_transcript)
                transcription = reference
                transcript = (dict(locator=f"{segment['start_seconds']:.1f}s a {segment['end_seconds']:.1f}s", **segment)
                              for segment in document['segments'])
                warnings.append('Transcrição automática exige revisão documentada contra a gravação, incluindo silêncio e trechos incertos.')
                if findings:
                    warnings.append(f'{len(findings)} alertas de transcrição; confira audio_contract.py antes de validar.')
            except (ImportError, OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
                warnings.append(f'Transcrição indisponível ou inconsistente: {error}')

    if frames_output is not None:
        if frames_output.is_symlink() or frames_output.exists() and not frames_output.is_dir():
            raise ValueError('Pasta de quadros deve ser diretório regular, sem link simbólico')
        if not is_video:
            warnings.append("Quadros só podem ser extraídos de vídeo.")
        elif not shutil.which("ffmpeg"):
            warnings.append("ffmpeg ausente; quadros indisponíveis.")
        else:
            frames_output.mkdir(parents=True, exist_ok=True)
            try:
                duration = float(metadata.get("format", {}).get("duration", 0))
            except (TypeError, ValueError):
                duration = 0
            count = min(max_units, 12)
            timeline = list(range(0, int(duration), frame_step)) if duration > 0 else []
            if not timeline:
                timeline = [index * frame_step for index in range(count)]
            if len(timeline) > count:
                timeline = [timeline[round(index * (len(timeline) - 1) / (count - 1))] for index in range(count)] if count > 1 else [timeline[0]]
            for second in timeline:
                output = frames_output / f"frame-{second:06d}s.jpg"
                if output.exists():
                    warnings.append(f"Quadro já existe; não sobrescrito: {output}")
                    continue
                process = subprocess.run(
                    ["ffmpeg", "-v", "error", "-ss", str(second), "-i", str(path),
                     "-frames:v", "1", "-n", str(output)],
                    capture_output=True, text=True, timeout=120, check=False,
                )
                if process.returncode != 0 or not output.exists():
                    break
                frames.append({"second": second, "path": str(output)})
            if not frames:
                warnings.append("Nenhum quadro foi extraído.")

    result = evidence(transcript, max_chars=max_chars, max_units=max_units,
                      metadata=metadata, warnings=warnings, visual=is_video, **options)
    return {**result, 'frames': frames, 'audio_present': audio_present,
            'requires_audio_review': audio_present is not False, 'transcription': transcription}
