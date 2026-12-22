#!/usr/bin/env python3
"""Autonomous Nightcrawler workflows: execute, review, recover and deliver approved work."""
import argparse
from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
import uuid

import harnesses as h
import statecheck as sc


class StateChanged(h.Error):
    pass


class Lock:
    def __init__(self, path):
        self.path = Path(path)
        self.stream = None

    def __enter__(self):
        if self.path.is_symlink():
            raise h.Error('coordinator lock cannot be a symlink')
        self.stream = self.path.open('a+')
        try:
            fcntl.flock(self.stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.stream.close()
            raise h.Error('another coordinator owns this execution or repository')
        self.stream.seek(0)
        self.stream.truncate()
        self.stream.write(json.dumps({'pid': os.getpid(), 'started_at': h.now()}))
        self.stream.flush()
        os.fsync(self.stream.fileno())
        return self

    def __exit__(self, *args):
        fcntl.flock(self.stream, fcntl.LOCK_UN)
        self.stream.close()


def work_path(path):
    path = Path(path).resolve()
    return path / 'run.json' if path.is_dir() else path


def load_tickets(root, run):
    directory = root / run['documents']['tickets']
    return {ticket['id']: ticket for ticket in (sc.ticket_data(path) for path in sorted(directory.glob('*.md')))}


def frontier(tickets):
    by_number = {int(key): ticket for key, ticket in tickets.items()}
    return [key for key, ticket in tickets.items()
            if ticket['state'] in {'ready', 'blocked'} and all(by_number[int(block)]['state'] == 'done' for block in ticket['blockers'])]


def replace_section(text, heading, body):
    level = len(heading) - len(heading.lstrip('#'))
    pattern = r'(?ms)^' + re.escape(heading) + r'\s*\n.*?(?=^#{1,' + str(level) + r'}\s|\Z)'
    replacement = heading + '\n\n' + body.strip() + '\n\n'
    if re.search(pattern, text):
        return re.sub(pattern, lambda match: replacement, text, count=1)
    raise h.Error('ticket section missing: ' + heading)


def checkpoint(path, state, stage=None, next_action='none', blockers='none', results=None,
               accepted=False, decisions=()):
    text = path.read_text()
    if accepted:
        parts, _ = sc.sections(text)
        acceptance = re.sub(r'(?m)^(\s*- )\[[ xX]\]', r'\1[x]', parts[('Acceptance',)])
        text = replace_section(text, '## Acceptance', acceptance)
    if results:
        parts, _ = sc.sections(text)
        previous = parts.get(('Verification', 'Results'), '')
        values = {key: sc.field(previous, key) for key in ('Red', 'Green', 'Other checks', 'Integration')}
        values.update(results)
        body = '\n'.join('- ' + key + ': ' + value for key, value in values.items() if value)
        if ('Verification', 'Results') not in parts:
            text = text.replace('## Checkpoint', '### Results\n\n## Checkpoint', 1)
        text = replace_section(text, '### Results', body)
    body = '- State: ' + state + '\n'
    if stage:
        body += '- Stage: ' + stage + '\n'
    body += '- Next: ' + next_action + '\n- Blockers: ' + h.redact(blockers)
    text = replace_section(text, '## Checkpoint', body)
    if decisions:
        parts, _ = sc.sections(text)
        existing = parts.get(('Execution Decisions',), '')
        additions = ['- ' + h.redact(value).replace('\n', ' ') for value in decisions]
        additions = [value for value in additions if value not in existing.splitlines()]
        if additions:
            body = existing + '\n' + '\n'.join(additions)
            if ('Execution Decisions',) in parts:
                text = replace_section(text, '## Execution Decisions', body)
            else:
                text += '\n## Execution Decisions\n\n' + body.strip() + '\n'
    h.atomic_text(path, text)


class Coordinator:
    def __init__(self, path, harness=None, jobs=4, fault=None):
        self.path = work_path(path)
        self.root = self.path.parent
        self.adapter = harness
        self.jobs = max(1, jobs)
        self.fault = fault or (lambda point, attempt=None: None)
        self.children = {}
        self.stop_requested = False
        self.budget_blocked = False
        self.run_record = None

    def _save(self):
        if hasattr(self, '_disk_digest') and sc.digest(sc.load_json(self.path)) != self._disk_digest:
            raise StateChanged('run.json was modified outside the owning coordinator; preserving that edit')
        runtime = self.run_record.get('runtime')
        if runtime:
            runtime['state_version'] += 1
        errors = sc.validate_schema(self.run_record, 'run')
        if errors:
            raise h.Error('refusing invalid state write: ' + '; '.join(errors))
        h.atomic_json(self.path, self.run_record)
        self._disk_digest = sc.digest(self.run_record)

    def _admit(self, require_authorization=True):
        run, errors, _ = sc.inspect_run(self.path, recovery=True)
        if errors:
            raise h.Error('execution admission failed: ' + '; '.join(errors))
        if run['workflow'] != 'implementation' or (require_authorization and run['authorization'] is None):
            raise h.Error('ticket execution requires an explicitly authorized implementation run')
        if run['readiness']['status'] != 'ready':
            raise h.Error('finish Dayshift readiness before execution')
        if run['state'] in {'completed', 'delivered', 'cancelled'}:
            raise h.Error('execution has already reached a terminal delivery state')
        execution = run['agreement']['execution']
        if not execution.get('repository') or not execution.get('base_commit'):
            raise h.Error('Dayshift must record repository and base_commit before authorization')
        prepared_harness = execution.get('harness')
        if prepared_harness not in {'claude', 'codex'}:
            raise h.Error('Dayshift must record the prepared native harness before authorization')
        if not any(cap['name'] == 'harness.' + prepared_harness for cap in run['readiness']['capabilities']):
            raise h.Error('prepared native harness needs its recorded Dayshift capability evidence')
        if not Path(execution['repository']).is_absolute():
            raise h.Error('Dayshift must record an absolute repository path')
        repository = Path(execution['repository']).resolve()
        actual_root = Path(h.git(repository, 'rev-parse', '--show-toplevel')).resolve()
        if actual_root != repository:
            raise h.Error('approved repository is not the repository root')
        if h.git(repository, 'cat-file', '-t', execution['base_commit']) != 'commit':
            raise h.Error('approved base_commit is not a commit')
        self.repository = repository
        self.run_record = run
        self._disk_digest = sc.digest(run)
        existing = run.get('runtime')
        self.adapter = self.adapter or h.NativeHarness(prepared_harness)
        if self.adapter.kind != prepared_harness or (existing and self.adapter.kind != existing['harness']):
            raise h.Error('execution must preserve the prepared and approved native harness')
        if execution['limits'].get('max_cost_usd') is not None and execution.get('budget_mode') != 'advisory' and self.adapter.kind != 'claude':
            raise h.Error('selected native adapter cannot enforce the approved USD limit')
        if not execution['parallel']:
            self.jobs = 1
        self.specs = {}
        tickets = load_tickets(self.root, run)
        if not existing and any(ticket['state'] != 'ready' for ticket in tickets.values()):
            raise h.Error('a new coordinator needs ready tickets; existing completion requires an explicit import')
        for key, ticket in tickets.items():
            self.specs[key] = h.command_spec(ticket['text'])
        common = h.git(repository, 'rev-parse', '--git-common-dir')
        self.common_dir = (repository / common).resolve()

    def _initialize(self):
        run = self.run_record
        if 'runtime' not in run:
            tag = hashlib.sha256((str(self.root) + run['id']).encode()).hexdigest()[:16]
            run['runtime'] = {'version': 1, 'state_version': 0, 'repository': str(self.repository),
                              'base_commit': run['agreement']['execution']['base_commit'],
                              'integration_ref': 'refs/heads/nightcrawler/' + tag,
                              'started_at': h.now(), 'harness': self.adapter.kind,
                              'attempts': [], 'evidence_refs': []}
            self._save()  # Intent exists before branch/ref/workspace creation.
        runtime = run['runtime']
        if runtime.get('adapter_version', 1) != 1:
            raise h.Error('incompatible runtime; safe migration required before resuming')
        runtime.setdefault('adapter_version', 1)
        runtime.setdefault('active_seconds', 0)
        self.active_started = time.monotonic()
        reference = runtime['integration_ref']
        present = h.git(self.repository, 'rev-parse', '--verify', reference, check=False)
        if present['exit_code'] != 0:
            if runtime['attempts']:
                raise h.Error('integration reference disappeared; do not replay completed work')
            h.git(self.repository, 'update-ref', reference, runtime['base_commit'], '')
        run['state'] = 'running'
        self._save()

    @property
    def attempts(self):
        return self.run_record['runtime']['attempts']

    def _deadline(self):
        minutes = self.run_record['agreement']['execution']['limits'].get('max_elapsed_minutes', 120)
        spent = self.run_record['runtime'].get('active_seconds', 0) + self.run_record.get('automation', {}).get('active_seconds', 0)
        return time.time() + minutes * 60 - spent - (time.monotonic() - self.active_started)

    def _last(self, ticket, phase=None, statuses=None):
        return next((a for a in reversed(self.attempts) if a['ticket'] == ticket and
                     (phase is None or a['phase'] == phase) and (statuses is None or a['status'] in statuses)), None)

    def _ticket(self, key):
        return load_tickets(self.root, self.run_record)[key]

    def _owner(self, attempt):
        self.run_record.setdefault('assignments', [])[:] = [a for a in self.run_record.get('assignments', []) if a['ticket'] != attempt['ticket']]
        self.run_record['assignments'].append({'ticket': attempt['ticket'], 'worker': attempt['id'], 'workspace': attempt['workspace']})
        checkpoint(self._ticket(attempt['ticket'])['path'], 'in progress', attempt['phase'],
                   'complete the current ' + attempt['phase'] + ' attempt')

    def _release(self, attempt):
        self.run_record['assignments'] = [a for a in self.run_record.get('assignments', []) if a['worker'] != attempt['id']]

    def _artifact(self, reference):
        path = (self.root / reference).resolve()
        if not path.is_relative_to(self.root) or self.root == path:
            raise h.Error('runtime artifact escaped its work directory')
        return path

    def _make_workspace(self, path, head, owner):
        base = self.root / 'workspaces'
        if base.is_symlink() or path.is_symlink():
            raise h.Error('workspace path cannot be a symlink')
        base.mkdir(exist_ok=True)
        resources = self.run_record.setdefault('resources', [])
        if not any(r['identity'] == str(path) for r in resources):
            if path.exists():
                raise h.Error('refusing to adopt an unregistered existing workspace')
            resources.append({'kind': 'worktree', 'identity': str(path), 'owner': owner,
                              'cleanup_method': 'git worktree remove only after verified integration; preserve other work',
                              'cleanup': 'pending'})
            self._save()
        if not path.exists():
            h.git(self.repository, 'worktree', 'add', '--detach', str(path), head)
        common = Path(h.git(path, 'rev-parse', '--git-common-dir')).resolve()
        if common != self.common_dir:
            raise h.Error('registered workspace belongs to another repository')

    def _budget(self, native):
        cap = self.run_record['agreement']['execution']['limits'].get('max_cost_usd')
        if cap is None or not native or self.run_record['agreement']['execution'].get('budget_mode') == 'advisory':
            return None
        reserved = sum(a.get('charged_usd', a.get('budget_usd', 0)) for a in self.attempts)
        reserved += sum(r.get('cost_usd', r.get('reserved_usd', 0)) for r in self.run_record.get('automation', {}).get('reviews', []))
        remaining = cap - reserved
        if remaining < 0.000001:
            self.budget_blocked = True
            raise h.Error('approved USD budget exhausted or reserved by uncertain attempts')
        unfinished = sum(ticket['state'] != 'done' for ticket in load_tickets(self.root, self.run_record).values())
        return remaining / max(1, 2 * unfinished)

    def _reserve(self, ticket, phase, source=None):
        key = ticket['id']
        identifier = str(uuid.uuid4())
        previous = self._last(key, phase)
        integration = phase == 'integration'
        head = h.git(self.repository, 'rev-parse', self.run_record['runtime']['integration_ref'])
        if integration:
            workspace = self.root / 'workspaces' / ('integration-' + key + '-' + identifier[:8])
        else:
            retained = next((a for a in reversed(self.attempts) if a['ticket'] == key and a['phase'] != 'integration' and Path(a['workspace']).exists()), None)
            workspace = Path(retained['workspace']) if retained else self.root / 'workspaces' / ('ticket-' + key + '-' + identifier[:8])
            if workspace.exists():
                head = h.git(workspace, 'rev-parse', 'HEAD')
        home = self.root / 'evidence' / 'attempts' / identifier
        attempt = {'id': identifier, 'ticket': key, 'phase': phase, 'workspace': str(workspace),
                   'base_head': head, 'job': str((home / 'job.json').relative_to(self.root)),
                   'result': str((home / 'result.json').relative_to(self.root)), 'status': 'reserved',
                   'evidence_ref': 'refs/nightcrawler/' + self.run_record['runtime']['integration_ref'].rsplit('/', 1)[-1] + '/' + identifier}
        if source:
            receipt = sc.load_json(self._artifact(source['result']))
            attempt.update({'source_attempt': source['id'], 'source_commit': receipt['commit'],
                            'source_changed': receipt['changed'], 'prepared': False})
        self.attempts.append(attempt)
        self.run_record['runtime']['evidence_refs'].append(attempt['evidence_ref'])
        self._save()
        self._make_workspace(workspace, head, key)
        self._prepare(attempt)
        return attempt

    def _prepare(self, attempt):
        if attempt['phase'] != 'integration' or attempt.get('prepared'):
            return
        workspace = Path(attempt['workspace'])
        if attempt['source_changed']:
            merge_head = h.git(workspace, 'rev-parse', '-q', '--verify', 'MERGE_HEAD', check=False)
            if merge_head['exit_code'] == 0:
                if merge_head['stdout'].decode().strip() != attempt['source_commit']:
                    raise h.Error('workspace contains an unrelated unfinished merge')
            elif h.git(workspace, 'log', '-1', '--format=%B').find('Nightcrawler-Attempt: ' + attempt['id']) >= 0:
                pass  # Recover a coordinator-created commit whose receipt write was interrupted.
            elif changed := h.changed(workspace):
                raise h.Error('cannot reconcile unowned candidate changes without a merge intent')
            else:
                h.git(workspace, 'merge', '--no-ff', '--no-commit', attempt['source_commit'], check=False)
        attempt['invoke_model'] = bool(h.git(workspace, 'ls-files', '-u'))
        attempt['prepared'] = True
        self._save()

    def _job(self, attempt):
        ticket = self._ticket(attempt['ticket'])
        native = attempt.get('invoke_model', attempt['phase'] != 'integration')
        budget = self._budget(native)
        if budget is not None:
            attempt['budget_usd'] = budget
        source = self._last(ticket['id'], 'tests', {'verified'})
        known = []
        if source:
            known = sc.load_json(self._artifact(source['result'])).get('files', [])
        if attempt['phase'] == 'integration':
            known = sorted(h.changed(attempt['workspace']))
        job = {'id': attempt['id'], 'ticket': ticket['id'], 'phase': attempt['phase'],
               'workspace': attempt['workspace'], 'base_head': attempt['base_head'],
               'run_file': str(self.path), 'result_file': str(self._artifact(attempt['result'])),
               'agreement_digest': self.run_record['authorization']['agreement_digest'],
               'planning_digest': self.run_record['authorization']['planning_digest'],
               'context': h.context_for(self.root, self.run_record, ticket),
               'agreement': self.run_record['agreement'], 'spec': self.specs[ticket['id']],
               'harness': self.adapter.kind, 'invoke_model': native, 'deadline': self._deadline(),
               'known_files': known, 'evidence_ref': attempt['evidence_ref']}
        if budget is not None:
            job['budget_usd'] = budget
        if source:
            job['red_tree'] = sc.load_json(self._artifact(source['result']))['tree']
        previous = self._last(ticket['id'], attempt['phase'], {'failed'})
        if previous:
            job['previous_outcome'] = previous.get('summary', 'prior attempt interrupted')
        if attempt['phase'] == 'integration' and not native:
            original = next(a for a in self.attempts if a['id'] == attempt['source_attempt'])
            job['report'] = sc.load_json(self._artifact(original['result']))['report']
        models = self.run_record['agreement']['execution'].get('models', [])
        if native and models:
            failed = sum(a['ticket'] == ticket['id'] and a['phase'] == attempt['phase'] and a['status'] == 'failed' for a in self.attempts)
            job['model'] = models[min(failed, len(models) - 1)]
        job['argv'] = self.adapter.argv(job) if native else []
        return job

    def _spawn(self, attempt, recovery=False, reuse_job=False):
        home = self._artifact(attempt['job']).parent
        home.mkdir(parents=True, exist_ok=True)
        if recovery or reuse_job:
            job = sc.load_json(home / 'job.json')
            report_file = home / 'worker-report.json'
            if recovery and report_file.is_file():
                recovered = sc.load_json(report_file)
                job.update({'invoke_model': False, 'report': recovered['report'], 'argv': [], 'deadline': self._deadline(),
                            'prior_cost_usd': recovered.get('cost_usd'), 'prior_session_id': recovered.get('session_id')})
            elif recovery:
                raise h.Error('interrupted worker has no durable report; use a bounded fresh attempt')
            for name in ('gate.json', 'process.json'):
                (home / name).unlink(missing_ok=True)
        else:
            job = self._job(attempt)
        h.atomic_json(home / 'job.json', job)
        self._owner(attempt)
        attempt['status'] = 'running'
        self._save()
        self.fault('before_spawn', attempt)
        process = subprocess.Popen([sys.executable, '-B', str(h.ROOT / 'tools/harnesses.py'), '_worker', str(home / 'job.json')],
                                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   start_new_session=True)
        self.children[attempt['id']] = process
        self.fault('after_spawn', attempt)
        h.atomic_json(home / 'gate.json', {'id': attempt['id']})

    def _finish(self, attempt, receipt):
        self._release(attempt)
        ticket = self._ticket(attempt['ticket'])
        reference = attempt['result']
        phase = attempt['phase']
        if phase == 'tests':
            results = {'Red': 'approved command failed as expected at tree ' + receipt['tree'] + '; evidence ' + reference}
            checkpoint(ticket['path'], 'ready', 'implementation', 'implement against the verified red record', results=results,
                       decisions=receipt['report']['decisions'])
        elif phase == 'implementation':
            results = {'Green': 'approved commands passed at tree ' + receipt['tree'] + '; evidence ' + reference,
                       'Other checks': 'acceptance evidence and approved checks recorded in ' + reference}
            if not self.specs[ticket['id']]['red_required']:
                results['Red'] = 'not applicable: ' + self.specs[ticket['id']]['red_reason']
            checkpoint(ticket['path'], 'ready', 'integration', 'integrate verified work', results=results,
                       decisions=receipt['report']['decisions'])
        else:
            checkpoint(ticket['path'], 'done', results={'Integration': 'commit ' + receipt['commit'] + ' in ' + self.run_record['runtime']['integration_ref'] + '; checks passed; evidence ' + reference},
                       accepted=True, decisions=receipt['report']['decisions'])
        self._save()

    def _publish(self, attempt, receipt):
        reference = self.run_record['runtime']['integration_ref']
        current = h.git(self.repository, 'rev-parse', reference)
        commit = receipt['commit']
        already = current == commit or (commit != attempt['base_head'] and
                  h.git(self.repository, 'merge-base', '--is-ancestor', commit, current, check=False)['exit_code'] == 0)
        if not already:
            if current != attempt['base_head']:
                raise h.Error('integration reference moved unexpectedly; candidate preserved')
            h.git(self.repository, 'update-ref', reference, commit, current)
        self.fault('after_ref_update', attempt)
        attempt['status'] = 'integrated'
        self._finish(attempt, receipt)

    def _consume(self, attempt):
        path = self._artifact(attempt['result'])
        receipt = sc.load_json(path)
        if receipt.get('id') != attempt['id']:
            raise h.Error('attempt result has the wrong identity')
        cost = receipt.get('cost_usd')
        report_file = path.parent / 'worker-report.json'
        if cost is None and report_file.exists():
            cost = sc.load_json(report_file).get('cost_usd')
        if isinstance(cost, (int, float)) and not isinstance(cost, bool) and cost >= 0:
            attempt['charged_usd'] = cost
        elif 'budget_usd' in attempt:
            attempt['charged_usd'] = attempt['budget_usd']  # Keep unknown spend conservatively reserved.
        if attempt.get('charged_usd', 0) > attempt.get('budget_usd', float('inf')):
            self.budget_blocked = True
            raise h.Error('native adapter reported spend beyond the reserved cap')
        if receipt.get('status') != 'done':
            attempt['status'] = 'failed'
            attempt['summary'] = receipt.get('summary', 'worker failed without a usable result')
            self._release(attempt)
            checkpoint(self._ticket(attempt['ticket'])['path'], 'blocked', attempt['phase'],
                       'retry within the recovery limit or resume the preserved checkpoint', attempt['summary'])
            self._save()
            return
        for name in ('tree', 'commit'):
            h.git(attempt['workspace'], 'cat-file', '-e', receipt[name])
            attempt[name] = receipt[name]
        attempt['status'] = 'verified'
        self._release(attempt)
        self._save()  # Proven candidate recorded before advancing the integration ref.
        self.fault('after_receipt', attempt)
        if attempt['phase'] == 'integration':
            self._publish(attempt, receipt)
        else:
            self._finish(attempt, receipt)

    def _recover(self):
        self.run_record['assignments'] = []
        for attempt in self.attempts:
            if attempt['status'] in {'failed', 'superseded', 'integrated'}:
                if attempt['status'] == 'integrated' and self._ticket(attempt['ticket'])['state'] != 'done':
                    raise h.Error('an integrated ticket was reopened externally; preserve it and use a linked correction ticket')
                continue
            path = self._artifact(attempt['result'])
            process_path = path.parent / 'process.json'
            process = sc.load_json(process_path) if process_path.exists() else None
            if process and h.group_alive(process):
                self._owner(attempt)
                attempt['status'] = 'running'
                self._save()
                h.atomic_json(path.parent / 'gate.json', {'id': attempt['id']})
                continue
            if path.exists():
                if attempt['status'] == 'verified':
                    receipt = sc.load_json(path)
                    if attempt['phase'] == 'integration':
                        self._publish(attempt, receipt)
                    else:
                        # Only repair an incomplete phase checkpoint; never undo later phases.
                        later = any(a['ticket'] == attempt['ticket'] and a['phase'] != attempt['phase'] for a in self.attempts[self.attempts.index(attempt)+1:])
                        if not later and self._ticket(attempt['ticket'])['state'] != 'done':
                            self._finish(attempt, receipt)
                else:
                    self._consume(attempt)
                continue
            if (path.parent / 'worker-report.json').exists():
                self._spawn(attempt, recovery=True)
            elif (path.parent / 'job.json').exists() and not (path.parent / 'gate.json').exists():
                self._spawn(attempt, reuse_job=True)
            elif attempt['status'] == 'reserved':
                self._make_workspace(Path(attempt['workspace']), attempt['base_head'], attempt['ticket'])
                self._prepare(attempt)
                self._spawn(attempt)
            else:
                attempt['status'] = 'failed'
                attempt['summary'] = 'interrupted process ended before a durable report; workspace preserved'
                if 'budget_usd' in attempt:
                    attempt['charged_usd'] = attempt['budget_usd']
                checkpoint(self._ticket(attempt['ticket'])['path'], 'blocked', attempt['phase'],
                           'retry from the preserved workspace', attempt['summary'])
                self._save()

    def _poll(self, allow_recovery=True):
        progress = False
        for attempt in self.attempts:
            if attempt['status'] != 'running':
                continue
            child = self.children.get(attempt['id'])
            if child:
                child.poll()
            path = self._artifact(attempt['result'])
            process_path = path.parent / 'process.json'
            process = sc.load_json(process_path) if process_path.exists() else None
            alive = (child is not None and child.poll() is None) or (process is not None and h.group_alive(process))
            if not alive and path.exists():
                self._consume(attempt)
                progress = True
            elif not alive and (process is not None or child is not None) and allow_recovery:
                self._recover()
                progress = True
            elif not alive and not allow_recovery:
                self._release(attempt)
                checkpoint(self._ticket(attempt['ticket'])['path'], 'blocked', attempt['phase'],
                           'resume to reconcile the interrupted attempt', 'process ended before a durable result')
                self._save()
        return progress

    def _phase(self, ticket):
        key = ticket['id']
        green = self._last(key, 'implementation', {'verified'})
        if green:
            return 'integration', green
        if not self.specs[key]['red_required'] or self._last(key, 'tests', {'verified'}):
            return 'implementation', None
        return 'tests', None

    def _schedule(self):
        tickets = load_tickets(self.root, self.run_record)
        active = [a for a in self.attempts if a['status'] in {'reserved', 'running'}]
        scheduled = False
        limit = self.run_record['agreement']['execution']['limits'].get('max_attempts_without_progress', 3)
        for key in frontier(tickets):
            if len(active) >= self.jobs:
                break
            if any(a['ticket'] == key for a in active):
                continue
            phase, source = self._phase(tickets[key])
            if phase == 'integration' and any(a['phase'] == 'integration' for a in active):
                continue  # Integrate serially, while other workspaces keep progressing.
            failures = sum(a['ticket'] == key and a['phase'] == phase and a['status'] == 'failed' for a in self.attempts)
            if failures >= limit:
                continue
            if self.budget_blocked and phase != 'integration':
                continue
            attempt = self._reserve(tickets[key], phase, source)
            try:
                self._spawn(attempt)
            except h.Error as error:
                attempt['status'] = 'failed'
                attempt['summary'] = h.redact(str(error))
                self._release(attempt)
                checkpoint(tickets[key]['path'], 'blocked', phase, 'resolve the recorded execution limitation', attempt['summary'])
                self._save()
                continue
            active.append(attempt)
            scheduled = True
        return scheduled

    def _cleanup(self):
        tickets = load_tickets(self.root, self.run_record)
        integrated = {}
        current_head = h.git(self.repository, 'rev-parse', self.run_record['runtime']['integration_ref'])
        for key in tickets:
            receipt = self._last(key, 'integration', {'integrated'})
            integrated[key] = bool(receipt and receipt.get('commit') and
                                   h.git(self.repository, 'merge-base', '--is-ancestor', receipt['commit'], current_head, check=False)['exit_code'] == 0)
        for resource in self.run_record.get('resources', []):
            if resource['kind'] != 'worktree' or resource['cleanup'] == 'done':
                continue
            path = Path(resource['identity'])
            owned = next((a for a in self.attempts if a['workspace'] == str(path)), None)
            if not owned or not path.resolve().is_relative_to(self.root / 'workspaces') or path.is_symlink():
                raise h.Error('refusing cleanup of an unowned workspace')
            live = False
            for attempt in self.attempts:
                if attempt['workspace'] != str(path):
                    continue
                process_file = self._artifact(attempt['result']).parent / 'process.json'
                if process_file.exists() and h.group_alive(sc.load_json(process_file)):
                    live = True
            if live:
                continue
            relative = 'evidence/cleanup/' + hashlib.sha256(str(path).encode()).hexdigest()[:20] + '.json'
            evidence = {'resource': str(path), 'checked_at': h.now()}
            if not path.exists():
                resource['cleanup'] = 'done'
                evidence['result'] = 'owned workspace is absent'
            elif tickets[resource['owner']]['state'] != 'done' or not integrated[resource['owner']]:
                resource['cleanup'] = 'failed'
                evidence['result'] = 'preserved: ticket has unintegrated work/checkpoint'
            elif h.git(path, 'merge-base', '--is-ancestor', 'HEAD', current_head, check=False)['exit_code'] != 0:
                resource['cleanup'] = 'failed'
                evidence['result'] = 'preserved: workspace has commits not reachable from verified integration'
            else:
                result = h.git(self.repository, 'worktree', 'remove', str(path), check=False)
                resource['cleanup'] = 'done' if result['exit_code'] == 0 else 'failed'
                evidence.update({'exit_code': result['exit_code'], 'result': 'removed' if result['exit_code'] == 0 else 'preserved: Git refused safe removal'})
            h.atomic_json(self.root / relative, evidence)
            resource['evidence'] = relative
        # Keep receipts and Git objects; discard reconstructable launch/context mailboxes
        # only after the ticket is integrated and its processes are no longer alive.
        for attempt in self.attempts:
            if tickets[attempt['ticket']]['state'] != 'done':
                continue
            home = self._artifact(attempt['result']).parent
            process = home / 'process.json'
            if process.exists() and h.group_alive(sc.load_json(process)):
                continue
            if not (home / 'result.json').is_file():
                continue
            for name in ('job.json', 'worker-report.json', 'gate.json', 'process.json'):
                (home / name).unlink(missing_ok=True)
        pending = sum(resource['cleanup'] != 'done' for resource in self.run_record.get('resources', []))
        if pending:
            self.run_record['runtime']['summary'] = self.run_record['runtime'].get('summary', 'checkpoint preserved') + '; cleanup pending for ' + str(pending) + ' owned resource(s)'
        self._save()

    def _stop_workers(self, persist=True):
        for attempt in self.attempts:
            if attempt['status'] != 'running':
                continue
            process_file = self._artifact(attempt['result']).parent / 'process.json'
            if process_file.exists():
                h.stop_group(sc.load_json(process_file))
        until = time.monotonic() + 3
        while time.monotonic() < until:
            if persist:
                self._poll(allow_recovery=False)
            else:
                for child in self.children.values():
                    child.poll()
                time.sleep(0.03)
                continue
            live = any(child.poll() is None for child in self.children.values())
            for attempt in self.attempts:
                process_path = self._artifact(attempt['result']).parent / 'process.json'
                if process_path.exists() and h.group_alive(sc.load_json(process_path)):
                    live = True
            if not live:
                break
            time.sleep(0.03)

    def run(self):
        self._admit()
        with ExitStack() as stack:
            stack.enter_context(Lock(self.root / '.coordinator.lock'))
            self._admit()  # Re-read under exclusive ownership; do not repeat capability probes.
            self._initialize()
            old_handlers = {}
            for signum in (signal.SIGINT, signal.SIGTERM):
                def stop(signum, frame):
                    self.stop_requested = True
                    if signum == signal.SIGINT:
                        h.atomic_json(self.root / '.control.json', {'request': 'pause', 'requested_at': h.now()})
                old_handlers[signum] = signal.signal(signum, stop)
            try:
                self._recover()
                checked_done = set()
                while True:
                    control_path = self.root / '.control.json'
                    if control_path.exists():
                        request = sc.load_json(control_path)
                        if request.get('request') in {'pause', 'cancel'}:
                            self.run_record['control'] = request
                            self.stop_requested = True
                    if self.stop_requested or time.time() >= self._deadline():
                        self.run_record['state'] = 'paused' if self.run_record.get('control', {}).get('request') == 'pause' else 'cancelling' if self.run_record.get('control', {}).get('request') == 'cancel' else 'stopped'
                        self._save()  # Unacknowledged supervisors cannot start a native call.
                        self._stop_workers()
                        self.run_record['state'] = 'paused' if self.run_record.get('control', {}).get('request') == 'pause' else 'cancelling' if self.run_record.get('control', {}).get('request') == 'cancel' else 'stopped'
                        self.run_record['runtime']['summary'] = 'execution paused or elapsed budget exhausted; checkpoints preserved'
                        break
                    current, errors, _ = sc.inspect_run(self.path, recovery=True)
                    if errors:
                        raise h.Error('agreement/checkpoint changed during execution: ' + '; '.join(errors))
                    self._poll()
                    tickets = load_tickets(self.root, self.run_record)
                    integrated_ids = {a['ticket'] for a in self.attempts if a['phase'] == 'integration' and a['status'] == 'integrated'}
                    done_ids = {key for key, ticket in tickets.items() if ticket['state'] == 'done'}
                    if done_ids - integrated_ids or integrated_ids - done_ids:
                        raise h.Error('ticket completion differs from coordinator integration receipts; preserve the checkpoint')
                    if done_ids != checked_done:
                        current_head = h.git(self.repository, 'rev-parse', self.run_record['runtime']['integration_ref'])
                        for key in done_ids - checked_done:
                            completed = self._last(key, 'integration', {'integrated'})
                            if h.git(self.repository, 'merge-base', '--is-ancestor', completed['commit'], current_head, check=False)['exit_code'] != 0:
                                raise h.Error('completed ticket commit is absent from the integration reference')
                        checked_done = done_ids
                    if all(ticket['state'] == 'done' for ticket in tickets.values()):
                        self.run_record['state'] = 'validation-pending'
                        self.run_record['runtime']['summary'] = 'tickets integrated; final reviews and delivery have not run'
                        break
                    self._schedule()
                    if not any(a['status'] in {'reserved', 'running'} for a in self.attempts):
                        self.run_record['state'] = 'stopped' if self.budget_blocked else 'blocked'
                        self.run_record['runtime']['summary'] = 'no executable progress within recovery limits; independent completed work preserved'
                        break
                    time.sleep(0.03)
                self._save()
                self._cleanup()
                return 0 if self.run_record['state'] == 'validation-pending' else 1
            except StateChanged:
                self._stop_workers(persist=False)
                raise
            except Exception:
                # Do not overwrite a concurrent user's edit while recording an error.
                if sc.digest(sc.load_json(self.path)) != self._disk_digest:
                    self._stop_workers(persist=False)
                    raise StateChanged('run.json changed externally; original edit and workspaces preserved')
                self.run_record['state'] = 'stopped'
                self._save()
                self._stop_workers()
                self.run_record['state'] = 'stopped'
                self.run_record['runtime']['summary'] = 'coordinator stopped on an execution inconsistency; work preserved'
                self._save()
                self._cleanup()
                raise
            finally:
                if sc.digest(sc.load_json(self.path)) == self._disk_digest:
                    self.run_record['runtime']['active_seconds'] += time.monotonic() - self.active_started
                    self._save()
                for signum, handler in old_handlers.items():
                    signal.signal(signum, handler)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('check', 'status', 'frontier', 'run', 'resume', 'tick', 'pause', 'cancel', 'discover', 'feedback-tick', 'prune'):
        command = sub.add_parser(name)
        command.add_argument('path', type=Path)
        if name == 'prune':
            command.add_argument('--apply', action='store_true')
            command.add_argument('--days', type=int, default=30)
        if name in {'run', 'resume'}:
            command.add_argument('--harness', choices=['auto', 'claude', 'codex'], default='auto')
            command.add_argument('--jobs', type=int)
    args = parser.parse_args(argv)
    try:
        import workflows
        if args.command == 'feedback-tick':
            import feedback
            print(json.dumps(feedback.tick(args.path), indent=2)); return 0
        if args.command == 'prune':
            import feedback
            print(json.dumps(feedback.retention(args.path, args.days, args.apply), indent=2)); return 0
        path = work_path(args.path)
        if args.command == 'discover':
            record = sc.load_json(path)
            print(json.dumps({'harness': record['agreement']['execution']['harness'],
                              'models': workflows.discover_models(record['agreement']['execution']['harness']),
                              'fallback': 'native default', 'checked_at': h.now()}, indent=2)); return 0
        if args.command in {'pause', 'cancel'}:
            print(workflows.request_control(path, args.command))
            return 0
        if args.command == 'check':
            workflows.check(path)
            print('Coordinator inputs prepared; explicit authorization is still required before execution.')
            return 0
        if args.command in {'run', 'resume', 'tick'}:
            if args.command == 'tick':
                return workflows.execute(path, scheduled=True, until_wait=True)
            if args.jobs is not None and args.jobs < 1:
                raise h.Error('jobs must be positive')
            result = workflows.execute(path, harness=None if args.harness == 'auto' else h.NativeHarness(args.harness), explicit_resume=args.command == 'resume', jobs=args.jobs)
            record = sc.load_json(path)
            print(record.get('automation', {}).get('summary', record.get('runtime', {}).get('summary', record['state'])))
            if record.get('runtime'):
                print('Integration reference: ' + record['runtime']['integration_ref'])
            return result
        record, errors, _ = sc.inspect_run(path)
        if errors:
            raise h.Error('; '.join(errors))
        tickets = load_tickets(path.parent, record) if record['workflow'] == 'implementation' else {}
        view = {'state': record['state'], 'frontier': frontier(tickets)}
        if args.command == 'status':
            view.update({'assignments': record.get('assignments', []), 'pending_cleanup': [r['identity'] for r in record.get('resources', []) if r['cleanup'] != 'done'], 'summary': record.get('automation', {}).get('summary', record.get('runtime', {}).get('summary', 'no coordinator started'))})
            view.update({'requested_sink': record['agreement']['delivery']['sink'],
                         'attained_sink': record.get('delivery', {}).get('attained_sink'),
                         'waits': record.get('waits', []),
                         'human_approval_pending': record.get('automation', {}).get('human_approval_pending', False)})
            if record.get('runtime'):
                view.update({'integration_ref': record['runtime']['integration_ref'],
                             'retained_evidence_refs': record['runtime']['evidence_refs']})
        print(json.dumps(view, indent=2))
        return 0
    except KeyboardInterrupt:
        if args.command in {'run', 'resume', 'tick'}:
            import workflows
            workflows.request_control(work_path(args.path), 'pause')
        print('Paused; checkpoint preserved.', file=sys.stderr)
        return 130
    except (h.Error, OSError, ValueError, KeyError, TypeError) as error:
        print('Cannot coordinate: ' + h.redact(str(error)), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
