"""Feedback identity, authorized handoff and conservative retention."""
import datetime as dt
from pathlib import Path
import re
import shutil

import harnesses as h
import statecheck as sc

KINDS = {'check-errors', 'harness-feedback', 'codebase-feedback'}


def ingest(project, kind, findings, checked_at=None):
    """Native skills supply diagnosis; this owns deduplication and checkpoints."""
    project = Path(project).resolve()
    if kind not in KINDS:
        raise h.Error('unsupported feedback kind')
    path = project / '.nightcrawler' / 'feedback' / 'index.json'
    record = sc.load_json(path) if path.exists() else {'version': 1, 'issues': []}
    if record['version'] != 1:
        raise h.Error('feedback index needs a compatible migration')
    checked_at = checked_at or h.now()
    for finding in findings:
        # Scope/environment are part of identity; unrelated services must not collapse.
        identity = sc.digest({key: finding[key] for key in ('key', 'environment', 'source')})
        issue = next((i for i in reversed(record['issues']) if i['identity'] == identity and i['state'] != 'resolved'), None)
        if issue is None:
            previous = next((i for i in reversed(record['issues']) if i['identity'] == identity), None)
            issue = {'id': identity[:20] + '-' + str(sum(i['identity'] == identity for i in record['issues']) + 1),
                     'identity': identity, 'kind': kind, 'state': 'open', 'first_seen': checked_at,
                     'observations': 0, 'previous': previous['id'] if previous else None}
            record['issues'].append(issue)
        issue.update(last_seen=checked_at, observations=issue['observations'] + 1,
                     summary=h.redact(finding['summary']), evidence=h.redact(finding['evidence']))
    h.atomic_json(path, record)
    return record


def handoff(project, issue_id, run_path, standing, execute=False):
    """Use an actual standing authorization; never manufacture a user interview."""
    import workflows
    project = Path(project).resolve(); run_path = Path(run_path).resolve()
    if not run_path.is_relative_to(project / '.nightcrawler'):
        raise h.Error('feedback run must remain in the project work directory')
    index_path = project / '.nightcrawler/feedback/index.json'
    index = sc.load_json(index_path)
    issue = next(i for i in index['issues'] if i['id'] == issue_id)
    if standing.get('mode') != 'fix' or not standing.get('authorization'):
        raise h.Error('automatic correction is not authorized by the standing policy')
    if issue.get('run') and Path(issue['run']).resolve() != run_path:
        raise h.Error('open issue already owns another correction run')
    run, errors, fingerprints = sc.inspect_run(run_path / 'run.json', fingerprints_only=True)
    if errors:
        raise h.Error('; '.join(errors))
    if run['workflow'] != 'implementation':
        raise h.Error('feedback correction requires an implementation run, not a review report')
    if run['readiness']['status'] != 'ready' or run['readiness']['planning_review']['result'] != 'passed':
        raise h.Error('feedback correction needs independently checked planning and capabilities')
    if str(Path(run['agreement']['execution']['repository']).resolve()) != str(project):
        raise h.Error('feedback correction targets another project')
    if not set(run['agreement']['scope']) <= set(standing['scope']):
        raise h.Error('feedback correction exceeds standing scope')
    if run['agreement']['delivery']['sink'] not in standing['allowed_sinks']:
        raise h.Error('feedback correction exceeds standing delivery authority')
    if standing.get('harness') and run['agreement']['execution']['harness'] != standing['harness']:
        raise h.Error('feedback correction changes the prepared native harness')
    import policy
    policy.resolve([{'defaults': run['agreement'], 'constraints': standing.get('constraints', [])}])
    # These references must be prepared from the actual saved policy, not model claims.
    reference = standing['authorization']
    if any(value != reference for value in run['agreement']['confirmations'].values()):
        raise h.Error('feedback confirmations must cite the real standing authorization')
    if run['authorization'] is None:
        run['authorization'] = {**fingerprints, 'approved_by': reference, 'approved_at': h.now()}
        run['state'] = 'queued'; h.atomic_json(run_path / 'run.json', run)
    else:
        _, errors, _ = sc.inspect_run(run_path / 'run.json')
        if errors:
            raise h.Error('; '.join(errors))
    issue.update(run=str(run_path), state='in progress'); h.atomic_json(index_path, index)
    if execute:
        result = workflows.execute(run_path)
        completed = sc.load_json(run_path / 'run.json')['state'] == 'completed'
        index = sc.load_json(index_path)
        issue = next(i for i in index['issues'] if i['id'] == issue_id)
        issue['state'] = 'resolved' if completed else 'in progress'
        h.atomic_json(index_path, index)
        return result
    return 0


def retention(project, days=30, apply=False, now=None):
    project = Path(project).resolve(); directory = project / '.nightcrawler'
    if not directory.exists():
        return []
    if days < 1:
        raise h.Error('retention must be positive')
    now = now or dt.datetime.now(dt.timezone.utc)
    eligible = []
    for path in directory.glob('*/run.json'):
        if path.is_symlink() or not path.resolve().is_relative_to(directory):
            continue
        run, errors, _ = sc.inspect_run(path)
        closed = run.get('automation', {}).get('closed_at')
        if errors or run['state'] not in {'completed', 'cancelled'} or not closed:
            continue
        delivery = run['agreement']['delivery']
        if delivery.get('retain_worktree') and Path(delivery['checkout']).resolve().is_relative_to(path.parent.resolve()):
            continue  # Explicit user destination, not disposable work records.
        if (now - dt.datetime.fromisoformat(closed.replace('Z', '+00:00'))).total_seconds() < days * 86400:
            continue
        if any(r['cleanup'] != 'done' for r in run.get('resources', [])) or any(e['state'] != 'done' for e in run.get('automation', {}).get('effects', [])):
            continue
        eligible.append(str(path.parent))
        if not apply:
            continue
        runtime = run.get('runtime', {})
        repo = runtime.get('repository')
        # Delete only recorded evidence refs, using their recorded object as a CAS guard.
        for attempt in runtime.get('attempts', []):
            ref, tree = attempt['evidence_ref'], attempt.get('tree')
            if not re.fullmatch(r'refs/nightcrawler/[a-f0-9]{16}/[a-f0-9-]+', ref) or not tree:
                continue
            result = h.git(repo, 'rev-parse', '--verify', ref, check=False)
            if not result['exit_code']:
                if result['stdout'].decode().strip() != tree:
                    raise h.Error('evidence ref changed; preserve retained records')
                h.git(repo, 'update-ref', '-d', ref, tree)
        input_ref = run['agreement']['execution'].get('input_ref')
        if input_ref and repo:
            h.git(repo, 'update-ref', '-d', input_ref, run['agreement']['execution']['base_commit'])
        integration_ref = runtime.get('integration_ref')
        if repo and integration_ref and re.fullmatch(r'refs/heads/nightcrawler/[a-f0-9]{16}', integration_ref):
            current = h.git(repo, 'symbolic-ref', '-q', 'HEAD', check=False)
            expected = run.get('validation', {}).get('code_identity')
            if expected and current['stdout'].decode().strip() != integration_ref:
                h.git(repo, 'update-ref', '-d', integration_ref, expected)
        # User delivery branches and project artifacts remain; only owned run records expire.
        shutil.rmtree(path.parent)
    return eligible


def tick(project, transport=None):
    """Scheduled native skill entry. Native harness policy controls available sources."""
    import json
    import time
    import uuid
    import nightcrawler as nc
    project = Path(project).resolve()
    setup_path = project / '.nightcrawler/setup.json'
    setup = sc.load_json(setup_path)
    settings = setup.get('feedback', {})
    results = []
    for kind, configuration in settings.items():
        if kind not in KINDS or not configuration.get('enabled'):
            continue
        if not configuration.get('authorization'):
            raise h.Error('recurring feedback needs saved authorization')
        state_path = project / '.nightcrawler/feedback' / (kind + '-schedule.json')
        with nc.Lock(_feedback_lock(project, kind)):
            previous = sc.load_json(state_path) if state_path.exists() else {}
            if previous.get('last_finished') and time.time() - dt.datetime.fromisoformat(previous['last_finished']).timestamp() < configuration.get('interval_minutes', 60) * 60:
                continue
            # Shared harness maintenance waits for a safe point; read-only analysis can still run.
            active = any(sc.load_json(p).get('state') in {'running', 'review-pending', 'delivery-pending'} for p in (project / '.nightcrawler').glob('*/run.json'))
            mode = 'report' if active and kind == 'harness-feedback' else configuration.get('mode', 'report')
            adapter = h.NativeHarness(configuration['harness']) if transport is None else transport
            job = {'id': str(uuid.uuid4()), 'workspace': str(project), 'schema': 'feedback-report', 'read_only': mode != 'fix'}
            if configuration.get('max_cost_usd') is not None:
                if adapter.kind != 'claude':
                    raise h.Error('feedback hard financial limit is unsupported by the selected adapter')
                job['budget_usd'] = configuration['max_cost_usd']
            skill = (h.ROOT / 'skills' / kind / 'SKILL.md').read_text()
            prompt = {'task': kind, 'skill': skill, 'mode': mode, 'standing_policy': configuration,
                      'previous': previous, 'requirements': 'Use only sources allowed by existing harness policy. Reuse relevant history unless opted out. '
                      'Never modify plugin internals. Diagnose evidenced necessary problems; no quota. '
                      'Return short sanitized findings with stable source/environment/key identity. Source query failure is not an empty successful report. '
                      'For fix mode prepare independently reviewed ready run artifacts under .nightcrawler with exact standing authorization confirmations, '
                      'but do not implement, publish or launch them. The coordinator validates and executes prepared_runs. '
                      'Never place credentials/raw production data in artifacts. Do not modify source or harness configuration while preparing plans.'}
            h.atomic_json(state_path, {**previous, 'attempt_id': job['id'], 'started_at': h.now(), 'outcome': 'unknown'})
            result = h.capture(adapter.argv(job), project, configuration.get('timeout_minutes', 20) * 60, sc.json_text(h.sanitize(prompt)).encode())
            if result['exit_code']:
                h.atomic_json(state_path, {**previous, 'outcome': 'failed', 'at': h.now(), 'summary': h.redact(result['stderr'].decode(errors='replace')) or 'native feedback command failed'})
                raise h.Error('feedback native skill failed; successful scan checkpoint not advanced')
            try:
                report, cost, session = h.NativeHarness.decode(adapter.kind, result['stdout'])
            except (ValueError, KeyError, TypeError):
                h.atomic_json(state_path, {**previous, 'outcome': 'failed', 'at': h.now(), 'summary': 'native feedback did not return a usable structured diagnosis'})
                raise h.Error('feedback diagnosis was not structured; successful scan checkpoint not advanced')
            errors = sc.validate_schema(report, 'feedback-report')
            if errors or not report['source_succeeded']:
                h.atomic_json(state_path, {**previous, 'outcome': 'failed', 'at': h.now(), 'summary': 'feedback source or diagnosis failed; prior successful results preserved', 'session': session, 'cost_usd': cost})
                raise h.Error('feedback source/structured diagnosis failed; no empty success recorded')
            record = ingest(project, kind, report['findings'])
            output = project / '.nightcrawler/feedback' / (kind + '.md')
            body = '\n\n'.join('## ' + h.redact(f['summary']) + '\n' + h.redact(f['evidence']) for f in report['findings']) or 'No qualifying problems found.'
            h.atomic_text(output, '# ' + kind + '\n\n' + body + '\n')
            for prepared in report['prepared_runs']:
                if mode != 'fix':
                    raise h.Error('report-only feedback cannot launch correction runs')
                identity = sc.digest({key: prepared[key] for key in ('key', 'environment', 'source')})
                issue = next(i for i in reversed(record['issues']) if i['identity'] == identity and i['state'] != 'resolved')
                handoff(project, issue['id'], project / prepared['path'], configuration, execute=True)
            h.atomic_json(state_path, {'last_finished': h.now(), 'outcome': 'done', 'session': session,
                                      'cost_usd': cost, 'report': str(output.relative_to(project))})
            results.append({'kind': kind, 'issues': len(report['findings']), 'report': str(output)})
    return results


def _feedback_lock(project, kind):
    path = project / '.nightcrawler/feedback'
    path.mkdir(parents=True, exist_ok=True)
    return path / ('.' + kind + '.lock')


if __name__ == '__main__':
    import argparse
    import json
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    ingest_parser = sub.add_parser('ingest'); ingest_parser.add_argument('project', type=Path); ingest_parser.add_argument('kind', choices=sorted(KINDS)); ingest_parser.add_argument('report', type=Path)
    handoff_parser = sub.add_parser('handoff'); handoff_parser.add_argument('project', type=Path); handoff_parser.add_argument('issue_id'); handoff_parser.add_argument('run', type=Path); handoff_parser.add_argument('standing', type=Path); handoff_parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'ingest':
            report = sc.load_json(args.report)
            if not report.get('source_succeeded'):
                raise h.Error('source failure cannot be recorded as an empty successful scan')
            print(json.dumps(ingest(args.project, args.kind, report['findings']), indent=2))
        else:
            raise SystemExit(handoff(args.project, args.issue_id, args.run, sc.load_json(args.standing), args.execute))
    except (h.Error, OSError, ValueError, KeyError, TypeError) as error:
        print(h.redact(str(error)), file=sys.stderr); raise SystemExit(2)
