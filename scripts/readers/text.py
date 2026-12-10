from __future__ import annotations

import codecs
import csv
import json
from pathlib import Path

from .common import evidence


def read(path: Path, encoding=None, delimiter=None, **options):
    with path.open("rb") as handle:
        sample = handle.read(8192)
    if encoding:
        codecs.lookup(encoding)
    elif sample.startswith((b"\xff\xfe", b"\xfe\xff")):
        encoding = "utf-16"
    else:
        encoding = "utf-8-sig"
        if b'\x00' in sample:
            raise ValueError('Possível arquivo binário ou UTF sem BOM; informe --encoding somente após conferir a origem')
    warnings = []
    metadata = {"encoding": encoding, "encoding_is_assumption": encoding == "utf-8-sig"}
    is_csv = path.suffix.lower() in {".csv", ".tsv"}
    with path.open("r", encoding=encoding, errors="strict", newline="") as handle:
        if is_csv:
            if delimiter is None:
                if path.suffix.lower() == ".tsv":
                    delimiter = "\t"
                else:
                    try:
                        delimiter = csv.Sniffer().sniff(handle.read(8192), delimiters=",;\t|").delimiter
                    except csv.Error:
                        delimiter = ","
                        warnings.append("Separador assumido como vírgula; use --delimiter se necessário.")
                    handle.seek(0)
            metadata["delimiter"] = delimiter
            csv.field_size_limit(5 * 1024 * 1024)
            units = ({"locator": f"registro {i}", "text": json.dumps(row, ensure_ascii=False)}
                     for i, row in enumerate(csv.reader(handle, delimiter=delimiter), 1))
        else:
            units = ({"locator": f"linha {i}", "text": line}
                     for i, line in enumerate(handle, 1))
        return evidence(units, metadata=metadata, warnings=warnings, **options)
