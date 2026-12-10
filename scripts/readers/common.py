"""Small, resumable evidence batches. Cursors refer to the same source version."""
from __future__ import annotations

from itertools import islice


def collect(units, max_chars=20000, max_units=30, start_unit=1, start_char=0):
    iterator = iter(units)
    skipped = sum(1 for _ in islice(iterator, start_unit - 1))
    if skipped != start_unit - 1:
        raise ValueError('start_unit ultrapassa a fonte; confira o cursor')
    sections, remaining, next_cursor = [], max_chars, None
    index = start_unit
    for unit in iterator:
        offset = start_char if index == start_unit else 0
        if len(sections) >= max_units or remaining <= 0:
            next_cursor = {"start_unit": index, "start_char": offset}
            break
        if '_load' in unit:
            unit = {**unit, **unit['_load']()}
            del unit['_load']
        content = str(unit.get("text", ""))
        if offset > len(content):
            raise ValueError("start_char ultrapassa a unidade; confira a versão da fonte")
        part = content[offset:offset + remaining]
        sections.append({**unit, "text": part, "unit": index,
                         "char_start": offset, "char_end": offset + len(part)})
        remaining -= len(part)
        if offset + len(part) < len(content):
            next_cursor = {"start_unit": index, "start_char": offset + len(part)}
            break
        index += 1
    return {"sections": sections, "truncated": next_cursor is not None,
            "next_cursor": next_cursor}


def evidence(units, *, metadata=None, warnings=None, visual=False, **options):
    result = collect(units, **{key: options[key] for key in
        ("max_chars", "max_units", "start_unit", "start_char") if key in options})
    return {**result, "metadata": metadata or {}, "warnings": warnings or [],
            "requires_visual_review": visual}
