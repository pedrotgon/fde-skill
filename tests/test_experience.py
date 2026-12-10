import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from experience import validate, lookup, evaluate


def cases():
    return dict(schema_version='fde-experience-1', cases=[dict(id='confirmed-limit', topic='limit',
        scope='project-A', date='2026-09-30', source='decisions.md', locator='Reading limit',
        kind='decision', status='confirmed', expected='Use the confirmed limit', prohibited=['Invent unsupported analysis'])])


def runs():
    return dict(schema_version='fde-evaluation-runs-1', runs=[dict(run_id='trial-1', case_id='confirmed-limit',
        executor='test-executor', condition='baseline', observed='Declared result', evidence_locator='output.txt:1',
        reviewer='human reviewer', date='2026-09-30', scores={k:'pass' for k in
        ('correctness','evidence','completeness','uncertainty','authorization')}, critical_failure=False, seconds=3)])


class ExperienceTests(unittest.TestCase):
    def test_known_response_only_same_scope(self):
        self.assertTrue(lookup(cases(), 'limit', 'project-A')['resolved'])
        self.assertFalse(lookup(cases(), 'limit', 'project-B')['resolved'])

    def test_candidate_is_not_confirmed_response(self):
        data=cases(); data['cases'][0]['status']='candidate'
        self.assertFalse(lookup(data,'limit','project-A')['resolved'])
        self.assertEqual(lookup(data,'limit','project-A')['confirmed'],[])

    def test_conflicting_active_answers_refused(self):
        data=cases(); other=copy.deepcopy(data['cases'][0]);other.update(id='new',expected='Different answer')
        data['cases'].append(other)
        with self.assertRaises(ValueError):validate(data)

    def test_superseded_requires_existing_replacement(self):
        data=cases();old=copy.deepcopy(data['cases'][0]);old.update(id='old',status='superseded',superseded_by='confirmed-limit')
        data['cases'].append(old)
        self.assertTrue(validate(data)['valid'])
        self.assertEqual(len(lookup(data,'limit','project-A')['confirmed']),1)
        old['superseded_by']='missing'
        with self.assertRaises(ValueError):validate(data)

    def test_fact_needs_fact_check(self):
        data=cases();data['cases'][0]['kind']='factual'
        with self.assertRaises(ValueError):validate(data)

    def test_no_runs_is_not_pass(self):
        report=evaluate(cases(),dict(schema_version='fde-evaluation-runs-1',runs=[]))
        self.assertEqual(report['evaluation_status'],'not_run')
        self.assertEqual(report['recorded_runs'],0)

    def test_unknown_or_critical_failure_not_hidden_by_other_passes(self):
        data=runs();data['runs'][0]['scores']['evidence']='unknown'
        report=evaluate(cases(),data)
        self.assertFalse(report['groups'][0]['acceptable'])
        data=runs();data['runs'][0]['critical_failure']=True
        self.assertFalse(evaluate(cases(),data)['groups'][0]['acceptable'])

    def test_duplicate_run_or_missing_dimension_refused(self):
        data=runs();data['runs'].append(copy.deepcopy(data['runs'][0]))
        with self.assertRaises(ValueError):evaluate(cases(),data)
        data=runs();del data['runs'][0]['scores']['evidence']
        with self.assertRaises(ValueError):evaluate(cases(),data)

    def test_per_condition_counts_not_blended(self):
        data=runs();second=copy.deepcopy(data['runs'][0]);second.update(run_id='trial-2',condition='graph')
        second['scores']['correctness']='fail';data['runs'].append(second)
        groups=evaluate(cases(),data)['groups']
        self.assertEqual(len(groups),2)
        self.assertTrue(groups[0]['acceptable']);self.assertFalse(groups[1]['acceptable'])


if __name__=='__main__':unittest.main()
