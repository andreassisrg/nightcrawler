import contextlib
import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / 'tests/fixtures/statecheck'
spec = importlib.util.spec_from_file_location('statecheck', ROOT / 'tools/statecheck.py')
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


class StatecheckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='nightcrawler-test-')
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name) / 'work'
        shutil.copytree(FIXTURES / 'ready', self.work)

    def run_record(self):
        return sc.load_json(self.work / 'run.json')

    def write(self, run):
        (self.work / 'run.json').write_text(json.dumps(run))

    def errors(self):
        return sc.inspect_run(self.work / 'run.json')[1]

    def assert_error(self, fragment):
        self.assertTrue(any(fragment in error for error in self.errors()), self.errors())

    def authorize(self, run=None):
        run = run or self.run_record()
        self.write(run)
        _, errors, fingerprints = sc.inspect_run(self.work / 'run.json', True)
        self.assertEqual(errors, [])
        run['authorization'] = dict(fingerprints, approved_by='fixture-user/explicit-confirmation', approved_at='2026-12-16T13:00:00Z')
        run['state'] = 'queued'
        self.write(run)
        return run

    def complete(self, name):
        path = self.work / 'issues' / name
        text = path.read_text().replace('[ ]', '[x]').replace('State: ready', 'State: done')
        text = text.replace('Next: reproduce the missing behavior with tests', 'Next: none')
        text = text.replace('### Results\n', '''### Results

- Red: label-tests at fixture-red-tree failed for absent label behavior.
- Green: label-tests at fixture-green-tree passed.
- Other checks: fixture lint passed at fixture-green-tree.
- Integration: fixture-integrated-tree, label/regression checks passed.
''')
        path.write_text(text)

    def final_validation(self, run):
        run['validation'] = {
            'code_identity': 'a' * 40, 'evidence': 'evidence.json',
            'reviews': [{'axis': axis, 'result': 'passed', 'reviewed_code': 'a' * 40,
                         'reviewer_context': 'fixture-independent-' + axis,
                         'evidence': 'evidence.json'} for axis in ('behavior', 'security')]
        }

    def test_positive_fixtures(self):
        for name in ('ready', 'review-only', 'ticket-only'):
            with self.subTest(name=name):
                self.assertEqual(sc.inspect_run(FIXTURES / name / 'run.json')[1], [])

    def test_negative_fixtures(self):
        baseline = {str(p.relative_to(self.work)): p.read_bytes() for p in self.work.rglob('*') if p.is_file()}
        for case in sc.load_json(FIXTURES / 'cases.json'):
            with self.subTest(name=case['name']):
                for relative, value in baseline.items():
                    (self.work / relative).write_bytes(value)
                path = self.work / case['file']
                self.assertIn(case['old'], path.read_text())
                path.write_text(path.read_text().replace(case['old'], case['new']))
                self.assert_error(case['error'])

    def test_checker_does_not_modify_inputs(self):
        before = {str(p): p.read_bytes() for p in self.work.rglob('*') if p.is_file()}
        sc.inspect_run(self.work / 'run.json')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sc.main(['fingerprint', str(self.work)]), 0)
        after = {str(p): p.read_bytes() for p in self.work.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

    def test_ready_does_not_authorize_execution(self):
        run = self.run_record();run['state'] = 'running';self.write(run)
        self.assert_error('user authorization')

    def test_valid_authorization_is_not_a_started_process(self):
        self.authorize()
        self.assertEqual(self.errors(), [])

    def test_modified_agreement_invalidates_approval(self):
        run = self.authorize();run['agreement']['delivery']['sink'] = 'merge';self.write(run)
        self.assert_error('agreement_digest differs')

    def test_modified_plan_invalidates_approval(self):
        self.authorize()
        path = self.work / 'prd.md';path.write_text(path.read_text().replace('stable identifiers', 'mutable identifiers'))
        self.assert_error('planning_digest differs')

    def test_progress_and_checkbox_updates_do_not_invalidate_approval(self):
        self.authorize();self.complete('01-manage-labels.md')
        self.assertEqual(self.errors(), [])

    def test_execution_decisions_do_not_change_approval(self):
        self.authorize()
        path = self.work / 'issues/01-manage-labels.md'
        path.write_text(path.read_text() + '\n## Execution Decisions\n\nUsed existing helper; verified by local checks.\n')
        self.assertEqual(self.errors(), [])

    def test_planned_verification_change_invalidates_approval(self):
        self.authorize()
        path = self.work / 'issues/01-manage-labels.md'
        path.write_text(path.read_text().replace('Run the project', 'Do not run the project'))
        self.assert_error('planning_digest differs')

    def test_nested_planning_change_invalidates_approval(self):
        self.authorize()
        path = self.work / 'issues/01-manage-labels.md'
        path.write_text(path.read_text().replace('## Acceptance', '### Additional contract\n\nChange authorization semantics.\n\n## Acceptance'))
        self.assert_error('planning_digest differs')

    def test_linked_correction_ticket_preserves_original_authorization(self):
        run = self.authorize()
        path = self.work / 'issues/04-correct-filter.md'
        text = (self.work / 'issues/02-filter-labels.md').read_text()
        text = text.replace('## Context', '## Context\n\n- Derived from: 02')
        path.write_text(text)
        run['adaptations'] = [{'ticket': '04', 'decision': 'Correct S2 regression',
                               'rationale': 'Verification revealed a defect within approved behavior.',
                               'evidence': 'evidence.json'}]
        self.write(run)
        self.assertEqual(self.errors(), [])

    def test_unlinked_new_work_is_not_implicitly_authorized(self):
        self.authorize()
        shutil.copy(self.work / 'issues/02-filter-labels.md', self.work / 'issues/04-new-work.md')
        self.assert_error('approved parent and a recorded adaptation')

    def test_removing_baseline_ticket_does_not_hide_it_from_approval(self):
        self.authorize()
        (self.work / 'issues/03-rename-labels.md').unlink()
        self.assert_error('approved baseline file missing')

    def test_evidence_fragment_must_exist(self):
        run = self.run_record();run['readiness']['capabilities'][0]['evidence'] = 'evidence.json#/missing';self.write(run)
        self.assert_error('fragment does not exist')

    def test_evidence_cannot_escape_work(self):
        run = self.run_record();run['readiness']['capabilities'][0]['evidence'] = '../outside.json';self.write(run)
        self.assert_error('escapes work directory')

    def test_symlink_cannot_escape_work(self):
        outside = self.work.parent / 'outside.json';outside.write_text('{}')
        (self.work / 'escape.json').symlink_to(outside)
        run = self.run_record();run['readiness']['capabilities'][0]['evidence'] = 'escape.json';self.write(run)
        self.assert_error('escapes work directory')

    def test_unprovisioned_scheduler_is_not_continuity(self):
        run = self.run_record();run['agreement']['execution']['continuity'] = 'native-scheduler';self.write(run)
        self.assert_error('actual mechanism evidence')

    def test_wait_needs_real_wakeup(self):
        run = self.authorize();run['state'] = 'waiting-external';self.write(run)
        self.assert_error('pending resumable condition')

    def test_planning_review_cannot_be_skipped_for_implementation(self):
        run = self.run_record();run['readiness']['planning_review'] = {'result':'not-applicable','reason':'skip'};self.write(run)
        self.assert_error('passed independent planning review')

    def test_duplicate_assignment_is_rejected(self):
        run = self.authorize()
        path = self.work / 'issues/01-manage-labels.md'
        path.write_text(path.read_text().replace('State: ready', 'State: in progress\n- Stage: tests'))
        run['state'] = 'running';run['assignments'] = [{'ticket':'01','worker':'a','workspace':'/isolated/a'}, {'ticket':'01','worker':'b','workspace':'/isolated/b'}];self.write(run)
        self.assert_error('duplicate ticket ownership')

    def test_unintegrated_dependency_prevents_execution(self):
        path = self.work / 'issues/02-filter-labels.md'
        path.write_text(path.read_text().replace('State: ready', 'State: in progress\n- Stage: tests'))
        self.assert_error('before dependency 01 is integrated')

    def test_workspace_aliases_are_not_parallel_isolation(self):
        run=self.authorize()
        run['state']='running'
        run['assignments']=[{'ticket':'02','worker':'a','workspace':'/fixture/shared'},
                            {'ticket':'03','worker':'b','workspace':'/fixture/shared/.'}]
        self.write(run)
        self.assert_error('duplicate workspace ownership')

    def test_duplicate_numeric_ticket_ids_rejected(self):
        shutil.copy(self.work / 'issues/01-manage-labels.md', self.work / 'issues/1-ambiguous.md')
        self.assert_error('numerically ambiguous')

    def test_duplicate_section_not_silently_overwritten(self):
        path=self.work/'issues/01-manage-labels.md';path.write_text(path.read_text()+'\n## Checkpoint\n- State: done\n')
        self.assert_error('duplicate section')

    def test_fenced_examples_do_not_count_as_acceptance(self):
        path=self.work/'issues/01-manage-labels.md'
        text=path.read_text().replace('- [ ] Deliver', '```markdown\n- [ ] Deliver').replace('## Verification', '```\n\n## Verification')
        path.write_text(text)
        self.assert_error('Acceptance needs concrete checkboxes')

    def test_review_only_cannot_deliver_implementation(self):
        shutil.rmtree(self.work);shutil.copytree(FIXTURES/'review-only', self.work)
        run=self.run_record();run['agreement']['delivery']['sink']='merge';self.write(run)
        self.assert_error('only review-report')

    def test_review_only_needs_pinned_target(self):
        shutil.rmtree(self.work);shutil.copytree(FIXTURES/'review-only', self.work)
        run=self.run_record();del run['target'];self.write(run)
        self.assert_error('pinned repository/base/head')

    def test_local_review_does_not_authorize_publication(self):
        shutil.rmtree(self.work);shutil.copytree(FIXTURES/'review-only', self.work)
        run=self.authorize()
        run['delivery']={'operations':[{'id':'publish-1','kind':'publish-review','state':'pending','code_identity':'a'*40}]}
        self.write(run)
        self.assert_error('does not authorize publication')

    def test_review_only_does_not_authorize_merge(self):
        shutil.rmtree(self.work);shutil.copytree(FIXTURES/'review-only', self.work)
        run=self.authorize()
        run['delivery']={'operations':[{'id':'merge-1','kind':'merge','state':'pending','code_identity':'a'*40}]}
        self.write(run)
        self.assert_error('mutations are forbidden')

    def test_cleanup_pending_allows_delivered_but_not_completed(self):
        run=self.authorize()
        for path in (self.work/'issues').glob('*.md'):self.complete(path.name)
        self.final_validation(run)
        run['delivery']={'attained_sink':'draft-pr','evidence':'evidence.json','operations':[{'id':'pr-create-1','kind':'create-pr','state':'done','code_identity':'a'*40,'evidence':'evidence.json'}]}
        run['resources']=[{'kind':'worktree','identity':'/fixture/tree','owner':'worker-01','cleanup_method':'remove owned worktree after preserving changes','cleanup':'pending'}]
        run['state']='delivered';self.write(run)
        self.assertEqual(self.errors(),[])
        run['state']='completed';self.write(run)
        self.assert_error('cleanup remains')

    def test_partial_sink_is_not_delivery(self):
        run=self.authorize()
        for path in (self.work/'issues').glob('*.md'):self.complete(path.name)
        self.final_validation(run)
        run['state']='delivered';run['delivery']={'attained_sink':'open-pr','evidence':'evidence.json','operations':[]};self.write(run)
        self.assert_error('requested sink has not been attained')

    def test_uncertain_external_result_prevents_success(self):
        run=self.authorize()
        for path in (self.work/'issues').glob('*.md'):self.complete(path.name)
        self.final_validation(run)
        run['state']='delivered';run['delivery']={'attained_sink':'draft-pr','evidence':'evidence.json','operations':[{'id':'unknown-create','kind':'create-pr','state':'unknown','code_identity':'a'*40}]};self.write(run)
        self.assert_error('unresolved operation outcome')

    def test_duplicate_json_keys_are_rejected(self):
        (self.work/'run.json').write_text('{"version": 1, "version": 2}')
        with self.assertRaisesRegex(ValueError,'duplicate JSON key'):sc.load_json(self.work/'run.json')

    def test_invalid_json_numbers_rejected(self):
        (self.work/'run.json').write_text('{"value": NaN}')
        with self.assertRaisesRegex(ValueError,'invalid JSON number'):sc.load_json(self.work/'run.json')

    def test_unsupported_schema_keyword_fails_closed(self):
        with self.assertRaisesRegex(ValueError,'unsupported'):sc.schema_definition({'type':'object','oneOf':[]})

    def test_unknown_run_field_rejected(self):
        run=self.run_record();run['secret_token']='not-a-secret-but-unrecognized';self.write(run)
        self.assert_error('unknown field')

    def test_legacy_completion_is_labeled_structural(self):
        path=self.work/'legacy.md';path.write_text('**Status:** done\n- [x] Visible acceptance\n## Tests\n- **Not tested:** behavior without verification\n')
        self.assertTrue(sc.legacy_completion(path))
        path.write_text(path.read_text().replace('behavior without verification','none'))
        self.assertEqual(sc.legacy_completion(path),[])

    def test_no_blank_file_completion(self):
        path=self.work/'blank.md';path.write_text('')
        self.assertTrue(sc.legacy_completion(path))

    def test_registry_and_local_links(self):
        self.assertEqual(sc.check_package(ROOT),[])

    def test_invalid_cli_input_returns_failure_without_traceback(self):
        output=io.StringIO()
        with contextlib.redirect_stderr(output):
            self.assertEqual(sc.main(['run',str(self.work/'missing.json')]),2)
        self.assertNotIn('Traceback',output.getvalue())

    def test_invalid_schema_returns_validation_error(self):
        self.write({})
        output=io.StringIO()
        with contextlib.redirect_stderr(output):
            self.assertEqual(sc.main(['run',str(self.work)]),1)
        self.assertIn('required field',output.getvalue())

    def test_approval_is_bound_to_pinned_review_target(self):
        shutil.rmtree(self.work);shutil.copytree(FIXTURES/'review-only', self.work)
        run=self.authorize();run['target']['head']='c'*40;self.write(run)
        self.assert_error('agreement_digest differs')

    def test_delivery_requires_final_validation(self):
        run=self.authorize()
        for path in (self.work/'issues').glob('*.md'):self.complete(path.name)
        run['state']='delivered';run['delivery']={'attained_sink':'draft-pr','evidence':'evidence.json','operations':[]};self.write(run)
        self.assert_error('final validation')

    def test_mandatory_review_cannot_be_waived(self):
        run=self.authorize();self.final_validation(run)
        for path in (self.work/'issues').glob('*.md'):self.complete(path.name)
        run['validation']['reviews'][0]['result']='not-applicable'
        run['state']='delivered';run['delivery']={'attained_sink':'draft-pr','evidence':'evidence.json','operations':[]};self.write(run)
        self.assert_error('required review behavior has not passed')

    def test_stale_review_is_not_reused_without_revalidation(self):
        run=self.authorize();self.final_validation(run)
        run['validation']['reviews'][0]['reviewed_code']='b'*40;self.write(run)
        self.assert_error('stale behavior review')

    def test_open_findings_contradict_passed_review(self):
        run=self.authorize();self.final_validation(run)
        (self.work/'review.md').write_text('## Findings\n\n### B1 — Demonstrated defect\n\n- Status: open\n')
        run['validation']['reviews'][0]['evidence']='review.md';self.write(run)
        self.assert_error('unresolved required findings')


if __name__ == '__main__':
    unittest.main()
