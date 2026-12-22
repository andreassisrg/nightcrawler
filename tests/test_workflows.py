import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import feedback
import harnesses as h
import nightcrawler as nc
import policy
import providers
import scheduler
import statecheck as sc
import workflows as wf


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='nightcrawler-workflow-'); self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name); self.repo = self.home / 'repo'; self.repo.mkdir()
        self.git('init', '-q'); self.git('config', 'user.name', 'Fixture'); self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'commit.gpgsign', 'false'); self.git('config', 'core.hooksPath', str(self.home / 'hooks'))
        (self.repo / 'value.txt').write_text('before\n'); self.git('add', '.'); self.git('commit', '-qm', 'base')
        self.base = self.git('rev-parse', 'HEAD')
        (self.repo / 'value.txt').write_text('after\n'); self.git('commit', '-qam', 'change')
        self.code = self.git('rev-parse', 'HEAD')
        self.git('checkout', '--detach', self.base)
        self.work = self.home / 'work'; shutil.copytree(ROOT / 'tests/fixtures/statecheck/review-only', self.work)
        self.path = self.work / 'run.json'
        run = self.record(); run['target'].update(base=self.base, head=self.code)
        run['agreement']['execution'].update(repository=str(self.repo), base_commit=self.base, harness='claude')
        self.write(run); self.authorize()
        self.fake = self.home / 'reviewer'
        self.fake.write_text('#!' + sys.executable + '\nimport json,sys,re\np=json.load(sys.stdin)\nids=re.findall(r"^\\|\\s*(S\\d+)\\s*\\|",p["context"].get("specification",""),re.M)\nr={"result":"passed","summary":"Reviewed pinned code", "approvable":True,"findings":[],"scenarios":[{"id":s,"result":"verified","evidence":"approved behavior verification"} for s in ids],"corrections":[]}\nprint(json.dumps({"structured_output":r,"total_cost_usd":0.001,"session_id":"native-fixture"}))\n')
        self.fake.chmod(0o700)
        self.adapter = h.NativeHarness('claude', executable=str(self.fake))

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.repo, text=True, stderr=subprocess.DEVNULL).strip()

    def record(self): return sc.load_json(self.path)
    def write(self, run): h.atomic_json(self.path, run)
    def authorize(self):
        run = self.record(); run['authorization'] = None; run['state'] = 'awaiting-authorization'; self.write(run)
        _, errors, fingerprints = sc.inspect_run(self.path, True); self.assertEqual(errors, [])
        run['authorization'] = {**fingerprints, 'approved_by': 'fixture-user', 'approved_at': h.now()}; run['state'] = 'queued'; self.write(run)
    def session(self, **kwargs): return wf.Session(self.path, self.adapter, **kwargs)

    def test_review_only_finishes_report_without_touching_code(self):
        self.assertEqual(wf.execute(self.path, self.adapter), 0)
        run = self.record(); self.assertEqual(run['state'], 'completed'); self.assertEqual(sc.inspect_run(self.path)[1], [])
        self.assertEqual(self.git('rev-parse', 'HEAD'), self.base)
        self.assertEqual((self.repo / 'value.txt').read_text(), 'before\n')
        self.assertTrue((self.work / 'review.md').exists())
        self.assertEqual(len(self.git('worktree', 'list', '--porcelain').split('worktree ')) - 1, 1)

    def test_finding_is_a_successfully_delivered_review(self):
        text = self.fake.read_text().replace('"result":"passed"', '"result":"failed"').replace('"findings":[]', '"findings":[{"id":"B1","path":"value.txt","line":1,"title":"Concrete defect","explanation":"A demonstrated failure.","evidence":"reproduction","required":True}]')
        self.fake.write_text(text)
        self.assertEqual(wf.execute(self.path, self.adapter), 0)
        self.assertIn('value.txt:1', (self.work / 'review.md').read_text())
        self.assertEqual(self.record()['state'], 'completed')

    def test_read_only_review_rejects_implementation_corrections(self):
        self.fake.write_text(self.fake.read_text().replace('"corrections":[]', '"corrections":[{"parent":"01","ticket":"bad","rationale":"bad"}]'))
        with self.assertRaisesRegex(h.Error, 'review-only'):
            wf.execute(self.path, self.adapter)
        self.assertEqual(self.record()['state'], 'blocked')
        self.assertFalse((self.work / 'issues').exists())

    def test_effect_recovers_after_mutation_without_repeating_it(self):
        observed = []; calls = []
        class Crash(BaseException): pass
        def crash(point):
            if point == 'after_effect': raise Crash()
        session = self.session(fault=crash)
        with self.assertRaises(Crash):
            session.effect('fixture', 'command', self.code, lambda: observed[0] if observed else None,
                           lambda: (calls.append('mutation'), observed.append({'id': 'remote-1'})))
        self.assertEqual(self.record()['automation']['effects'][0]['state'], 'unknown')
        self.session().effect('fixture', 'command', self.code, lambda: observed[0], lambda: calls.append('duplicate'))
        self.assertEqual(calls, ['mutation'])
        self.assertEqual(self.record()['automation']['effects'][0]['state'], 'done')

    def test_unknown_non_idempotent_effect_is_not_repeated(self):
        session = self.session()
        def fail(): raise h.Error('lost response')
        with self.assertRaises(h.Error): session.effect('fixture', 'command', self.code, lambda: None, fail)
        calls = []
        with self.assertRaisesRegex(h.Error, 'non-idempotent'):
            self.session().effect('fixture', 'command', self.code, lambda: None, lambda: calls.append(1))
        self.assertEqual(calls, [])

    def test_pause_is_not_undone_by_a_scheduled_tick(self):
        h.atomic_json(self.work / '.control.json', {'request': 'pause', 'requested_at': h.now()})
        self.assertEqual(wf.execute(self.path, self.adapter, scheduled=True), 1)
        self.assertNotIn('automation', self.record())
        self.assertEqual(wf.execute(self.path, self.adapter, explicit_resume=True), 0)

    def test_cancel_is_not_undone_by_a_scheduled_tick(self):
        h.atomic_json(self.work / '.control.json', {'request': 'cancel', 'requested_at': h.now()})
        self.assertEqual(wf.execute(self.path, self.adapter, scheduled=True), 1)
        self.assertFalse((self.work / 'review.md').exists())

    def test_third_party_commands_need_real_isolation(self):
        run = self.record(); run['agreement']['review'] = {'commands': [[sys.executable, '-c', 'print(1)']]}; self.write(run); self.authorize()
        with self.assertRaisesRegex(h.Error, 'isolation'):
            wf.execute(self.path, self.adapter)
        self.assertNotEqual(self.record()['state'], 'completed')

    def test_model_discovery_falls_back_without_guessing_or_model_call(self):
        with patch('workflows.shutil.which', return_value=None):
            self.assertEqual(wf.discover_models('claude'), [])
        self.assertEqual(wf.discover_models('codex', self.home / 'absent'), [])
        catalog = self.home / 'models.json'; h.atomic_json(catalog, {'models': [{'slug': 'known-model', 'visibility': 'list'}, {'slug': 'hidden', 'visibility': 'hide'}]})
        self.assertEqual(wf.discover_models('codex', catalog), ['known-model'])

    def test_policy_constraints_survive_later_defaults(self):
        with self.assertRaisesRegex(h.Error, 'minimum_approvals'):
            policy.resolve([{'defaults': {'merge': {'minimum_approvals': 2}}, 'constraints': [{'path': 'merge.minimum_approvals', 'minimum': 2}]}, {'defaults': {'merge': {'minimum_approvals': 1}}}])
        self.assertEqual(policy.resolve([{'defaults': {'sink': 'draft-pr'}, 'constraints': [{'path': 'sink', 'allowed': ['draft-pr', 'open-pr']}]}, {'defaults': {'sink': 'open-pr'}}]), {'sink': 'open-pr'})

    def test_feedback_deduplicates_and_links_recurrence(self):
        finding = {'key': 'failure', 'environment': 'staging', 'source': 'queue', 'summary': 'job failed', 'evidence': 'sanitized trace'}
        one = feedback.ingest(self.repo, 'check-errors', [finding]); two = feedback.ingest(self.repo, 'check-errors', [finding])
        self.assertEqual(len(two['issues']), 1); self.assertEqual(two['issues'][0]['observations'], 2)
        two['issues'][0]['state'] = 'resolved'; h.atomic_json(self.repo / '.nightcrawler/feedback/index.json', two)
        three = feedback.ingest(self.repo, 'check-errors', [finding])
        self.assertEqual(len(three['issues']), 2); self.assertEqual(three['issues'][1]['previous'], one['issues'][0]['id'])

    def test_cron_updates_only_its_owned_entry_and_is_idempotent(self):
        state = {'text': '7 * * * * user-command\n', 'writes': 0}
        def call(argv, data=None):
            if argv == ['crontab', '-']:
                state.update(text=data.decode(), writes=state['writes'] + 1)
            return subprocess.CompletedProcess(argv, 0, state['text'].encode(), b'')
        scheduler.configure(self.work, True, 'fixture-user', transport=call)
        scheduler.configure(self.work, True, 'fixture-user', transport=call)
        self.assertEqual(state['writes'], 1); self.assertIn('user-command', state['text'])
        scheduler.configure(self.work, False, 'fixture-user', transport=call)
        self.assertEqual(state['text'], '7 * * * * user-command\n')

    def test_retention_never_removes_an_active_run(self):
        target = self.repo / '.nightcrawler' / 'active'; shutil.copytree(self.work, target)
        self.assertEqual(feedback.retention(self.repo, 1, True), []); self.assertTrue(target.exists())

    def test_review_cli_selects_read_only_tools_and_schema(self):
        argv = self.adapter.argv({'id': 'fixture', 'workspace': str(self.repo), 'read_only': True, 'schema': 'review-report'})
        self.assertIn('Read,Glob,Grep', argv); self.assertIn('plan', argv); self.assertNotIn('--dangerously-skip-permissions', argv)
        codex = h.NativeHarness('codex', executable='codex').argv({'id': 'fixture', 'workspace': str(self.repo), 'read_only': True, 'schema': 'review-report'})
        self.assertIn('read-only', codex); self.assertTrue(any('review-report.schema.json' in a for a in codex))


    def make_implementation(self, sink, extra=None):
        source=ROOT/'tests/fixtures/statecheck/ticket-only/issues'
        shutil.copytree(source,self.work/'issues')
        ticket=self.work/'issues/01-manage-labels.md'
        ticket.write_text(nc.replace_section(ticket.read_text(),'### Planned','- Command: '+sys.executable+' -B -m unittest test_01\n- Red contains: No module named\n- Test paths: test_*.py'))
        run=self.record();run['workflow']='implementation';run.pop('target',None)
        run['documents']={'tickets':'issues'}
        run['agreement']['delivery']={'sink':sink,**(extra or {})}
        run['readiness']['planning_review']={'result':'passed','evidence':'evidence.json'}
        run['readiness']['capabilities'].append({'name':'harness.claude','evidence':'evidence.json'})
        self.write(run);self.authorize()
        self.fake.write_text((ROOT/'tests/fixtures/coordinator/native_worker.py').read_text())

    def test_package_publish_executes_verified_snapshot_and_closes(self):
        published=self.home/'published.txt'
        step={'id':'package','kind':'package-publish',
              'argv':[sys.executable,'-B','-c','from pathlib import Path; import sys; assert Path("value_01.py").is_file(); Path(sys.argv[1]).write_text(sys.argv[2])',str(published),'{code}'],
              'check':[sys.executable,'-B','-c','from pathlib import Path; import sys; raise SystemExit(not Path(sys.argv[1]).exists())',str(published)],
              'reconcile':[sys.executable,'-B','-c','raise SystemExit(1)']}
        self.make_implementation('package-publish',{'steps':[step]})
        self.assertEqual(wf.execute(self.path,self.adapter),0)
        run=self.record();self.assertEqual(run['state'],'completed')
        self.assertEqual(published.read_text(),run['validation']['code_identity'])
        self.assertEqual(run['delivery']['attained_sink'],'package-publish')
        self.assertTrue(all(r['cleanup']=='done' for r in run['resources']))

    def test_custom_sink_cannot_succeed_without_operations(self):
        self.make_implementation('custom-release')
        with self.assertRaisesRegex(h.Error,'prepared project operations'):
            wf.execute(self.path,self.adapter)
        self.assertNotIn(self.record()['state'],{'delivered','completed'})

    def test_commit_destination_updates_checkout_under_native_git_rules(self):
        self.make_implementation('commit')
        self.assertEqual(wf.execute(self.path,self.adapter),0)
        self.assertEqual(self.git('rev-parse','HEAD'),self.record()['validation']['code_identity'])
        self.assertEqual(self.record()['delivery']['attained_sink'],'commit')

    def test_cancel_records_real_closure_and_never_launches_review(self):
        self.assertEqual(wf.request_control(self.path,'cancel'),'cancelled')
        self.assertEqual(wf.execute(self.path,self.adapter,scheduled=True),0)
        self.assertFalse((self.work/'review.md').exists())

    def test_arbitrary_completed_label_is_not_trusted(self):
        run=self.record();run['state']='completed';self.write(run)
        with self.assertRaises(h.Error):wf.execute(self.path,self.adapter)

    def test_selected_input_snapshot_preserves_index_and_excludes_unrelated(self):
        import snapshots
        (self.repo/'value.txt').write_text('selected local input\n')
        (self.repo/'unrelated.txt').write_text('unrelated user work\n')
        before=self.git('diff','--cached','--binary')
        result=snapshots.prepare(self.repo,['value.txt'])
        self.assertEqual(before,self.git('diff','--cached','--binary'))
        self.assertEqual(self.git('rev-parse','HEAD'),self.base)
        self.assertEqual(self.git('show',result['base_commit']+':value.txt'),'selected local input')
        self.assertNotIn('unrelated.txt',self.git('ls-tree','--name-only',result['base_commit']))

    def test_retention_removes_only_closed_expired_records(self):
        self.assertEqual(wf.execute(self.path,self.adapter),0)
        run=self.record();run['automation']['closed_at']='2000-01-01T00:00:00Z';self.write(run)
        target=self.repo/'.nightcrawler'/'closed';shutil.copytree(self.work,target)
        unrelated=self.repo/'.nightcrawler'/'user-notes.md';unrelated.write_text('keep')
        eligible=feedback.retention(self.repo,30,True)
        self.assertEqual(eligible,[str(target.resolve())]);self.assertFalse(target.exists());self.assertTrue(unrelated.exists())

    def test_prompt_sanitization_handles_nested_credential_values(self):
        with patch.dict('os.environ',{'SERVICE_API_KEY':'fixture-real-secret-value'}):
            value=h.sanitize({'context':['key fixture-real-secret-value',{'message':'password=secret-value'}]})
        self.assertNotIn('fixture-real-secret-value',json.dumps(value));self.assertNotIn('secret-value',json.dumps(value))

    def test_discovery_does_not_return_hidden_catalog_models(self):
        catalog=self.home/'catalog.json';h.atomic_json(catalog,{'models':[{'slug':'hidden','visibility':'hide'}]})
        self.assertEqual(wf.discover_models('codex',catalog),[])

    def test_effect_evidence_does_not_copy_provider_description(self):
        session=self.session()
        session.effect('existing','pr',self.code,lambda:{'number':1,'head':self.code,'description':'private arbitrary raw contents'},lambda:None)
        operation=self.record()['automation']['effects'][0]
        evidence=(self.work/operation['evidence']).read_text()
        self.assertNotIn('private arbitrary raw contents',evidence)

    def test_review_commands_receive_no_unapproved_production_credentials(self):
        result=self.home/'environment.json'
        script='import os,json;from pathlib import Path;Path('+repr(str(result))+').write_text(json.dumps(dict(os.environ)))'
        run=self.record();run['agreement']['review']={'commands':[[sys.executable,'-B','-c',script]],'sandbox_prefix':['/usr/bin/env'],'network':'restricted','credential_env':['APP_TEST_KEY']};self.write(run);self.authorize()
        with patch.dict('os.environ',{'PRODUCTION_TOKEN':'prod-value','APP_TEST_KEY':'test-value'}):
            self.assertEqual(wf.execute(self.path,self.adapter),0)
        values=json.loads(result.read_text());self.assertNotIn('PRODUCTION_TOKEN',values);self.assertEqual(values['APP_TEST_KEY'],'test-value')
        self.assertEqual(values['NIGHTCRAWLER_NETWORK'],'restricted')



    def test_required_finding_returns_through_a_derived_ticket_and_finishes(self):
        self.make_implementation('working-tree')
        correction=(self.work/'issues/01-manage-labels.md').read_text().replace('test_01','test_02')
        script=self.fake.read_text()
        needle="    print(json.dumps({'structured_output':report,'total_cost_usd':0.001,'session_id':'synthetic-review'}))"
        inserted="    if 'value_02.py' not in request['context']['diff']:\n        report.update(result='failed',approvable=False,findings=[{'id':'B1','path':'value_01.py','line':1,'title':'Missing regression case','explanation':'Fixture requires a second case.','evidence':'Synthetic evaluator reproduction','required':True}],corrections=[{'parent':'01','ticket':"+repr(correction)+",'rationale':'Repair the demonstrated fixture regression'}])\n"
        self.fake.write_text(script.replace(needle,inserted+needle))
        approved=self.record()['authorization'].copy()
        self.assertEqual(wf.execute(self.path,self.adapter),0)
        run=self.record()
        self.assertEqual(run['state'],'completed')
        self.assertEqual(run['authorization'],approved)
        self.assertEqual(run['automation']['correction_rounds'],1)
        self.assertEqual(len(nc.load_tickets(self.work,run)),2)
        self.assertTrue((self.repo/'value_02.py').exists())
        self.assertEqual(sc.inspect_run(self.path)[1],[])

    def test_context_change_invalidates_review_reuse(self):
        session=self.session();workspace=session.workspace(self.code,'context-review')
        first,one=session._model('behavior',self.code,workspace,{'specification':'','check_results':[{'exit_code':0,'at':'old'}]})
        _,same=session._model('behavior',self.code,workspace,{'specification':'','check_results':[{'exit_code':0,'at':'new'}]})
        self.assertEqual(one['id'],same['id'])
        _,changed=session._model('behavior',self.code,workspace,{'specification':'','check_results':[{'exit_code':1,'at':'new'}]})
        self.assertNotEqual(one['id'],changed['id'])
        session.clean_reviews()

    def test_unknown_project_mutation_blocks_cancellation_closure(self):
        session=self.session()
        session.auto['effects']=[{'id':'project-deploy','kind':'deploy','code':self.code,'state':'unknown'}];session.save()
        self.assertEqual(wf.request_control(self.path,'cancel'),'cancelling')
        self.assertEqual(self.record()['automation']['effects'][0]['state'],'unknown')

    def test_model_report_can_be_clean_without_a_findings_quota(self):
        self.assertEqual(wf.execute(self.path,self.adapter),0)
        reports=self.record()['automation']['reviews']
        self.assertTrue(reports)
        for record in reports:
            self.assertEqual(sc.load_json(self.work/record['evidence'])['report']['findings'],[])



    def prepare_pr(self, sink='merge', steps=None):
        remote=self.home/'remote.git'
        subprocess.run(['git','init','--bare','-q',str(remote)],check=True)
        self.git('remote','add','origin',str(remote))
        self.make_implementation(sink,{'source_branch':'feature/fixture','target_branch':'main',**({'steps':steps} if steps is not None else {})})
        run=self.record();run['agreement']['provider']={'kind':'github','host':'fixture.invalid','repository':'fixture/repository'}
        self.write(run);self.authorize()
        class FakeProvider:
            kind='github'
            eligible=False
            created=False
            draft=False
            merged=False
            merges=0
            def head(inner):
                return subprocess.check_output(['git','--git-dir',str(remote),'rev-parse','refs/heads/feature/fixture'],text=True).strip()
            def pull(inner,number):
                return {'number':1,'head':inner.head(),'base':self.base,'source':'feature/fixture','target':'main','title':'Fixture','description':'',
                        'url':'https://fixture.invalid/fixture/repository/pull/1','merged':inner.merged,'closed':inner.merged,'draft':inner.draft,'mergeable':inner.eligible}
            def find_pull(inner,*args):return inner.pull(1) if inner.created else None
            def create_pull(inner,*args):inner.created=True;inner.draft=args[-1];return 1
            def ready(inner,*args):inner.draft=False;return inner.pull(1)
            def conditions(inner,*args):return {**inner.pull(1),'eligible':inner.eligible,'approvals':2 if inner.eligible else 0,'checks':{'ci':inner.eligible}}
            def merge(inner,*args):inner.merges+=1;inner.merged=True;return {'merged':True}
            def feedback(inner,*args):return []
        return FakeProvider()

    def test_external_wait_resumes_without_repeating_models_and_reaches_merge(self):
        provider=self.prepare_pr()
        self.assertEqual(wf.execute(self.path,self.adapter,provider,until_wait=True),0)
        run=self.record();self.assertEqual(run['state'],'waiting-external')
        self.assertEqual(run['waits'][0]['status'],'pending')
        self.assertNotIn('attained_sink',run.get('delivery',{}))
        calls=len(run['automation']['reviews'])
        provider.eligible=True
        self.assertEqual(wf.execute(self.path,self.adapter,provider,scheduled=True,until_wait=True),0)
        run=self.record();self.assertEqual(run['state'],'completed');self.assertEqual(provider.merges,1)
        self.assertEqual(len(run['automation']['reviews']),calls)
        self.assertEqual(run['waits'][0]['status'],'satisfied')

    def test_merge_success_deploy_failure_cannot_be_delivery(self):
        step={'id':'deploy','kind':'deploy','argv':[sys.executable,'-B','-c','raise SystemExit(1)'],
              'check':[sys.executable,'-B','-c','raise SystemExit(1)'],'reconcile':[sys.executable,'-B','-c','raise SystemExit(1)']}
        provider=self.prepare_pr('merge-and-deploy',[step]);provider.eligible=True
        with self.assertRaises(h.Error):wf.execute(self.path,self.adapter,provider,until_wait=True)
        run=self.record();self.assertEqual(provider.merges,1)
        self.assertEqual(run['state'],'blocked');self.assertNotIn('attained_sink',run.get('delivery',{}))
        self.assertTrue(any(e['kind']=='merge' and e['state']=='done' for e in run['automation']['effects']))
        self.assertTrue(any(e['kind']=='deploy' and e['state']=='unknown' for e in run['automation']['effects']))
        with self.assertRaises(h.Error):wf.execute(self.path,self.adapter,provider,scheduled=True,until_wait=True)
        self.assertEqual(provider.merges,1)

    def test_wait_deadline_pauses_without_undoing_published_work(self):
        provider=self.prepare_pr()
        run=self.record();run['agreement']['review']={'deadline':'2000-01-01T00:00:00Z'};self.write(run);self.authorize()
        self.assertEqual(wf.execute(self.path,self.adapter,provider,until_wait=True),1)
        self.assertEqual(self.record()['state'],'paused');self.assertTrue(provider.created);self.assertFalse(provider.merged)



    def review_provider(self, mode='never', checks=True):
        run=self.record();run['agreement']['delivery']={'sink':'published-review','required_checks':['ci']}
        run['agreement']['provider']={'kind':'github','host':'fixture.invalid','repository':run['target']['repository'],'number':1}
        run['agreement']['review']={'approval':mode};self.write(run);self.authorize()
        class FakeReviewProvider:
            kind='github'
            approvals=0
            publications=0
            notes_data=[]
            def pull(inner,number):return {'number':1,'head':self.code,'base':self.base,'url':'https://fixture.invalid/pr/1','closed':False,'merged':False}
            def feedback(inner,*args):return []
            def owns_note(inner,note):return True
            def notes(inner,*args):return inner.notes_data
            def publish(inner,number,body,marker):inner.publications+=1;inner.notes_data=[{'body':body}];return {'id':1}
            def is_approved(inner,*args):return inner.approvals>0
            def approve(inner,*args):inner.approvals+=1;return {'approved':True}
            def conditions(inner,*args):return {'head':self.code,'checks':{'ci':checks}}
        return FakeReviewProvider()

    def test_never_approve_mode_publishes_only_informative_review(self):
        provider=self.review_provider('never')
        self.assertEqual(wf.execute(self.path,self.adapter,provider),0)
        self.assertEqual(provider.publications,1);self.assertEqual(provider.approvals,0)
        self.assertEqual(self.record()['state'],'completed')

    def test_model_approval_needs_positive_conclusion_and_required_checks(self):
        provider=self.review_provider('model',checks=False)
        self.assertEqual(wf.execute(self.path,self.adapter,provider,until_wait=True),0)
        self.assertEqual(provider.approvals,0);self.assertEqual(self.record()['state'],'waiting-external')

    def test_explicit_model_approval_mode_can_approve_reviewed_sha(self):
        provider=self.review_provider('model')
        self.assertEqual(wf.execute(self.path,self.adapter,provider),0)
        self.assertEqual(provider.approvals,1)
        self.assertEqual(wf.execute(self.path,self.adapter,provider),0)
        self.assertEqual(provider.approvals,1);self.assertEqual(provider.publications,1)

    def test_no_findings_alone_is_not_a_positive_approval(self):
        self.fake.write_text(self.fake.read_text().replace('"approvable":True','"approvable":False'))
        provider=self.review_provider('model')
        self.assertEqual(wf.execute(self.path,self.adapter,provider),0)
        self.assertEqual(provider.approvals,0);self.assertTrue(self.record()['automation']['human_approval_pending'])

    def test_ledger_unknown_effect_cannot_be_hidden_by_delivery_summary(self):
        self.assertEqual(wf.execute(self.path,self.adapter),0)
        run=self.record();run['automation']['effects'].append({'id':'hidden','kind':'command','code':self.code,'state':'unknown'});self.write(run)
        self.assertTrue(any('uncertain external effects' in error for error in sc.inspect_run(self.path)[1]))



    def test_network_recovery_requires_preapproved_delegation(self):
        run=self.record();run['agreement']['review']={'commands':[[sys.executable,'-B','-c','import os;raise SystemExit(os.environ["NIGHTCRAWLER_NETWORK"]!="allowed")']],
                     'sandbox_prefix':['/usr/bin/env'],'network':'restricted','allow_network_change':True}
        self.write(run);self.authorize()
        self.fake.write_text(self.fake.read_text().replace('"approvable":True','"requested_network":"allowed","approvable":True'))
        approved=self.record()['authorization'].copy()
        self.assertEqual(wf.execute(self.path,self.adapter),0)
        run=self.record();self.assertEqual(run['automation']['network_override'],'allowed');self.assertEqual(run['authorization'],approved)
        self.assertTrue(run['adaptations'])
        self.assertTrue(sc.load_json(self.work/run['validation']['evidence'])['passed'])

    def test_unapproved_network_override_is_rejected(self):
        run=self.record();run['automation']={'network_override':'allowed'};self.write(run)
        self.assertTrue(any('network change' in error for error in sc.inspect_run(self.path)[1]))

    def test_cancel_disarms_its_owned_os_schedule(self):
        h.atomic_json(self.work/'evidence/schedule.json',{'identity':'fixture-schedule','root':str(self.work.resolve()),'enabled':True,'authorization':'fixture-user','mode':'tick'})
        with patch('scheduler.configure',return_value={'enabled':False}) as configure:
            self.assertEqual(wf.request_control(self.path,'cancel'),'cancelled')
        configure.assert_called_once()
        self.assertTrue(all(r['cleanup']=='done' for r in self.record()['resources']))

    def test_cancel_does_not_repeat_an_unknown_cancel_operation(self):
        output=self.home/'cancelled.txt'
        command=[sys.executable,'-B','-c','from pathlib import Path;Path('+repr(str(output))+').write_text("duplicate")']
        run=self.record();run['agreement']['wake']={'mechanism_evidence':'evidence.json','interval_seconds':30,'deadline':'2099-01-01T00:00:00Z','cancel':command};self.write(run);self.authorize()
        run=self.record();run['automation']={'cancellations':[{'id':sc.digest(command),'state':'unknown','attempted_at':h.now()}]};self.write(run)
        self.assertEqual(wf.request_control(self.path,'cancel'),'cancelling')
        self.assertFalse(output.exists())



    def test_push_and_pr_destinations_use_real_temporary_git_remote(self):
        for sink in ('push','draft-pr','open-pr','approved-pr'):
            with self.subTest(sink=sink):
                case=WorkflowTests('test_review_only_finishes_report_without_touching_code');case.setUp()
                try:
                    provider=case.prepare_pr(sink);provider.eligible=True
                    self.assertEqual(wf.execute(case.path,case.adapter,provider,until_wait=True),0)
                    run=case.record();self.assertEqual(run['state'],'completed');self.assertEqual(run['delivery']['attained_sink'],sink)
                    self.assertEqual(provider.head(),run['validation']['code_identity'])
                    self.assertEqual(provider.created,sink!='push')
                    self.assertEqual(provider.merges,0)
                    if sink=='draft-pr':self.assertTrue(provider.draft)
                finally:case.doCleanups()

    def test_delivery_input_check_catches_missing_remote_branch_before_execution(self):
        run=self.record();run['workflow']='implementation';run['agreement']['delivery']={'sink':'draft-pr'}
        # Use a fully prepared implementation, then remove only the remote destination.
        self.make_implementation('draft-pr')
        with self.assertRaisesRegex(h.Error,'source branch'):wf.check(self.path)
        self.assertNotIn('runtime',self.record())



    def test_disputed_finding_gets_one_independent_assessment(self):
        text=self.fake.read_text()
        before='print(json.dumps({"structured_output":r,'
        insertion='if "independent_check" not in p["context"]:\n r.update(result="failed",approvable=False,disputed_findings=["B1"],findings=[{"id":"B1","path":"value.txt","line":1,"title":"Contested claim","explanation":"Needs confirmation","evidence":"contested source interpretation","required":True}])\n'
        self.fake.write_text(text.replace(before,insertion+before))
        self.assertEqual(wf.execute(self.path,self.adapter),0)
        run=self.record();self.assertEqual(run['state'],'completed')
        self.assertNotIn('Contested claim',(self.work/'review.md').read_text())
        self.assertTrue(any('focused independent' in a['decision'] for a in run['adaptations']))

    def test_review_can_add_an_applicable_axis_without_changing_authorization(self):
        self.fake.write_text(self.fake.read_text().replace('"approvable":True','"additional_axes":["performance"],"approvable":True'))
        approved=self.record()['authorization'].copy()
        self.assertEqual(wf.execute(self.path,self.adapter),0)
        run=self.record();self.assertEqual(run['authorization'],approved)
        self.assertIn('performance',{r['axis'] for r in run['validation']['reviews']})
        self.assertTrue(any('additional performance' in a['decision'] for a in run['adaptations']))



    def test_inconclusive_final_review_without_corrections_stops(self):
        self.make_implementation('working-tree')
        self.fake.write_text(self.fake.read_text().replace("'result':'passed'","'result':'failed'"))
        self.assertEqual(wf.execute(self.path,self.adapter),1)
        run=self.record();self.assertEqual(run['state'],'blocked')
        self.assertNotIn('attained_sink',run.get('delivery',{}))
        self.assertEqual(len(run['automation']['reviews']),2)



    def test_retained_worktree_needs_explicit_agreement_and_stays_visible(self):
        destination=self.home/'explicit-delivery'
        self.make_implementation('working-tree',{'checkout':str(destination),'retain_worktree':True})
        self.assertEqual(wf.execute(self.path,self.adapter),0)
        run=self.record();self.assertEqual(run['state'],'completed')
        self.assertTrue((destination/'value_01.py').exists())
        self.assertEqual((self.repo/'value.txt').read_text(),'before\n')
        resource=next(r for r in run['resources'] if r['kind']=='delivery-worktree')
        self.assertEqual(resource['identity'],str(destination.resolve()));self.assertEqual(resource['cleanup'],'done')
        self.assertIn(str(destination.resolve()),self.git('worktree','list','--porcelain'))



    def test_failed_feedback_source_preserves_prior_report_and_failure_diagnosis(self):
        configuration={'feedback':{'check-errors':{'enabled':True,'authorization':'fixture-user','harness':'claude','mode':'report'}}}
        h.atomic_json(self.repo/'.nightcrawler/setup.json',configuration)
        report=self.repo/'.nightcrawler/feedback/check-errors.md';report.parent.mkdir(exist_ok=True);report.write_text('prior verified diagnosis')
        self.fake.write_text('#!'+sys.executable+'\nimport json,sys\njson.load(sys.stdin)\nprint(json.dumps({"structured_output":{"source_succeeded":False,"findings":[],"prepared_runs":[]}}))\n')
        with self.assertRaisesRegex(h.Error,'source'):
            feedback.tick(self.repo,transport=self.adapter)
        self.assertEqual(report.read_text(),'prior verified diagnosis')
        state=sc.load_json(self.repo/'.nightcrawler/feedback/check-errors-schedule.json')
        self.assertEqual(state['outcome'],'failed')
        self.assertFalse((self.repo/'.nightcrawler/feedback/index.json').exists())

    def test_feedback_handoff_never_marks_a_review_report_as_a_fix(self):
        finding={'key':'fault','environment':'staging','source':'logs','summary':'real failure','evidence':'sanitized observation'}
        index=feedback.ingest(self.repo,'check-errors',[finding])
        destination=self.repo/'.nightcrawler/fix';shutil.copytree(self.work,destination)
        run=sc.load_json(destination/'run.json');run['authorization']=None;run['state']='awaiting-authorization';h.atomic_json(destination/'run.json',run)
        standing={'mode':'fix','authorization':'fixture-user','scope':run['agreement']['scope'],'allowed_sinks':['review-report']}
        with self.assertRaisesRegex(h.Error,'implementation run'):
            feedback.handoff(self.repo,index['issues'][0]['id'],destination,standing)
        self.assertEqual(sc.load_json(self.repo/'.nightcrawler/feedback/index.json')['issues'][0]['state'],'open')



    def test_native_schemas_meet_strict_structured_output_object_rules(self):
        allowed={'$schema','$id','title','description','type','properties','required','additionalProperties','items','enum','minLength','minimum','minItems','maxItems','pattern','format'}
        def check(node):
            self.assertFalse(set(node)-allowed)
            if node.get('type')=='object':
                self.assertEqual(set(node['required']),set(node['properties']))
                self.assertIs(node['additionalProperties'],False)
            for child in node.get('properties',{}).values():check(child)
            if 'items' in node:check(node['items'])
        for name in ('worker-report','review-report','feedback-report'):
            with self.subTest(schema=name):check(sc.load_json(ROOT/'schemas'/(name+'.schema.json')))

    def test_legacy_review_controls_default_to_noops_without_inventing_results(self):
        report={'result':'passed','summary':'observed','approvable':True,'findings':[],'scenarios':[],'corrections':[]}
        normalized=h.normalize_review(report)
        self.assertEqual(normalized['requested_network'],'unchanged')
        self.assertEqual(normalized['additional_axes'],[])
        self.assertEqual(sc.validate_schema(normalized,'review-report'),[])
        incomplete=h.normalize_review({'result':'passed','findings':[]})
        self.assertTrue(sc.validate_schema(incomplete,'review-report'))



class ProviderTests(unittest.TestCase):
    def test_enterprise_host_and_encoded_gitlab_project(self):
        calls = []
        def transport(method, path, body):
            calls.append((method, path, body)); return {'iid': 9}
        provider = providers.Provider({'kind': 'gitlab', 'host': 'git.example.test', 'repository': 'team/sub/project'}, '.', transport)
        self.assertEqual(provider.create_pull('feature', 'main', 'title', 'body', True), 9)
        self.assertIn('team%2Fsub%2Fproject', calls[0][1]); self.assertTrue(calls[0][2]['title'].startswith('Draft:'))

    def test_approval_is_bound_to_sha(self):
        def transport(method, path, body):
            return {'number': 1, 'head': {'sha': 'new', 'ref': 'feature'}, 'base': {'sha': 'base', 'ref': 'main'}, 'title': 'PR', 'html_url': 'url', 'state': 'open'}
        provider = providers.Provider({'kind': 'github', 'host': 'github.com', 'repository': 'o/r'}, '.', transport)
        with self.assertRaisesRegex(h.Error, 'changed'):
            provider.approve(1, 'old', 'approved')

    def test_owned_publications_require_the_authenticated_actor(self):
        provider=providers.Provider({'kind':'github','host':'github.com','repository':'o/r','actor':'expected-user'},'.',lambda *args: self.fail('unexpected API request'))
        self.assertFalse(provider.owns_note({'user':{'login':'another-user'}}))
        self.assertTrue(provider.owns_note({'user':{'login':'expected-user'}}))

    def test_merge_requires_provider_confirmation(self):
        provider = providers.Provider({'kind': 'github', 'host': 'github.com', 'repository': 'o/r'}, '.', lambda *args: {'merged': False})
        with self.assertRaisesRegex(h.Error, 'did not merge'): provider.merge(1, 'sha')

    def test_gitlab_current_head_condition_requires_native_evidence(self):
        def transport(method,path,body):
            if path.endswith('/merge_requests/1/approvals'):return {'approved_by':[{'user':{'username':'reviewer'}}],'approvals_left':0}
            if path.endswith('/approvals'):return {'reset_approvals_on_push':False}
            return []
        provider=providers.Provider({'kind':'gitlab','host':'git.example.test','repository':'o/r'},'.',transport)
        provider.pull=lambda number:{'head':'sha','mergeable':True,'draft':False}
        with self.assertRaisesRegex(h.Error,'native invalidation'):
            provider.conditions(1,{'minimum_approvals':1,'require_current_head_approval':True})

    def test_gitlab_does_not_invent_a_current_head_requirement(self):
        def transport(method,path,body):
            if path.endswith('/merge_requests/1/approvals'):return {'approved_by':[{'user':{'username':'reviewer'}}],'approvals_left':0}
            if '/pipelines?' in path:return [{'id':1,'sha':'sha','status':'success'}]
            self.fail('unexpected provider requirement: '+path)
        provider=providers.Provider({'kind':'gitlab','host':'git.example.test','repository':'o/r'},'.',transport)
        provider.pull=lambda number:{'head':'sha','mergeable':True,'draft':False}
        self.assertTrue(provider.conditions(1,{'minimum_approvals':1})['eligible'])

    def test_provider_errors_cannot_be_treated_as_empty_collections(self):
        provider = providers.Provider({'kind': 'github', 'host': 'github.com', 'repository': 'o/r'}, '.', lambda *args: {})
        with self.assertRaisesRegex(h.Error, 'not a list'): provider.pages('items')


if __name__ == '__main__': unittest.main()
