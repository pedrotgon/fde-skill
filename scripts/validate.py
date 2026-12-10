#!/usr/bin/env python3
"""Read-only checks of Markdown size, local links and a self-contained skill."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


def validate(root):
    root = root.expanduser().resolve(strict=True)
    issues, checked = [], 0
    skill = (root / 'SKILL.md').is_file()
    for path in sorted(root.rglob('*')):
        if '__pycache__' in path.parts:
            continue
        if path.is_symlink():
            issues.append({'path': str(path), 'issue': 'link simbólico: confira dependência externa'})
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        if path.suffix == '.md':
            try:
                content = path.read_text(encoding='utf-8')
            except (OSError, UnicodeError) as error:
                issues.append({'path': relative, 'issue': str(error)})
                continue
            checked += 1
            if len(content) > 4400:
                issues.append({'path': relative, 'issue': f'{len(content)} caracteres; limite 4400'})
            if skill and path.name == 'SKILL.md' and path != root / 'SKILL.md':
                issues.append({'path': relative, 'issue': 'entrada SKILL.md aninhada'})
            body = re.sub(r'```.*?```', '', content, flags=re.S)
            for raw in re.findall(r'\]\(([^)]+)\)', body):
                target = raw.strip().strip('<>')
                if urlsplit(target).scheme or target.startswith('#'):
                    continue
                target = unquote(target.split('#', 1)[0])
                linked = (path.parent / target).resolve()
                if skill and not linked.is_relative_to(root):
                    issues.append({'path': relative, 'issue': f'dependência fora da skill: {target}'})
                elif not linked.exists():
                    issues.append({'path': relative, 'issue': f'link local ausente: {target}'})
        elif skill and path.suffix == '.py':
            try:
                compile(path.read_text(encoding='utf-8'), relative, 'exec')
            except SyntaxError as exc:
                issues.append({'path': relative, 'issue': str(exc)})
        elif skill and path.suffix == '.json':
            try:
                json.loads(path.read_text(encoding='utf-8'))
            except ValueError as exc:
                issues.append({'path': relative, 'issue': str(exc)})
    if skill:
        content = (root / 'SKILL.md').read_text(encoding='utf-8')
        if not re.match(r'^---\n(?:(?!\n---).)*\n---', content, re.S):
            issues.append({'path': 'SKILL.md', 'issue': 'frontmatter ausente'})
        for field in ('name', 'description'):
            if not re.search(r'^' + field + r':\s*\S', content, re.M):
                issues.append({'path': 'SKILL.md', 'issue': f'{field} ausente'})
    return {'valid': not issues, 'markdown_checked': checked, 'issues': issues,
            'limits': 'Não valida URLs remotas, semântica, YAML completo ou resolução de wikilinks.'}


def main():
    parser = argparse.ArgumentParser(description='Valida pacote FDE ou notas locais sem alterar arquivos')
    parser.add_argument('path', type=Path)
    args = parser.parse_args()
    try:
        if not args.path.is_dir():
            raise ValueError('Raiz deve ser um diretório existente')
        result = validate(args.path)
    except (OSError, UnicodeError, ValueError) as error:
        print(json.dumps({'valid': False, 'issues': [str(error)]}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['valid'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
