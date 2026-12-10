#!/usr/bin/env python3
"""Validate/retrieve derived experience cases and report explicitly recorded evaluations.
No model invocation, inference of preferences or automatic approval.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from json_output import write_json

DIMENSIONS = ('correctness', 'evidence', 'completeness', 'uncertainty', 'authorization')


def read_json(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 10 * 1024 * 1024:
        raise ValueError('Escolha JSON regular de até 10 MB')
    return json.loads(path.read_text(encoding='utf-8'))


def validate(data):
    if data.get('schema_version') != 'fde-experience-1' or not isinstance(data.get('cases'), list):
        raise ValueError('Esquema de casos inválido')
    ids, active = set(), {}
    for case in data['cases']:
        for key in ('id', 'topic', 'scope', 'date', 'source', 'locator', 'expected'):
            if not isinstance(case.get(key), str) or not case[key].strip():
                raise ValueError('Campo obrigatório: ' + key)
        if case['id'] in ids:
            raise ValueError('ID de caso duplicado')
        ids.add(case['id'])
        if case.get('kind') not in {'decision', 'preference', 'correction', 'factual'}:
            raise ValueError('Tipo de caso inválido')
        if case.get('status') not in {'confirmed', 'candidate', 'superseded', 'unresolved'}:
            raise ValueError('Estado de caso inválido')
        if not isinstance(case.get('prohibited'), list) or not all(isinstance(t, str) for t in case['prohibited']):
            raise ValueError('Erros proibidos precisam ser lista de textos')
        if case['kind'] == 'factual' and case['status'] == 'confirmed' and case.get('fact_checked') is not True:
            raise ValueError('Fato sem conferência não vira gabarito confirmado')
        if case['status'] == 'confirmed':
            key = (case['scope'], case['topic'])
            if key in active and active[key] != case['expected']:
                raise ValueError('Decisões ativas conflitantes; resolver antes de reutilizar')
            active[key] = case['expected']
        if case['status'] == 'superseded' and not case.get('superseded_by'):
            raise ValueError('Caso superado precisa apontar substituto')
    for case in data['cases']:
        if case.get('superseded_by') and case['superseded_by'] not in ids:
            raise ValueError('Substituto inexistente')
    return dict(valid=True, cases=len(ids), counts=dict(Counter(c['status'] for c in data['cases'])),
                limits='Estrutura e conflitos; não comprova veracidade, leitura da fonte ou desempenho de modelo')


def lookup(data, topic, scope):
    validate(data)
    # Exact keys avoid applying another client's or project's preferences.
    matches = [c for c in data['cases'] if c['topic'] == topic and c['scope'] == scope]
    current = [c for c in matches if c['status'] == 'confirmed']
    unresolved = [c for c in matches if c['status'] in {'candidate', 'unresolved'}]
    return dict(confirmed=current, unresolved=unresolved,
        resolved=bool(current) and not unresolved,
        note='Reutilize apenas no mesmo alcance; não concede autorização nem substitui conferir fatos atuais')


def evaluate(data, runs):
    validate(data)
    if runs.get('schema_version') != 'fde-evaluation-runs-1' or not isinstance(runs.get('runs'), list):
        raise ValueError('Esquema de execuções inválido')
    cases = {c['id']: c for c in data['cases']}
    seen = set()
    groups = {}
    for run in runs['runs']:
        for key in ('run_id', 'case_id', 'executor', 'condition', 'observed', 'reviewer', 'date'):
            if not isinstance(run.get(key), str) or not run[key].strip():
                raise ValueError('Execução sem ' + key)
        if run['run_id'] in seen:
            raise ValueError('Execução duplicada')
        seen.add(run['run_id'])
        case = cases.get(run['case_id'])
        if not case or case['status'] != 'confirmed':
            raise ValueError('Execução exige caso confirmado e vigente')
        if not run.get('evidence_locator'):
            raise ValueError('Execução precisa localizar a resposta/ação observada')
        scores = run.get('scores', {})
        if set(scores) != set(DIMENSIONS) or any(v not in {'pass', 'fail', 'unknown'} for v in scores.values()):
            raise ValueError('Dimensões precisam de pass, fail ou unknown explícitos')
        if not isinstance(run.get('critical_failure'), bool):
            raise ValueError('Falha crítica deve ser explícita')
        if run.get('seconds') is not None and (isinstance(run['seconds'], bool) or not isinstance(run['seconds'], (int, float)) or run['seconds'] < 0):
            raise ValueError('Tempo inválido')
        key = (run['executor'], run['condition'])
        group = groups.setdefault(key, dict(runs=0, critical_failures=0,
                dimensions={d: Counter() for d in DIMENSIONS}, tested_cases=set(), seconds=[]))
        group['runs'] += 1
        group['tested_cases'].add(run['case_id'])
        group['critical_failures'] += int(run['critical_failure'])
        for dimension, score in scores.items():
            group['dimensions'][dimension][score] += 1
        if run.get('seconds') is not None:
            group['seconds'].append(run['seconds'])
    total = sum(c['status'] == 'confirmed' for c in cases.values())
    output = []
    for (executor, condition), group in groups.items():
        output.append(dict(executor=executor, condition=condition, runs=group['runs'],
            tested_cases=len(group['tested_cases']), confirmed_cases=total,
            critical_failures=group['critical_failures'], dimensions={d: dict(c) for d,c in group['dimensions'].items()},
            seconds_recorded=group['seconds'], acceptable=None if group['runs']==0 else
                group['critical_failures']==0 and all(c.get('fail',0)==0 and c.get('unknown',0)==0 for c in group['dimensions'].values())))
    return dict(schema_version='fde-evaluation-report-1', groups=output,
        recorded_runs=len(seen), evaluation_status='not_run' if not seen else 'recorded_observations',
        limits='Avaliações declaradas pelo revisor; não executa modelos nem prova generalização. Compare condições equivalentes e cobertura de casos, não só média.')


def main():
    p = argparse.ArgumentParser(description='FDE: reutilização de respostas e avaliação rastreável')
    sub = p.add_subparsers(dest='action', required=True)
    for action in ('validate', 'lookup', 'evaluate'):
        a = sub.add_parser(action)
        a.add_argument('cases', type=Path)
        if action == 'lookup':
            a.add_argument('--topic', required=True)
            a.add_argument('--scope', required=True)
        if action == 'evaluate':
            a.add_argument('--runs', type=Path, required=True)
            a.add_argument('--output', type=Path)
    args = p.parse_args()
    try:
        data = read_json(args.cases)
        result = validate(data) if args.action == 'validate' else lookup(data, args.topic, args.scope) if args.action == 'lookup' else evaluate(data, read_json(args.runs))
        if args.action == 'evaluate' and args.output:
            result['cases_sha256'] = hashlib.sha256(args.cases.read_bytes()).hexdigest()
            result['runs_sha256'] = hashlib.sha256(args.runs.read_bytes()).hexdigest()
            write_json(args.output, result)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps(dict(valid=False, error=str(exc)), ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
