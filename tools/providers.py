"""Small authenticated CLI adapters. Provider protections remain authoritative."""
import json
import re
import time
import random
from urllib.parse import quote, urlencode

import harnesses as h


class Provider:
    def __init__(self, config, cwd, transport=None, runner=None):
        self.config, self.cwd = config, cwd
        self.kind = config['kind']
        self.host, self.repo = config['host'], config['repository']
        if not re.fullmatch(r'[A-Za-z0-9.-]+', self.host) or not re.fullmatch(r'[\w./-]+', self.repo) or '..' in self.repo.split('/'):
            raise h.Error('invalid prepared provider host/repository')
        self.transport = transport
        self.runner = runner
        self.prefix = 'repos/' + self.repo if self.kind == 'github' else 'projects/' + quote(self.repo, safe='')

    def api(self, path, method='GET', body=None):
        argv = ['gh' if self.kind == 'github' else 'glab', 'api', '--hostname', self.host,
                '--method', method, path]
        if body is not None:
            argv += ['--input', '-']
        if self.transport:
            return self.transport(method, path, body)
        for attempt in range(3):
            payload = None if body is None else json.dumps(body).encode()
            result = self.runner(argv, self.cwd, payload, timeout=60) if self.runner else h.capture(argv, self.cwd, 60, payload)
            if result['exit_code'] == 0:
                break
            message = result['stderr'].decode(errors='replace')
            if method != 'GET' or attempt == 2 or not re.search(r'(?i)(429|502|503|504|timeout|temporar|connection reset)', message):
                raise h.Error('provider request failed: ' + h.redact(message))
            time.sleep((2 ** attempt) * .25 + random.random() * .1)
        return json.loads(result['stdout']) if result['stdout'].strip() else {}

    def pages(self, path, key=None):
        values = []
        for page in range(1, 101):
            data = self.api(path + ('&' if '?' in path else '?') + urlencode({'per_page': 100, 'page': page}))
            items = data[key] if key else data
            if not isinstance(items, list):
                raise h.Error('provider collection was not a list')
            values.extend(items)
            if len(items) < 100:
                return values
        raise h.Error('provider collection exceeded bounded pagination; refine the query')

    def pull_path(self, number):
        return self.prefix + ('/pulls/' if self.kind == 'github' else '/merge_requests/') + str(int(number))

    def pull(self, number):
        raw = self.api(self.pull_path(number))
        if self.kind == 'github':
            return {'number': raw['number'], 'head': raw['head']['sha'], 'base': raw['base']['sha'],
                    'source': raw['head']['ref'], 'target': raw['base']['ref'], 'title': raw['title'],
                    'description': raw.get('body') or '', 'url': raw['html_url'], 'merged': bool(raw.get('merged')),
                    'closed': raw['state'] == 'closed', 'draft': raw.get('draft', False),
                    'mergeable': raw.get('mergeable') is True and raw.get('mergeable_state') == 'clean'}
        return {'number': raw['iid'], 'head': raw['sha'], 'base': raw['diff_refs']['base_sha'],
                'source': raw['source_branch'], 'target': raw['target_branch'], 'title': raw['title'],
                'description': raw.get('description') or '', 'url': raw['web_url'], 'merged': raw['state'] == 'merged',
                'closed': raw['state'] in {'closed', 'merged'}, 'draft': raw.get('draft', False),
                'mergeable': raw.get('detailed_merge_status') == 'mergeable'}

    def conditions(self, number, policy):
        pull = self.pull(number)
        sha = pull['head']; path = self.pull_path(number)
        if self.kind == 'github':
            runs = self.pages(self.prefix + '/commits/' + sha + '/check-runs', 'check_runs')
            statuses = self.pages(self.prefix + '/commits/' + sha + '/statuses')
            checks = {}
            states = {}
            for run in sorted(runs, key=lambda r: r['id']):
                checks[run['name']] = run.get('status') == 'completed' and run.get('conclusion') in {'success', 'neutral', 'skipped'}
                states[run['name']] = 'passed' if checks[run['name']] else 'pending' if run.get('status') != 'completed' else 'failed'
            for status in reversed(statuses):
                checks[status['context']] = status['state'] == 'success'
                states[status['context']] = 'passed' if status['state'] == 'success' else 'pending' if status['state'] == 'pending' else 'failed'
            latest = {}
            for review in self.pages(path + '/reviews'):
                if review['state'] in {'APPROVED', 'CHANGES_REQUESTED', 'DISMISSED'}:
                    latest[review['user']['login']] = review
            approvals = sum(r['state'] == 'APPROVED' and (not policy.get('require_current_head_approval', False) or r.get('commit_id') == sha) for r in latest.values())
            discussions = True
            if policy.get('require_resolved_conversations'):
                owner, repo = self.repo.split('/', 1)
                query = 'query($owner:String!,$repo:String!,$number:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$number){reviewThreads(first:100){nodes{isResolved} pageInfo{hasNextPage}}}}}'
                data = self.api('graphql', 'POST', {'query': query, 'variables': {'owner': owner, 'repo': repo, 'number': int(number)}})
                threads = data['data']['repository']['pullRequest']['reviewThreads']
                discussions = not threads['pageInfo']['hasNextPage'] and all(t['isResolved'] for t in threads['nodes'])
        else:
            pipelines = self.pages(path + '/pipelines')
            current = [p for p in pipelines if p.get('sha') == sha]
            latest_pipeline = max(current, key=lambda p: p.get('id', 0)) if current else None
            checks = {'pipeline': bool(latest_pipeline) and latest_pipeline['status'] == 'success'}
            states = {'pipeline': 'passed' if checks['pipeline'] else 'failed' if latest_pipeline and latest_pipeline['status'] in {'failed', 'canceled'} else 'pending'}
            # The native approval state applies eligible approvers and project rules.
            approved = self.api(path + '/approvals') if policy.get('minimum_approvals', 0) or policy.get('require_current_head_approval') else {}
            if policy.get('require_current_head_approval'):
                settings = self.api(self.prefix + '/approvals')
                if settings.get('reset_approvals_on_push') is not True:
                    raise h.Error('GitLab current-head approval requires verified native invalidation policy; prepare this capability in Dayshift')
            approvals = len(approved.get('approved_by', []))
            if approved.get('approvals_left', 0):
                pull['mergeable'] = False
            discussions = True
            if policy.get('require_resolved_conversations'):
                discussions = all(not n.get('resolvable') or n.get('resolved') for d in self.pages(path + '/discussions') for n in d.get('notes', []))
        required = policy.get('required_checks', [])
        passed = all(checks.get(name) is True for name in required)
        if policy.get('require_all_checks'):
            passed = passed and all(checks.values())
        minimum = policy.get('minimum_approvals', 0)
        return {**pull, 'checks': checks, 'approvals': approvals,
                'failed_checks': [name for name, state in states.items() if state == 'failed'],
                'eligible': pull['mergeable'] and passed and approvals >= minimum and discussions and not pull['draft']}

    def find_pull(self, source, target):
        if self.kind == 'github':
            path = self.prefix + '/pulls?' + urlencode({'state': 'all', 'head': self.repo.split('/')[0] + ':' + source, 'base': target})
        else:
            path = self.prefix + '/merge_requests?' + urlencode({'state': 'all', 'source_branch': source, 'target_branch': target})
        found = self.pages(path)
        if len(found) > 1:
            open_items = [p for p in found if p['state'] in {'open', 'opened'}]
            if len(open_items) != 1:
                raise h.Error('ambiguous PR identity; select the existing PR in Dayshift')
            found = open_items
        if not found:
            return None
        return self.pull(found[0]['number'] if self.kind == 'github' else found[0]['iid'])

    def create_pull(self, source, target, title, body, draft=False):
        if self.kind == 'github':
            result = self.api(self.prefix + '/pulls', 'POST', {'head': source, 'base': target, 'title': title, 'body': body, 'draft': draft})
            return result['number']
        result = self.api(self.prefix + '/merge_requests', 'POST', {'source_branch': source, 'target_branch': target,
                          'title': ('Draft: ' if draft else '') + title, 'description': body})
        return result['iid']

    def notes(self, number):
        path = self.prefix + '/issues/' + str(number) + '/comments' if self.kind == 'github' else self.pull_path(number) + '/notes'
        return self.pages(path)

    def publish(self, number, body, marker):
        # Only the authenticated author's owned marker can be updated.
        identity = self.actor()
        notes = self.notes(number)
        matches = [n for n in notes if marker in n.get('body', '') and n.get('user' if self.kind == 'github' else 'author', {}).get('login' if self.kind == 'github' else 'username') == identity]
        if len(matches) > 1:
            raise h.Error('duplicate owned review markers require reconciliation')
        if matches:
            note = matches[0]
            if note['body'] == body:
                return note
            path = self.prefix + '/issues/comments/' + str(note['id']) if self.kind == 'github' else self.pull_path(number) + '/notes/' + str(note['id'])
            return self.api(path, 'PATCH' if self.kind == 'github' else 'PUT', {'body': body})
        path = self.prefix + '/issues/' + str(number) + '/comments' if self.kind == 'github' else self.pull_path(number) + '/notes'
        return self.api(path, 'POST', {'body': body})

    def is_approved(self, number, sha):
        path = self.pull_path(number)
        identity = self.actor()
        if self.kind == 'github':
            return any(r['state'] == 'APPROVED' and r.get('commit_id') == sha and r['user']['login'] == identity for r in self.pages(path + '/reviews'))
        # GitLab checks SHA atomically when approving; use approval state of current head.
        if self.pull(number)['head'] != sha:
            return False
        return any(a['user']['username'] == identity for a in self.api(path + '/approvals').get('approved_by', []))

    def approve(self, number, sha, body):
        if self.pull(number)['head'] != sha:
            raise h.Error('PR changed before approval')
        if self.kind == 'github':
            return self.api(self.pull_path(number) + '/reviews', 'POST', {'event': 'APPROVE', 'body': body, 'commit_id': sha})
        return self.api(self.pull_path(number) + '/approve', 'POST', {'sha': sha})

    def merge(self, number, sha, method='squash'):
        if self.kind == 'github':
            result = self.api(self.pull_path(number) + '/merge', 'PUT', {'sha': sha, 'merge_method': method})
            if not result.get('merged'):
                raise h.Error('provider did not merge the reviewed SHA')
            return result
        if method == 'rebase':
            raise h.Error('GitLab rebase must be prepared as a project operation; it changes the reviewed SHA')
        return self.api(self.pull_path(number) + '/merge', 'PUT', {'sha': sha, 'squash': method == 'squash'})

    def feedback(self, number):
        if self.kind == 'gitlab':
            return [{'id': str(d['id']), 'resolved': all(not n.get('resolvable') or n.get('resolved') for n in d['notes']),
                     'notes': [{'id': str(n['id']), 'body': h.redact(n['body']), 'author': n['author']['username']} for n in d['notes']]}
                    for d in self.pages(self.pull_path(number) + '/discussions')]
        owner, repo = self.repo.split('/', 1)
        query = 'query($owner:String!,$repo:String!,$number:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$number){reviewThreads(first:100){nodes{id isResolved comments(first:100){nodes{databaseId body author{login}} pageInfo{hasNextPage}}} pageInfo{hasNextPage}}}}}'
        response = self.api('graphql', 'POST', {'query': query, 'variables': {'owner': owner, 'repo': repo, 'number': int(number)}})
        threads = response['data']['repository']['pullRequest']['reviewThreads']
        if threads['pageInfo']['hasNextPage'] or any(t['comments']['pageInfo']['hasNextPage'] for t in threads['nodes']):
            raise h.Error('feedback exceeds bounded thread query; narrow the review scope')
        return [{'id': t['id'], 'resolved': t['isResolved'],
                 'notes': [{'id': str(n['databaseId']), 'body': h.redact(n['body']), 'author': (n.get('author') or {}).get('login', '')} for n in t['comments']['nodes']]}
                for t in threads['nodes']]

    def reply(self, number, thread, body):
        if self.kind == 'github':
            return self.api(self.pull_path(number) + '/comments/' + thread['notes'][0]['id'] + '/replies', 'POST', {'body': body})
        return self.api(self.pull_path(number) + '/discussions/' + quote(thread['id'], safe='') + '/notes', 'POST', {'body': body})

    def resolve_thread(self, number, thread_id):
        if self.kind == 'gitlab':
            return self.api(self.pull_path(number) + '/discussions/' + quote(thread_id, safe=''), 'PUT', {'resolved': True})
        return self.api('graphql', 'POST', {'query': 'mutation($id:ID!){resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}', 'variables': {'id': thread_id}})

    def ready(self, number):
        pull = self.pull(number)
        if not pull['draft']:
            return pull
        if self.kind == 'gitlab':
            self.api(self.pull_path(number), 'PUT', {'title': re.sub(r'^(?:Draft:|WIP:)\s*', '', pull['title'], flags=re.I)})
        else:
            raw = self.api(self.pull_path(number))
            self.api('graphql', 'POST', {'query': 'mutation($id:ID!){markPullRequestReadyForReview(input:{pullRequestId:$id}){pullRequest{isDraft}}}', 'variables': {'id': raw['node_id']}})
        return self.pull(number)

    def actor(self):
        if not hasattr(self, '_actor'):
            self._actor = self.config.get('actor') or self.api('user')['login' if self.kind == 'github' else 'username']
        return self._actor

    def owns_note(self, note):
        author = note.get('user' if self.kind == 'github' else 'author', {})
        return author.get('login' if self.kind == 'github' else 'username') == self.actor()
