import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import harnesses as h
import nightcrawler as nc
import statecheck as sc


class Crash(BaseException):
    pass


class CoordinatorTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='nightcrawler-coordinator-')
        self.addCleanup(self.temp.cleanup)
        self.home=Path(self.temp.name)
        self.repo=self.home/'repository';self.repo.mkdir()
        self.git('init','-q')
        self.git('config','user.name','Fixture')
        self.git('config','user.email','fixture@example.invalid')
        self.git('config','commit.gpgsign','false')
        self.git('config','core.hooksPath',str(self.home/'empty-hooks'))
        (self.repo/'.gitignore').write_text('__pycache__/\n')
        (self.repo/'seed.txt').write_text('existing user content\n')
        self.git('add','.');self.git('commit','-qm','test: fixture base')
        self.base=self.git('rev-parse','HEAD')
        self.work=self.home/'work'
        shutil.copytree(ROOT/'tests/fixtures/statecheck/ready',self.work)
        for path in (self.work/'issues').glob('*.md'):
            identifier=path.name.split('-',1)[0]
            text=path.read_text()
            text=nc.replace_section(text,'### Planned', '- Command: '+sys.executable+' -B -m unittest test_'+identifier+'\n- Red contains: No module named\n- Test paths: test_*.py')
            path.write_text(text)
        run=sc.load_json(self.work/'run.json')
        run['agreement']['execution'].update({'repository':str(self.repo),'base_commit':self.base,'harness':'claude'})
        run['readiness']['capabilities'].append({'name':'harness.claude','evidence':'evidence.json#/capabilities/repository'})
        self.write(run)
        self.authorize()
        self.fake=self.home/'native-worker'
        self.fake.write_text((ROOT/'tests/fixtures/coordinator/native_worker.py').read_text())
        self.fake.chmod(0o700)
        self.adapter=h.NativeHarness('claude',executable=str(self.fake))
        self.engines=[]
        self.addCleanup(self.stop_children)

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.repo,text=True,stderr=subprocess.DEVNULL).strip()

    def record(self):return sc.load_json(self.work/'run.json')
    def write(self,run):h.atomic_json(self.work/'run.json',run)
    def authorize(self):
        run=self.record();run['authorization']=None;run['state']='awaiting-authorization';self.write(run)
        _,errors,fingerprint=sc.inspect_run(self.work/'run.json',True)
        self.assertEqual(errors,[])
        run['authorization']={**fingerprint,'approved_by':'fixture-user/explicit','approved_at':'2026-12-20T12:00:00Z'}
        run['state']='queued';self.write(run)

    def engine(self,**kwargs):
        engine=nc.Coordinator(self.work,harness=self.adapter,**kwargs)
        self.engines.append(engine)
        return engine

    def stop_children(self):
        run=self.record()
        for attempt in run.get('runtime',{}).get('attempts',[]):
            path=self.work/attempt['result'];process=path.parent/'process.json'
            if process.exists():h.stop_group(sc.load_json(process))
        for engine in self.engines:
            for child in engine.children.values():
                try:child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    try:os.killpg(child.pid,9)
                    except ProcessLookupError:pass
                    child.wait()

    def mode(self,mode):
        self.fake.write_text(self.fake.read_text().replace("MODE = 'normal'",'MODE = '+repr(mode)))

    def test_parallel_dag_integrates_and_cleans_owned_workspaces(self):
        dirty=self.repo/'user-untracked.txt';dirty.write_text('do not touch\n')
        self.assertEqual(self.engine().run(),0)
        run=self.record()
        self.assertEqual(run['state'],'validation-pending')
        self.assertEqual(sc.inspect_run(self.work/'run.json')[1],[])
        self.assertEqual(self.git('rev-parse','HEAD'),self.base)
        self.assertEqual(dirty.read_text(),'do not touch\n')
        self.assertTrue(all(t['state']=='done' for t in nc.load_tickets(self.work,run).values()))
        self.assertTrue(all(r['cleanup']=='done' and not Path(r['identity']).exists() for r in run['resources']))
        branch=run['runtime']['integration_ref']
        self.assertEqual(self.git('show',branch+':value_03.py'),"VALUE = '03'")
        red={a['ticket']:sc.load_json(self.work/a['result']) for a in run['runtime']['attempts'] if a['phase']=='tests'}
        start=lambda value: __import__('datetime').datetime.fromisoformat(value).timestamp()
        self.assertLess(max(start(red[k]['started_at']) for k in ('02','03')),min(start(red[k]['finished_at']) for k in ('02','03')))
        self.assertGreaterEqual(start(red['02']['started_at']),start(red['01']['finished_at']))
        self.assertEqual(len(self.git('worktree','list','--porcelain').split('worktree '))-1,1)

    def test_resumption_does_not_repeat_completed_work(self):
        self.assertEqual(self.engine().run(),0)
        count=len(self.record()['runtime']['attempts'])
        self.assertEqual(self.engine().run(),0)
        self.assertEqual(len(self.record()['runtime']['attempts']),count)

    def test_missing_authorization_never_launches_workers(self):
        run=self.record();run['authorization']=None;run['state']='awaiting-authorization';self.write(run)
        with self.assertRaisesRegex(h.Error,'authorized'):self.engine().run()
        self.assertNotIn('runtime',self.record())
        self.assertFalse((self.work/'workspaces').exists())

    def test_changed_plan_never_launches_workers(self):
        path=self.work/'prd.md';path.write_text(path.read_text()+'\nNew behavior outside approval.\n')
        with self.assertRaisesRegex(h.Error,'baseline'):self.engine().run()
        self.assertNotIn('runtime',self.record())

    def test_crash_after_ref_update_reconciles_without_duplicate_integration(self):
        def fault(point,attempt):
            if point=='after_ref_update':raise Crash()
        with self.assertRaises(Crash):self.engine(fault=fault).run()
        crashed=self.record();published=self.git('rev-parse',crashed['runtime']['integration_ref'])
        self.assertEqual(self.engine().run(),0)
        attempts=self.record()['runtime']['attempts']
        first=[a for a in attempts if a['ticket']=='01' and a['phase']=='integration']
        self.assertEqual(len(first),1)
        self.assertEqual(first[0]['commit'],published)

    def test_crash_after_spawn_adopts_the_same_intent(self):
        with self.assertRaises(Crash):self.engine(fault=lambda point,attempt: (_ for _ in ()).throw(Crash()) if point=='after_spawn' else None).run()
        self.assertEqual(self.engine().run(),0)
        first=[a for a in self.record()['runtime']['attempts'] if a['ticket']=='01' and a['phase']=='tests']
        self.assertEqual(len(first),1)

    def test_serial_agreement_prevents_concurrent_assignments(self):
        run=self.record();run['agreement']['execution']['parallel']=False;self.write(run);self.authorize()
        self.assertEqual(self.engine(jobs=4).run(),0)
        attempts=self.record()['runtime']['attempts']
        red={a['ticket']:sc.load_json(self.work/a['result']) for a in attempts if a['phase']=='tests'}
        self.assertGreaterEqual(red['03']['started_at'],red['02']['finished_at'])

    def test_failed_ticket_does_not_stop_independent_work(self):
        self.mode('fail')
        path=self.work/'issues/02-filter-labels.md';path.write_text(path.read_text().replace('Blocked by: 01','Blocked by: none'))
        run=self.record();run['agreement']['execution']['limits']['max_attempts_without_progress']=2;self.write(run);self.authorize()
        self.assertEqual(self.engine().run(),1)
        tickets=nc.load_tickets(self.work,self.record())
        self.assertEqual(tickets['02']['state'],'done')
        self.assertEqual(tickets['01']['state'],'blocked')
        failures=[a for a in self.record()['runtime']['attempts'] if a['ticket']=='01' and a['phase']=='implementation']
        self.assertEqual(len(failures),2)
        self.assertTrue(any(r['cleanup']=='failed' for r in self.record()['resources']))

    def test_retry_uses_preserved_workspace_and_stays_bounded(self):
        self.mode('retry')
        self.assertEqual(self.engine().run(),0)
        attempts=[a for a in self.record()['runtime']['attempts'] if a['ticket']=='01' and a['phase']=='implementation']
        self.assertEqual(len(attempts),2)
        self.assertEqual(attempts[0]['workspace'],attempts[1]['workspace'])

    def test_native_merge_resolution_is_used_only_on_conflict(self):
        self.mode('conflict')
        self.assertEqual(self.engine().run(),0)
        run=self.record()
        self.assertEqual(self.git('show',run['runtime']['integration_ref']+':shared.txt'),'02\n03')
        integrations=[a for a in run['runtime']['attempts'] if a['phase']=='integration']
        self.assertEqual(sum(a['invoke_model'] for a in integrations),1)

    def test_unknown_resource_is_never_deleted(self):
        engine=self.engine();engine._admit();engine._initialize()
        (self.work/'unrelated').mkdir();(self.work/'unrelated/keep').write_text('keep')
        engine.run_record['resources']=[{'kind':'worktree','identity':str(self.work/'unrelated'),'owner':'01','cleanup_method':'unknown','cleanup':'pending'}]
        with self.assertRaisesRegex(h.Error,'unowned'):engine._cleanup()
        self.assertTrue((self.work/'unrelated/keep').exists())

    def test_false_done_does_not_authorize_cleanup(self):
        engine=self.engine();engine._admit();engine._initialize()
        attempt=engine._reserve(engine._ticket('01'),'tests')
        workspace=Path(attempt['workspace'])
        (workspace/'unintegrated.txt').write_text('preserve')
        nc.checkpoint(engine._ticket('01')['path'],'done',accepted=True)
        engine._cleanup()
        self.assertTrue((workspace/'unintegrated.txt').exists())
        self.assertEqual(engine.run_record['resources'][0]['cleanup'],'failed')

    def test_new_run_does_not_trust_preexisting_completion_claims(self):
        path=self.work/'issues/01-manage-labels.md'
        nc.checkpoint(path,'done',accepted=True,results={'Red':'recorded','Green':'recorded','Other checks':'recorded','Integration':'claimed commit'})
        with self.assertRaisesRegex(h.Error,'explicit import'):self.engine().run()
        self.assertNotIn('runtime',self.record())

    def test_cleanup_preserves_commits_not_in_integrated_result(self):
        injected=[]
        def fault(point,attempt):
            if point!='after_ref_update' or injected:return
            run=self.record()
            workspace=Path(next(a['workspace'] for a in run['runtime']['attempts'] if a['ticket']=='01' and a['phase']=='implementation'))
            (workspace/'extra.txt').write_text('unintegrated extra work')
            subprocess.run(['git','add','extra.txt'],cwd=workspace,check=True,stdout=subprocess.DEVNULL)
            subprocess.run(['git','commit','-qm','test: preserve extra work'],cwd=workspace,check=True)
            injected.append(workspace)
        self.assertEqual(self.engine(fault=fault).run(),0)
        self.assertTrue((injected[0]/'extra.txt').exists())
        self.assertTrue(any(r['cleanup']=='failed' for r in self.record()['resources']))

    def test_local_lock_prevents_second_coordinator(self):
        with nc.Lock(self.work/'.coordinator.lock'):
            with self.assertRaisesRegex(h.Error,'another coordinator'):self.engine().run()

    def test_cost_limit_not_silently_ignored_by_unsupported_adapter(self):
        run=self.record();run['agreement']['execution']['limits']['max_cost_usd']=1
        run['agreement']['execution']['harness']='codex'
        run['readiness']['capabilities'][-1]['name']='harness.codex'
        self.write(run);self.authorize()
        self.adapter=h.NativeHarness('codex',executable=str(self.fake))
        with self.assertRaisesRegex(h.Error,'USD limit'):self.engine().run()
        self.assertNotIn('runtime',self.record())

    def test_native_argv_never_bypasses_permissions_or_selects_user_model(self):
        job={'id':'a','workspace':'/workspace'}
        for kind in ('claude','codex'):
            argv=h.NativeHarness(kind,executable='/fixture/cli').argv(job)
            self.assertFalse(any('dangerously' in arg or arg=='danger-full-access' for arg in argv))
            self.assertNotIn('--model',argv)

    def test_codex_adapter_uses_the_same_bounded_protocol(self):
        run=self.record();run['agreement']['execution']['harness']='codex'
        run['readiness']['capabilities'][-1]['name']='harness.codex'
        self.write(run);self.authorize()
        self.adapter=h.NativeHarness('codex',executable=str(self.fake))
        self.assertEqual(self.engine().run(),0)
        self.assertEqual(self.record()['runtime']['harness'],'codex')

    def test_read_only_coordinator_check_does_not_record_authorization(self):
        run=self.record();run['authorization']=None;run['state']='awaiting-authorization';self.write(run)
        before=(self.work/'run.json').read_bytes()
        self.engine()._admit(require_authorization=False)
        self.assertEqual((self.work/'run.json').read_bytes(),before)
        self.assertFalse((self.work/'workspaces').exists())

    def test_available_other_harness_is_not_implicitly_authorized(self):
        self.adapter=h.NativeHarness('codex',executable=str(self.fake))
        with self.assertRaisesRegex(h.Error,'approved native harness'):self.engine().run()
        self.assertNotIn('runtime',self.record())

    def test_worker_output_credentials_are_redacted(self):
        self.mode('redact')
        self.assertEqual(self.engine().run(),0)
        saved='\n'.join(path.read_text() for path in (self.work/'evidence').rglob('*.json'))
        self.assertNotIn('fixture-sensitive-output',saved)
        self.assertIn('[redacted]',saved)

    def test_verification_commands_must_be_explicit_in_approved_plan(self):
        path=self.work/'issues/01-manage-labels.md';path.write_text(path.read_text().replace('- Command:','- Suggestion:'))
        self.authorize()
        with self.assertRaisesRegex(h.Error,'Command'):self.engine().run()
        self.assertNotIn('runtime',self.record())

    def test_real_process_exit_after_spawn_can_resume(self):
        driver=self.home/'crash-driver.py'
        driver.write_text('import os,sys\n'
                          'sys.path.insert(0,sys.argv[1])\n'
                          'import nightcrawler as nc, harnesses as h\n'
                          'def crash(point,attempt):\n'
                          '    if point == "after_spawn": os._exit(91)\n'
                          'nc.Coordinator(sys.argv[2],harness=h.NativeHarness("claude",executable=sys.argv[3]),fault=crash).run()\n')
        crashed=subprocess.run([sys.executable,'-B',str(driver),str(ROOT/'tools'),str(self.work),str(self.fake)],timeout=20)
        self.assertEqual(crashed.returncode,91)
        self.assertEqual(self.engine().run(),0)
        first=[a for a in self.record()['runtime']['attempts'] if a['ticket']=='01' and a['phase']=='tests']
        self.assertEqual(len(first),1)

    def test_cost_reservations_are_reconciled_to_native_results(self):
        run=self.record();run['agreement']['execution']['limits']['max_cost_usd']=0.1
        self.write(run);self.authorize()
        self.assertEqual(self.engine().run(),0)
        attempts=self.record()['runtime']['attempts']
        total=sum(a.get('charged_usd',0) for a in attempts)
        self.assertAlmostEqual(total,0.006)
        self.assertLess(total,0.1)

    def test_expired_wall_time_budget_launches_no_worker(self):
        engine=self.engine();engine._admit();engine._initialize()
        engine.run_record['runtime']['active_seconds']=1000000;engine._save()
        self.assertEqual(self.engine().run(),1)
        self.assertEqual(self.record()['runtime']['attempts'],[])
        self.assertEqual(self.record()['state'],'stopped')

    def test_external_state_edit_is_not_overwritten(self):
        engine=self.engine();engine._admit();engine._initialize()
        external=self.record();external['runtime']['summary']='external edit to preserve';self.write(external)
        with self.assertRaisesRegex(nc.StateChanged,'modified outside'):engine._save()
        self.assertEqual(self.record()['runtime']['summary'],'external edit to preserve')

    def test_no_red_requires_explicit_approved_reason(self):
        path=self.work/'issues/01-manage-labels.md'
        path.write_text(path.read_text().replace('- Red contains: No module named','- Red required: no\n- Red reason: This fixture verifies an approved implementation-only path.'))
        self.authorize()
        self.assertEqual(self.engine().run(),0)
        attempts=[a for a in self.record()['runtime']['attempts'] if a['ticket']=='01']
        self.assertFalse(any(a['phase']=='tests' for a in attempts))


    def test_full_workflow_reaches_original_working_tree(self):
        import workflows
        run=self.record();run['agreement']['delivery']={'sink':'working-tree'};self.write(run);self.authorize()
        unrelated=self.repo/'unrelated.txt';unrelated.write_text('preserve user work\n')
        self.assertEqual(workflows.execute(self.work,harness=self.adapter),0)
        run=self.record()
        self.assertEqual(run['state'],'completed')
        self.assertEqual(run['delivery']['attained_sink'],'working-tree')
        self.assertEqual(self.git('rev-parse','HEAD'),self.base)
        self.assertEqual(unrelated.read_text(),'preserve user work\n')
        self.assertTrue((self.repo/'value_03.py').exists())
        self.assertTrue(all(r['cleanup']=='done' for r in run['resources']))
        self.assertEqual(sc.inspect_run(self.work/'run.json')[1],[])
        self.assertEqual(workflows.execute(self.work,harness=self.adapter),0)

    def test_separate_runs_do_not_require_a_repository_wide_lock(self):
        second=self.home/'another-run';shutil.copytree(self.work,second)
        run=sc.load_json(second/'run.json');run['id']='another-run';run['authorization']=None;h.atomic_json(second/'run.json',run)
        with nc.Lock(self.repo/'.git/nightcrawler-coordinator.lock'):
            self.assertEqual(self.engine().run(),0)


    def test_two_features_execute_concurrently_in_one_repository(self):
        second=self.home/'second-work';shutil.copytree(self.work,second)
        run=sc.load_json(second/'run.json');run['id']='second-feature';run['authorization']=None;run['state']='awaiting-authorization';h.atomic_json(second/'run.json',run)
        _,errors,fp=sc.inspect_run(second/'run.json',True);self.assertEqual(errors,[])
        run['authorization']={**fp,'approved_by':'fixture-user/second','approved_at':h.now()};run['state']='queued';h.atomic_json(second/'run.json',run)
        driver=self.home/'concurrent.py'
        driver.write_text('import sys\nsys.path.insert(0,sys.argv[1])\nimport nightcrawler as nc,harnesses as h\nraise SystemExit(nc.Coordinator(sys.argv[2],harness=h.NativeHarness("claude",executable=sys.argv[3])).run())\n')
        processes=[subprocess.Popen([sys.executable,'-B',str(driver),str(ROOT/'tools'),str(work),str(self.fake)],stdout=subprocess.PIPE,stderr=subprocess.PIPE) for work in (self.work,second)]
        try:
            for process in processes:
                out,err=process.communicate(timeout=90);self.assertEqual(process.returncode,0,err.decode())
        finally:
            for process in processes:
                if process.poll() is None:process.kill();process.wait()
        a=self.record();b=sc.load_json(second/'run.json')
        self.assertNotEqual(a['runtime']['integration_ref'],b['runtime']['integration_ref'])
        self.assertEqual(a['state'],'validation-pending');self.assertEqual(b['state'],'validation-pending')
        self.assertEqual(self.git('rev-parse','HEAD'),self.base)
        self.assertTrue(all(r['cleanup']=='done' for r in a['resources']+b['resources']))

    def test_cancel_during_worker_preserves_checkpoint_and_stops_processes(self):
        import workflows
        driver=self.home/'cancel-worker.py'
        driver.write_text('import sys\nsys.path.insert(0,sys.argv[1])\nimport nightcrawler as nc,harnesses as h\nraise SystemExit(nc.Coordinator(sys.argv[2],harness=h.NativeHarness("claude",executable=sys.argv[3])).run())\n')
        self.fake.write_text(self.fake.read_text().replace('time.sleep(0.12)','time.sleep(2)'))
        process=subprocess.Popen([sys.executable,'-B',str(driver),str(ROOT/'tools'),str(self.work),str(self.fake)])
        try:
            deadline=time.time()+15
            while time.time()<deadline and not self.record().get('assignments'):time.sleep(.03)
            self.assertTrue(self.record().get('assignments'))
            workflows.request_control(self.work,'cancel')
            self.assertEqual(process.wait(timeout=20),1)
            run=self.record();self.assertEqual(run['state'],'cancelling')
            self.assertEqual(run.get('assignments',[]),[])
            for attempt in run['runtime']['attempts']:
                path=self.work/attempt['result'];info=path.parent/'process.json'
                if info.exists():self.assertFalse(h.group_alive(sc.load_json(info)))
        finally:
            if process.poll() is None:process.kill();process.wait()


if __name__=='__main__':unittest.main()
