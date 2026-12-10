from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from .common import evidence


def read(path: Path, ocr: bool = False, ocr_language='por+eng', **options: object) -> dict:
    metadata = {}
    warnings = []
    try:
        from PIL import Image
        with Image.open(path) as picture:
            metadata.update({"width": picture.width, "height": picture.height, "mode": picture.mode})
    except (ImportError, OSError) as error:
        warnings.append(f"Dimensões indisponíveis: {error}")
    sections = []
    if ocr:
        if not shutil.which("tesseract"):
            warnings.append("OCR solicitado, mas Tesseract não está instalado.")
        else:
            process = subprocess.run(
                ["tesseract", str(path), "stdout", "-l", ocr_language], capture_output=True,
                text=True, timeout=120, check=False,
            )
            if process.returncode == 0:
                sections.append({"locator": "OCR da imagem", "text": process.stdout})
            else:
                warnings.append(f"OCR falhou: {process.stderr[-500:]}")
    return evidence(sections, metadata=metadata, warnings=warnings, visual=True, **options)
