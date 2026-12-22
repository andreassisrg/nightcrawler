#!/usr/bin/env python3
"""Read-only checks for Nightcrawler's bundled v1 formats; standard library only."""
import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
STATES = {'awaiting preparation', 'ready', 'in progress', 'blocked', 'done', 'cancelled'}
STAGES = {'tests', 'implementation', 'verification', 'integration'}
ACTIVE = {'queued', 'running', 'waiting-external', 'blocked', 'stopped', 'validation-pending', 'review-pending', 'delivery-pending', 'paused', 'cancelling', 'delivered', 'completed'}
SCHEMA_KEYS = {'$schema', '$id', 'title', 'description', 'type', 'properties', 'required',
               'additionalProperties', 'items', 'minItems', 'uniqueItems', 'minLength',
               'pattern', 'format', 'enum', 'minimum', 'exclusiveMinimum', 'minProperties'}


def json_text(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def digest(value):
    return hashlib.sha256(json_text(value).encode()).hexdigest()


def agreement_fingerprint(run):
    # Bind approval to the run/workflow and pinned review target, not just policy.
    return digest({key: run[key] for key in ('id', 'workflow', 'target', 'agreement') if key in run})


def schema_definition(schema):
    """Fail closed on keywords outside the explicit bundled-schema subset."""
    unknown = set(schema) - SCHEMA_KEYS
    if unknown:
        raise ValueError('unsupported bundled-schema keywords: ' + ', '.join(sorted(unknown)))
    for child in schema.get('properties', {}).values():
        schema_definition(child)
    if 'items' in schema:
        schema_definition(schema['items'])


def schema_errors(value, schema, where='$'):
    kinds = schema.get('type', [])
    if isinstance(kinds, str):
        kinds = [kinds]
    matches = {
        'object': isinstance(value, dict), 'array': isinstance(value, list),
        'string': isinstance(value, str), 'null': value is None,
        'boolean': isinstance(value, bool),
        'integer': isinstance(value, int) and not isinstance(value, bool),
        'number': isinstance(value, (int, float)) and not isinstance(value, bool),
    }
    if kinds and not any(matches.get(k, False) for k in kinds):
        return [f'{where}: expected {" or ".join(kinds)}']
    errors = []
    if 'enum' in schema and value not in schema['enum']:
        errors.append(f'{where}: unsupported value {value!r}')
    if isinstance(value, dict):
        props = schema.get('properties', {})
        for key in schema.get('required', []):
            if key not in value:
                errors.append(f'{where}.{key}: required field missing')
        if len(value) < schema.get('minProperties', 0):
            errors.append(f'{where}: at least one measurable limit is required')
        for key, child in value.items():
            if key in props:
                errors.extend(schema_errors(child, props[key], f'{where}.{key}'))
            elif schema.get('additionalProperties') is False:
                errors.append(f'{where}.{key}: unknown field')
    elif isinstance(value, list):
        if len(value) < schema.get('minItems', 0):
            errors.append(f'{where}: too few entries')
        if schema.get('uniqueItems') and len({json_text(v) for v in value}) != len(value):
            errors.append(f'{where}: duplicate entries')
        if 'items' in schema:
            for i, child in enumerate(value):
                errors.extend(schema_errors(child, schema['items'], f'{where}[{i}]'))
    elif isinstance(value, str):
        if len(value.strip()) < schema.get('minLength', 0):
            errors.append(f'{where}: empty value')
        if 'pattern' in schema and not re.search(schema['pattern'], value):
            errors.append(f'{where}: invalid format')
        if schema.get('format') == 'date-time':
            try:
                parsed = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
                if parsed.tzinfo is None:
                    raise ValueError('timezone missing')
            except ValueError:
                errors.append(f'{where}: expected ISO timestamp with timezone')
    elif isinstance(value, (float, int)) and not isinstance(value, bool):
        if 'minimum' in schema and value < schema['minimum']:
            errors.append(f'{where}: below minimum')
        if 'exclusiveMinimum' in schema and value <= schema['exclusiveMinimum']:
            errors.append(f'{where}: must be positive')
    return errors


def load_json(path):
    # Reject duplicate keys and NaN/Infinity; do not silently accept ambiguous records.
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'duplicate JSON key: {key}')
            result[key] = value
        return result
    def constant(value):
        raise ValueError(f'invalid JSON number: {value}')
    return json.loads(path.read_text(), object_pairs_hook=pairs, parse_constant=constant)


def validate_schema(value, name):
    schema = load_json(ROOT / 'schemas' / f'{name}.schema.json')
    schema_definition(schema)
    return schema_errors(value, schema)


def outside_code(text):
    fence = None
    for line in text.splitlines():
        match = re.match(r'^\s{0,3}(`{3,}|~{3,})', line)
        if match:
            marker = match[1]
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        if fence is None:
            yield line


def sections(text):
    result, stack, duplicates = {}, [], []
    # Ignore headings inside fenced examples. Keep fences in their owning section.
    fence = None
    for line in text.splitlines():
        marker = re.match(r'^\s{0,3}(`{3,}|~{3,})', line)
        heading = re.match(r'^(#{1,6})\s+(.+?)\s*#*$', line) if fence is None else None
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
        if heading:
            level, title = len(heading[1]), heading[2]
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, title))
            key = tuple(title for level, title in stack if level >= 2)
            if level >= 2:
                if key in result:
                    duplicates.append('/'.join(key))
                result.setdefault(key, [])
        elif stack:
            key = tuple(title for level, title in stack if level >= 2)
            if key in result:
                result[key].append(line)
    return {k: '\n'.join(v).strip() for k, v in result.items()}, duplicates


def field(text, label):
    pattern = r'^\s*(?:-\s+)?(?:\*\*)?' + re.escape(label) + r':(?:\*\*)?\s*(.*?)\s*$'
    values = [m[1].strip().strip('`') for line in outside_code(text)
              if (m := re.match(pattern, line, re.I))]
    if len(values) > 1:
        raise ValueError(f'duplicate field: {label}')
    return values[0] if values else ''


def meaningful(value):
    value = value.strip()
    return bool(value) and not re.search(r'<[^>\n]+>|\b(?:TODO|TBD)\b|^\.{3}$', value, re.I)


def ids(value, prefix):
    return re.findall(r'\b' + prefix + r'\d+\b', value)


def local_path(root, reference, errors, label, directory=False):
    name = reference.partition('#')[0]
    if not name or re.match(r'^[a-z][a-z0-9+.-]*:', name, re.I) or Path(name).is_absolute():
        errors.append(f'{label}: expected a relative local artifact reference')
        return None
    target = (root / unquote(name)).resolve()
    if not target.is_relative_to(root.resolve()):
        errors.append(f'{label}: reference escapes work directory')
        return None
    if not (target.is_dir() if directory else target.is_file()):
        errors.append(f'{label}: referenced {"directory" if directory else "file"} does not exist: {name}')
        return None
    fragment = reference.partition('#')[2]
    if fragment and not directory:
        try:
            if target.suffix == '.json':
                current = load_json(target)
                keys = fragment[1:].split('/') if fragment.startswith('/') else [fragment]
                for key in keys:
                    key = unquote(key).replace('~1', '/').replace('~0', '~')
                    current = current[int(key)] if isinstance(current, list) else current[key]
            else:
                anchors = [re.sub(r'[^\w\- ]', '', line.lstrip('#').strip().lower()).replace(' ', '-')
                           for line in outside_code(target.read_text()) if line.startswith('#')]
                if fragment not in anchors:
                    raise KeyError(fragment)
        except (KeyError, IndexError, ValueError, TypeError):
            errors.append(f'{label}: referenced fragment does not exist: {reference}')
    return target


def ticket_data(path, text=None):
    text = path.read_text() if text is None else text
    part, duplicates = sections(text)
    parse_errors = []
    def read_field(body, label):
        try:
            return field(body, label)
        except ValueError as error:
            parse_errors.append(str(error))
            return ''
    return {'path': path, 'text': text, 'sections': part, 'duplicates': duplicates,
            'parse_errors': parse_errors,
            'id': path.name.split('-', 1)[0],
            'state': read_field(part.get(('Checkpoint',), ''), 'State'),
            'stage': read_field(part.get(('Checkpoint',), ''), 'Stage'),
            'blockers': re.findall(r'\b\d+\b', read_field(part.get(('Context',), ''), 'Blocked by'))}


def ticket_errors(ticket, completion=False):
    part, label = ticket['sections'], ticket['path'].name
    if ('Checkpoint',) not in part:
        return [f'{label}: legacy/unsupported ticket; explicit migration required (no Checkpoint)']
    errors = [f'{label}: duplicate section {s}' for s in ticket['duplicates']]
    errors.extend(f'{label}: {error}' for error in ticket['parse_errors'])
    if errors:
        return errors
    if field(ticket['text'], 'Status'):
        errors.append(f'{label}: mixed legacy Status and version 1 checkpoint')
    for name in [('Delivery',), ('Context',), ('Acceptance',), ('Verification', 'Planned')]:
        if not meaningful(part.get(name, '')):
            errors.append(f'{label}: missing or unresolved {" / ".join(name)}')
    for key in ('User stories', 'Scenarios', 'Shared decisions', 'Blocked by'):
        if not meaningful(field(part.get(('Context',), ''), key)):
            errors.append(f'{label}: Context / {key} is missing or unresolved')
    blockers = field(part.get(('Context',), ''), 'Blocked by')
    if not re.fullmatch(r'none|\d+(?:\s*,\s*\d+)*', blockers, re.I):
        errors.append(f'{label}: Blocked by must be ticket IDs separated by commas or none')
    state, stage = ticket['state'], ticket['stage']
    if state not in STATES:
        errors.append(f'{label}: invalid State {state!r}')
    if stage and stage not in STAGES:
        errors.append(f'{label}: invalid Stage {stage!r}')
    if state == 'in progress' and not stage:
        errors.append(f'{label}: active ticket needs a Stage')
    if state in {'done', 'cancelled'} and stage:
        errors.append(f'{label}: terminal ticket must not retain a Stage')
    checkpoint = part.get(('Checkpoint',), '')
    for key in ('Next', 'Blockers'):
        if not meaningful(field(checkpoint, key)):
            errors.append(f'{label}: missing checkpoint {key}')
    if state == 'blocked' and field(checkpoint, 'Blockers').lower().rstrip('.') in {'none', ''}:
        errors.append(f'{label}: blocked ticket needs impediment and release condition')
    if state in {'ready', 'done'} and field(checkpoint, 'Blockers').lower().rstrip('.') != 'none':
        errors.append(f'{label}: {state} ticket has unresolved impediments')
    if state in {'ready', 'in progress', 'blocked'} and field(checkpoint, 'Next').lower().rstrip('.') == 'none':
        errors.append(f'{label}: unfinished ticket needs a concrete Next action')
    acceptance = list(outside_code(part.get(('Acceptance',), '')))
    checks = [re.match(r'^\s*- \[([ xX])\] (.+)', line) for line in acceptance]
    checks = [c for c in checks if c]
    if not checks or any(not meaningful(c[2]) for c in checks):
        errors.append(f'{label}: Acceptance needs concrete checkboxes')
    if completion or state == 'done':
        if any(c[1] == ' ' for c in checks):
            errors.append(f'{label}: unchecked acceptance criteria remain')
        results = part.get(('Verification', 'Results'), '')
        for key in ('Red', 'Green', 'Other checks', 'Integration'):
            value = field(results, key)
            if not meaningful(value) or re.match(r'^(pending|not run|unknown|unverified|failed)\b', value, re.I):
                errors.append(f'{label}: missing or incomplete verification result: {key}')
        if re.match(r'^not applicable\b', field(results, 'Integration'), re.I):
            errors.append(f'{label}: completion needs an integrated code reference')
        if state == 'done' and field(checkpoint, 'Next').lower().rstrip('.') != 'none':
            errors.append(f'{label}: done ticket still has a Next action')
    return errors


def planning_fingerprint(root, run, tickets, planning_files):
    content = {}
    for key in ('plan', 'architecture'):
        reference = run['documents'].get(key)
        if reference and reference in planning_files:
            path = root / reference
            content[reference] = path.read_text()
    keys = [('Delivery',), ('Context',), ('Acceptance',), ('Verification', 'Planned'),
            ('Incident',), ('Operational Checks',), ('Reversal',)]
    for ticket in tickets.values():
        relative = str(ticket['path'].relative_to(root))
        if relative not in planning_files:
            continue
        selected = {}
        for key, value in ticket['sections'].items():
            if any(key[:len(prefix)] == prefix for prefix in keys):
                if key[0] == 'Acceptance':
                    value = re.sub(r'(?m)^(\s*- )\[[ xX]\]', r'\1[ ]', value)
                selected['/'.join(key)] = value
        content[relative] = selected
    return digest(content)


def inspect_run(path, fingerprints_only=False, recovery=False):
    root = path.resolve().parent
    run = load_json(path)
    errors = validate_schema(run, 'run')
    if errors:
        return run, errors, None
    documents, tickets = run['documents'], {}
    for key, reference in documents.items():
        local_path(root, reference, errors, 'documents.' + key, directory=key == 'tickets')
    directory = root / documents.get('tickets', '__absent__')
    if 'tickets' in documents and directory.is_dir() and directory.resolve().is_relative_to(root):
        for file in sorted(directory.glob('*.md')):
            if not file.resolve().is_relative_to(root):
                errors.append(f'{file.name}: ticket escapes work directory')
                continue
            ticket = ticket_data(file)
            if not re.fullmatch(r'\d+', ticket['id']):
                errors.append(f'{file.name}: expected numeric ticket filename prefix')
            elif ticket['id'] in tickets:
                errors.append(f'{file.name}: duplicate ticket ID {ticket["id"]}')
            tickets[ticket['id']] = ticket
            errors.extend(ticket_errors(ticket))
    implementation = run['workflow'] == 'implementation'
    if implementation and not tickets:
        errors.append('documents.tickets: implementation needs at least one prepared ticket')
    if not implementation:
        if tickets or documents.get('tickets'):
            errors.append('review-only: implementation tickets are not allowed')
        if 'target' not in run:
            errors.append('review-only: pinned repository/base/head target is required')
        if run['agreement']['delivery']['sink'] not in {'review-report', 'published-review'}:
            errors.append('review-only: only review-report or explicitly agreed published-review is allowed')
        if not run['agreement']['reviews']:
            errors.append('review-only: at least one review axis must be selected')
    elif run['agreement']['delivery']['sink'] in {'review-report', 'published-review'}:
        errors.append('implementation: a review-only sink does not deliver implementation work')
    # Normalize numeric blocker references only for lookup; never silently rewrite files.
    numbers = {int(key): key for key in tickets if key.isdigit()}
    if len(numbers) != len(tickets):
        errors.append('tickets: numerically ambiguous IDs')
    graph = {}
    for key, ticket in tickets.items():
        graph[key] = []
        for block in ticket['blockers']:
            target = numbers.get(int(block))
            if target is None:
                errors.append(f'{ticket["path"].name}: dependency {block} does not exist')
            else:
                graph[key].append(target)
                if ticket['state'] in {'in progress', 'done'} and tickets[target]['state'] != 'done':
                    errors.append(f'{ticket["path"].name}: active/done before dependency {target} is integrated')
    visiting, visited = set(), set()
    def visit(key):
        if key in visiting:
            errors.append('tickets: dependency cycle includes ' + key)
            return
        if key in visited:
            return
        visiting.add(key)
        for target in graph.get(key, []):
            visit(target)
        visiting.remove(key)
        visited.add(key)
    for key in graph:
        visit(key)
    # PRD identifiers and scenario coverage, excluding quoted examples.
    if documents.get('plan') and (root / documents['plan']).is_file() and (root / documents['plan']).resolve().is_relative_to(root):
        text = (root / documents['plan']).read_text()
        part, duplicates = sections(text)
        errors.extend(f'prd: duplicate section {s}' for s in duplicates)
        for title in ('Problem Statement', 'Solution', 'User Stories', 'Scenarios and Acceptance', 'Shared Decisions', 'Verification Strategy', 'Out of Scope'):
            content = '\n'.join(value for key, value in part.items() if key and key[0] == title)
            if not meaningful(content):
                errors.append(f'prd: missing or unresolved {title}')
        stories = ids('\n'.join(outside_code(part.get(('User Stories',), ''))), 'US')
        decisions = re.findall(r'^###\s+(D\d+)\b', '\n'.join(outside_code(text)), re.M)
        scenario_rows = []
        for line in outside_code(part.get(('Scenarios and Acceptance',), '')):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if cells and re.fullmatch(r'S\d+', cells[0]):
                scenario_rows.append(cells)
        scenarios = [row[0] for row in scenario_rows]
        for kind, values in [('story', stories), ('decision', decisions), ('scenario', scenarios)]:
            if len(values) != len(set(values)):
                errors.append(f'prd: duplicate {kind} identifiers')
        if not stories or not scenarios:
            errors.append('prd: story and scenario identifiers are required')
        covered = set()
        for ticket in tickets.values():
            context = ticket['sections'].get(('Context',), '')
            for label, prefix, known in [('User stories', 'US', stories), ('Scenarios', 'S', scenarios), ('Shared decisions', 'D', decisions)]:
                referenced = ids(field(context, label), prefix)
                for identifier in referenced:
                    if identifier not in known:
                        errors.append(f'{ticket["path"].name}: unknown reference {identifier}')
                if prefix == 'S' and ticket['state'] != 'cancelled':
                    covered.update(referenced)
        for row in scenario_rows:
            if len(row) != 5 or not all(meaningful(cell) for cell in row):
                errors.append(f'prd: {row[0]} has incomplete treatment/verification')
                continue
            for story in ids(row[1], 'US'):
                if story not in stories:
                    errors.append(f'prd: {row[0]} references unknown {story}')
            excluded = row[4].startswith('Excluded:')
            if excluded and not re.search(r';\s*approved by\s+\S+', row[4], re.I):
                errors.append(f'prd: {row[0]} exclusion needs explicit approval reference')
            elif implementation and not excluded and row[0] not in covered:
                errors.append(f'prd: {row[0]} is not covered by a non-cancelled ticket')
        for decision in decisions:
            key = next((key for key in part if len(key) == 2 and key[0] == 'Shared Decisions' and key[1].startswith(decision + ' ')), None)
            for label in ('Decision', 'Basis', 'Reference', 'Rationale'):
                if not key or not meaningful(field(part[key], label)):
                    errors.append(f'prd: {decision} is missing {label}')
    readiness = run['readiness']
    ready = readiness['status'] == 'ready'
    for i, cap in enumerate(readiness['capabilities']):
        local_path(root, cap['evidence'], errors, f'capabilities[{i}].evidence')
    review = readiness['planning_review']
    if review.get('evidence'):
        local_path(root, review['evidence'], errors, 'planning_review.evidence')
    if ready:
        if readiness['blockers']:
            errors.append('readiness: ready run still has blockers')
        if any(t['state'] in {'awaiting preparation', 'cancelled'} for t in tickets.values()) and run['state'] in {'planning', 'awaiting-authorization', 'queued'}:
            errors.append('readiness: initial handoff has unprepared or cancelled planned tickets')
        if implementation and review['result'] != 'passed':
            errors.append('readiness: implementation needs a passed independent planning review')
        if review['result'] == 'passed' and not review.get('evidence'):
            errors.append('readiness: passed planning review needs evidence')
        if review['result'] == 'not-applicable' and (implementation or not meaningful(review.get('reason', ''))):
            errors.append('readiness: planning review exclusion needs an applicable reason')
        if review['result'] in {'pending', 'failed'}:
            errors.append('readiness: planning review is unfinished or failed')
    axes = [review['axis'] for review in run['agreement']['reviews']]
    if len(axes) != len(set(axes)):
        errors.append('agreement: duplicate review axes')
    execution = run['agreement']['execution']
    if execution['continuity'] != 'session-open':
        if not execution.get('mechanism_evidence'):
            errors.append('continuity: persistent execution needs actual mechanism evidence')
        else:
            local_path(root, execution['mechanism_evidence'], errors, 'continuity.mechanism_evidence')
    # Preserve the original baseline while permitting traceable derived correction work.
    current_files = sorted([reference for key, reference in documents.items() if key != 'tickets'] +
                           [str(ticket['path'].relative_to(root)) for ticket in tickets.values()])
    authorization = run['authorization']
    planning_files = authorization['planning_files'] if authorization else current_files
    if authorization:
        for name in planning_files:
            if name not in current_files:
                errors.append(f'authorization: approved baseline file missing or replaced: {name}')
        for key in ('plan', 'architecture'):
            if documents.get(key) and documents[key] not in planning_files:
                errors.append(f'authorization: unapproved shared planning document: {documents[key]}')
        original_ids = {key for key, ticket in tickets.items() if str(ticket['path'].relative_to(root)) in planning_files}
        adaptations = {entry.get('ticket') for entry in run.get('adaptations', [])}
        for key, ticket in tickets.items():
            if key in original_ids:
                continue
            parent = field(ticket['sections'].get(('Context',), ''), 'Derived from')
            if parent not in original_ids or key not in adaptations:
                errors.append(f'{key}: new ticket needs an approved parent and a recorded adaptation')
    # References above must be valid before reading baseline files for fingerprints.
    fingerprints = None
    if not errors:
        fingerprints = {'agreement_digest': agreement_fingerprint(run),
                        'planning_digest': planning_fingerprint(root, run, tickets, planning_files),
                        'planning_files': planning_files}
    if not fingerprints_only:
        authorization = run['authorization']
        if run['state'] == 'awaiting-authorization' and (not ready or authorization is not None):
            errors.append('state: awaiting-authorization requires readiness and no recorded authorization')
        if run['state'] in ACTIVE and (not ready or authorization is None):
            errors.append('state: execution requires recorded readiness and user authorization')
        if authorization is not None and fingerprints:
            for key in ('agreement_digest', 'planning_digest'):
                actual = fingerprints[key]
                if authorization[key] != actual:
                    errors.append(f'authorization: {key} differs from approved baseline')
    assignments = run.get('assignments', [])
    if assignments and (run['authorization'] is None or run['state'] in {'planning', 'awaiting-authorization', 'queued'}):
        errors.append('assignments: active work requires authorization and an execution state')
    for label in ('ticket', 'worker', 'workspace'):
        values = [a[label] for a in assignments]
        if label == 'workspace':
            values = [str((root / value).resolve()) for value in values]
        if len(values) != len(set(values)):
            errors.append(f'assignments: duplicate {label} ownership')
    if len(assignments) > 1 and not execution['parallel']:
        errors.append('assignments: concurrent work conflicts with serial agreement')
    for assignment in assignments:
        if assignment['ticket'] not in tickets:
            errors.append('assignments: unknown ticket ' + assignment['ticket'])
        elif not recovery and tickets[assignment['ticket']]['state'] != 'in progress':
            errors.append('assignments: assigned ticket is not in progress')
    for key, ticket in tickets.items():
        if not recovery and ticket['state'] == 'in progress' and key not in {a['ticket'] for a in assignments}:
            errors.append(f'{key}: active ticket has no owner')
    resources = run.get('resources', [])
    identities = [(r['kind'], r['identity']) for r in resources]
    if len(identities) != len(set(identities)):
        errors.append('resources: duplicate resource identity')
    for resource in resources:
        if resource['cleanup'] == 'done' and not resource.get('evidence'):
            errors.append('resources: completed cleanup needs evidence')
        if resource.get('evidence'):
            local_path(root, resource['evidence'], errors, 'resources.evidence')
    waits = run.get('waits', [])
    for wait in waits:
        local_path(root, wait['mechanism_evidence'], errors, 'waits.mechanism_evidence')
        if wait['status'] == 'satisfied':
            if not wait.get('evidence'):
                errors.append('waits: satisfied condition needs evidence')
            else:
                local_path(root, wait['evidence'], errors, 'waits.evidence')
    if run['state'] == 'waiting-external' and not any(w['status'] == 'pending' for w in waits):
        errors.append('waits: waiting-external needs a pending resumable condition')
    delivery = run.get('delivery', {})
    operations = delivery.get('operations', [])
    if len({op['id'] for op in operations}) != len(operations):
        errors.append('delivery: duplicate operation IDs')
    for op in operations:
        if op['state'] == 'done' and not op.get('evidence'):
            errors.append(f'delivery: operation {op["id"]} done without evidence')
        if op.get('evidence'):
            local_path(root, op['evidence'], errors, 'delivery.operation.evidence')
    for adaptation in run.get('adaptations', []):
        local_path(root, adaptation['evidence'], errors, 'adaptations.evidence')
        if adaptation.get('ticket') and adaptation['ticket'] not in tickets:
            errors.append('adaptations: unknown ticket')
    validation = run.get('validation', {})
    final_reviews = validation.get('reviews', [])
    if validation:
        local_path(root, validation['evidence'], errors, 'validation.evidence')
        current_target = run.get('automation', {}).get('observed_target', run.get('target', {}))
        if 'target' in run and validation['code_identity'] != current_target['head']:
            errors.append('validation: reviewed code differs from pinned target')
        if len({r['axis'] for r in final_reviews}) != len(final_reviews):
            errors.append('validation: duplicate review axes')
        for review in final_reviews:
            reference = local_path(root, review['evidence'], errors, 'validation.review.evidence')
            if review['reviewed_code'] != validation['code_identity']:
                errors.append(f'validation: stale {review["axis"]} review without explicit revalidation')
            if reference and reference.suffix == '.md' and review['result'] == 'passed':
                body = '\n'.join(outside_code(reference.read_text()))
                if re.search(r'^\s*- (?:\*\*)?Status:(?:\*\*)?\s*(?:open|must fix|requires input)\s*$', body, re.M | re.I):
                    errors.append('validation: passed review still contains unresolved required findings')
    if run['state'] in {'delivered', 'completed'}:
        if run['agreement']['delivery']['sink'] not in {'working-tree', 'review-report'} and not operations:
            errors.append('delivery: effectful destination needs operation identities and results')
        if not validation:
            errors.append('delivery: final validation and applicable review records are required')
        reviewed_axes = {review['axis']: review for review in final_reviews}
        for selected in run['agreement']['reviews']:
            review = reviewed_axes.get(selected['axis'])
            if review is None:
                errors.append(f'delivery: missing selected review {selected["axis"]}')
            elif implementation and (review['result'] == 'failed' or (selected['mandatory'] and review['result'] != 'passed')):
                errors.append(f'delivery: required review {selected["axis"]} has not passed')
        if implementation and any(review['result'] == 'failed' for review in final_reviews):
            errors.append('delivery: a final review failed')
        if any(t['state'] != 'done' for t in tickets.values()):
            errors.append('delivery: planned tickets are not all completed and integrated')
        if delivery.get('attained_sink') != run['agreement']['delivery']['sink']:
            errors.append('delivery: requested sink has not been attained')
        if not delivery.get('evidence'):
            errors.append('delivery: attained sink needs evidence')
        else:
            local_path(root, delivery['evidence'], errors, 'delivery.evidence')
        if any(op['state'] != 'done' for op in operations):
            errors.append('delivery: unresolved operation outcome')
    if run['state'] in {'completed', 'cancelled'}:
        if assignments or any(w['status'] == 'pending' for w in waits):
            errors.append('closure: active assignments or external waits remain')
        if any(r['cleanup'] != 'done' for r in resources):
            errors.append('closure: resource cleanup remains pending or failed')
        if any(op['state'] in {'pending', 'unknown'} for op in operations):
            errors.append('closure: external operations need reconciliation')
    if not implementation:
        if assignments or any(a.get('ticket') for a in run.get('adaptations', [])):
            errors.append('review-only: implementation assignments/ticket adaptations are forbidden')
        if any(op['kind'] != 'publish-review' for op in operations):
            errors.append('review-only: implementation/delivery mutations are forbidden')
        if operations and run['agreement']['delivery']['sink'] != 'published-review':
            errors.append('review-only: local report agreement does not authorize publication')
    runtime = run.get('runtime')
    automation = run.get('automation', {})
    if automation.get('version', 1) != 1:
        errors.append('automation: unsupported runtime version; safe migration required')
    override = automation.get('network_override')
    if override and override != run['agreement'].get('review', {}).get('network', 'restricted') and not run['agreement'].get('review', {}).get('allow_network_change'):
        errors.append('automation: test network change was not authorized')
    effects = automation.get('effects', [])
    if len({effect['id'] for effect in effects}) != len(effects):
        errors.append('automation: duplicate effect identities')
    for effect in effects:
        for key in ('evidence', 'request_evidence'):
            if effect.get(key):
                local_path(root, effect[key], errors, 'automation.effect.' + key)
    if run['state'] in {'completed', 'cancelled'} and any(c['state'] == 'unknown' for c in automation.get('cancellations', [])):
        errors.append('closure: cancellation operation outcome is unknown')
    if run['state'] in {'delivered', 'completed', 'cancelled'} and any(effect['state'] == 'unknown' for effect in effects):
        errors.append('closure: uncertain external effects remain in the operation ledger')
    if runtime:
        approved_repository = execution.get('repository')
        if not approved_repository or Path(runtime['repository']).resolve() != Path(approved_repository).resolve() or runtime['base_commit'] != execution.get('base_commit'):
            errors.append('runtime: repository/base differ from approved execution agreement')
        attempt_ids = [attempt['id'] for attempt in runtime['attempts']]
        if len(attempt_ids) != len(set(attempt_ids)):
            errors.append('runtime: duplicate attempt identities')
        if run['state'] == 'validation-pending' and (assignments or any(t['state'] != 'done' for t in tickets.values())):
            errors.append('runtime: final validation requires all tickets integrated and no active assignments')
    return run, errors, fingerprints


def legacy_completion(path):
    text = path.read_text()
    lines = '\n'.join(outside_code(text))
    if not re.search(r'^(?:\*\*)?Status:(?:\*\*)?\s*(?:ready-for-agent|done)\b', lines, re.M):
        return ['legacy: no supported unit Status; explicit migration required']
    if '## Tests' not in lines:
        return ['legacy: no Tests record; completion is not established']
    errors = []
    if re.search(r'^\s*- \[ \]', lines, re.M):
        errors.append('legacy: unchecked acceptance criteria remain')
    if not re.search(r'^\s*- \[[xX]\]', lines, re.M):
        errors.append('legacy: no checked acceptance criteria')
    for line in lines.splitlines():
        if 'Not tested:' in line:
            value = line.partition('Not tested:')[2].replace('**', '').strip()
            if value.lower() != 'none' and 'verified by' not in value:
                errors.append('legacy: unverified Not tested item')
    return errors


def check_package(root):
    errors = []
    registry = load_json(root / 'skills/registry.json')
    errors.extend(validate_schema(registry, 'registry'))
    if errors:
        return errors
    entries = registry['skills']
    names, paths = [e['name'] for e in entries], [e['path'] for e in entries]
    if len(names) != len(set(names)) or len(paths) != len(set(paths)):
        errors.append('registry: duplicate skill names or paths')
    actual = {str(p.relative_to(root)) for p in (root / 'skills').rglob('SKILL.md')}
    if set(paths) != actual:
        errors.append('registry: coverage mismatch: ' + ', '.join(sorted(set(paths) ^ actual)))
    for entry in entries:
        path = local_path(root, entry['path'], errors, 'registry.' + entry['name'])
        if path is None:
            continue
        text = path.read_text()
        front = re.match(r'\A---\n(.*?)\n---(?:\n|$)', text, re.S)
        if not front:
            errors.append(f'{entry["path"]}: missing frontmatter')
            continue
        name = re.search(r'^name:\s*(.+?)\s*$', front[1], re.M)
        description = re.search(r'^description:\s*(\S.+)$', front[1], re.M)
        if not name or name[1].strip('\"\'') != entry['name'] or not description:
            errors.append(f'{entry["path"]}: frontmatter disagrees with registry or lacks description')
        if re.search(r'^disable-model-invocation:\s*true\s*$', front[1], re.M) and set(entry['invocation']) & {'model', 'coordinator'}:
            errors.append(f'{entry["path"]}: frontmatter disables registered automatic invocation')
    for name in ('.claude-plugin/plugin.json', '.codex-plugin/plugin.json'):
        manifest = load_json(root / name)
        declared = manifest.get('skills', [])
        declared = [declared] if isinstance(declared, str) else declared
        if not declared or not all(isinstance(p, str) and (root / p).is_dir() for p in declared):
            errors.append(f'{name}: invalid skill paths')
        for entry in entries:
            if not any((root / entry['path']).resolve().is_relative_to((root / p).resolve()) for p in declared):
                errors.append(f'{name}: skill is not exposed: {entry["name"]}')
    # Local Markdown links, not examples, URLs or source-code references.
    sources = [root / 'README.md', *list((root / 'skills').rglob('*.md')), *list((root / 'shared').rglob('*.md'))]
    for source in sources:
        text = '\n'.join(outside_code(source.read_text()))
        for link in re.findall(r'\]\(([^)]+)\)', text):
            link = link.strip('<>').split('#', 1)[0]
            if not link or re.match(r'^[a-z][a-z0-9+.-]*:', link, re.I):
                continue
            if not (source.parent / unquote(link)).exists():
                errors.append(f'{source.relative_to(root)}: broken local link {link}')
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    package = sub.add_parser('package', help='validate registry, local links and manifest coverage')
    package.add_argument('root', nargs='?', type=Path, default=ROOT)
    for name in ('run', 'fingerprint'):
        command = sub.add_parser(name)
        command.add_argument('path', type=Path, help='run.json or its work directory')
    unit = sub.add_parser('unit', help='check a unit completion claim, without executing commands')
    unit.add_argument('path', type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == 'package':
            errors = check_package(args.root.resolve())
            result = 'Package structure valid.'
        elif args.command == 'unit':
            ticket = ticket_data(args.path)
            legacy = ('Checkpoint',) not in ticket['sections']
            errors = legacy_completion(args.path) if legacy else ticket_errors(ticket, completion=True)
            result = 'Recorded unit checks complete (legacy structural check only).' if legacy else 'Recorded unit checks complete; execution evidence has not been independently verified.'
        else:
            path = args.path / 'run.json' if args.path.is_dir() else args.path
            run, errors, fingerprints = inspect_run(path, args.command == 'fingerprint')
            if args.command == 'fingerprint' and not errors:
                print(json.dumps(fingerprints, indent=2))
                return 0
            result = 'Recorded structure consistent; this does not certify execution or delivery.'
            if not errors and run['state'] == 'delivered' and any(r['cleanup'] != 'done' for r in run.get('resources', [])):
                result = 'Delivered with cleanup pending (recorded state only).'
            elif not errors and run['readiness']['status'] == 'ready' and run['authorization'] is None:
                result = 'Ready for authorization; not authorized to execute.'
        if errors:
            print('Validation failed:', file=sys.stderr)
            for error in errors:
                print('- ' + error, file=sys.stderr)
            return 1
        print(result)
        return 0
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        print(f'Cannot validate: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
