#!/usr/bin/env python3
"""Check plugin paths, skill identity, licensing and local links; never execute work."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import unquote


def prose(text):
    fence = None
    for line in text.splitlines():
        marker = re.match(r'^\s*(`{3,}|~{3,})', line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None:
            yield line


def anchors(text):
    for line in prose(text):
        heading = re.match(r'^#{1,6}\s+(.+?)\s*$', line)
        if heading:
            yield re.sub(r'[^\w\- ]', '', heading[1].lower()).replace(' ', '-')


def check_marketplaces(root, name):
    """Both marketplaces must offer this plugin from the repository root."""
    for relative in ('.claude-plugin/marketplace.json', '.agents/plugins/marketplace.json'):
        path = root / relative
        if not path.exists():
            continue
        try:
            entries = json.loads(path.read_text())['plugins']
            sources = [entry['source'] for entry in entries if entry['name'] == name]
        except (ValueError, KeyError, TypeError) as error:
            yield f'{relative}: invalid marketplace: {error!r}'
            continue
        paths = [source.get('path') if isinstance(source, dict) else source for source in sources]
        if paths != ['./']:
            yield f'{relative}: must list {name} once, from ./'


def check_licensing(root, skills):
    """Material from other projects must keep its origin, copyright and full license."""
    notices = root / 'THIRD_PARTY_NOTICES.md'
    text = notices.read_text() if notices.exists() else ''
    listed = set(re.findall(r'^\| `([^`]+)` \|', text, re.M))
    for relative in sorted(listed):
        if not (root / relative).is_file():
            yield f'{notices.name}: listed file does not exist: {relative}'
    for section in re.split(r'^## ', text, flags=re.M)[1:]:
        if not re.search(r'^\| `', section, re.M):
            continue
        required = ('Copyright (c)', 'Permission is hereby granted', 'above copyright notice',
                    'THE SOFTWARE IS PROVIDED "AS IS"')
        if any(part not in section for part in required):
            yield f'{notices.name}: incomplete license text for {section.splitlines()[0]}'
    for path in skills:
        header = path.read_text().split('\n---', 1)[0]
        folder = path.parent.relative_to(root).as_posix() + '/'
        credited = 'THIRD_PARTY_NOTICES.md' in header
        if credited != any(item.startswith(folder) for item in listed):
            yield f'{path.relative_to(root)}: license header and {notices.name} disagree.'


def check(root):
    root = Path(root).resolve()
    errors, names = [], set()
    skills = sorted((root / 'skills').rglob('SKILL.md'))
    if not skills:
        errors.append('No skills found.')
    for path in skills:
        text = path.read_text()
        header = re.match(r'\A---\n(.*?)\n---(?:\n|$)', text, re.S)
        fields = dict(re.findall(r'^(name|description):\s*(.+)$', header[1], re.M)) if header else {}
        name = fields.get('name', '').strip().strip('\"\'')
        if not name or name != path.parent.name or not fields.get('description', '').strip('\"\' '):
            errors.append(f'{path.relative_to(root)}: missing name/description or name differs from folder.')
        if name in names:
            errors.append(f'Duplicate skill name: {name}')
        names.add(name)
    manifests = []
    for relative in ('.claude-plugin/plugin.json', '.codex-plugin/plugin.json'):
        path = root / relative
        try:
            manifest = json.loads(path.read_text())
        except (OSError, ValueError) as error:
            errors.append(f'{relative}: {error}')
            continue
        manifests.append(manifest)
        declared = manifest.get('skills', './skills/')
        declared = [declared] if isinstance(declared, str) else declared
        if not isinstance(declared, list) or not declared:
            errors.append(f'{relative}: missing skill paths.')
            continue
        directories = []
        for value in declared:
            target = (root / value).resolve() if isinstance(value, str) else root / '__invalid__'
            if not target.is_relative_to(root) or not target.is_dir():
                errors.append(f'{relative}: invalid skill path {value}.')
            else:
                directories.append(target)
        for skill in skills:
            if not any(skill.resolve().is_relative_to(directory) for directory in directories):
                errors.append(f'{relative}: skill not exposed: {skill.parent.name}')
    if len(manifests) == 2:
        for key in ('name', 'version', 'license'):
            if manifests[0].get(key) != manifests[1].get(key):
                errors.append(f'Plugin manifests disagree on {key}.')
        if manifests[0].get('license') and not (root / 'LICENSE').is_file():
            errors.append('Manifests declare a license but LICENSE is missing.')
        errors.extend(check_marketplaces(root, manifests[0].get('name')))
    errors.extend(check_licensing(root, skills))
    linked = set()
    sources = [root / 'README.md', root / 'THIRD_PARTY_NOTICES.md', *(root / 'skills').rglob('*.md'), *(root / 'shared').rglob('*.md')]
    for source in sources:
        if not source.exists():
            continue
        for link in re.findall(r'\]\(([^)]+)\)', '\n'.join(prose(source.read_text()))):
            link, _, anchor = link.strip('<>').partition('#')
            if link and not re.match(r'^[a-z][a-z0-9+.-]*:', link, re.I):
                target = source.parent / unquote(link)
                if source.parent != root and target.resolve() != source.resolve():
                    linked.add(target.resolve())
                if not target.exists():
                    errors.append(f'{source.relative_to(root)}: broken local link {link}')
                elif anchor and target.suffix == '.md' and anchor not in anchors(target.read_text()):
                    errors.append(f'{source.relative_to(root)}: broken local anchor {link}#{anchor}')
    for path in sorted((root / 'shared').rglob('*.md')):
        if path.resolve() not in linked:
            errors.append(f'{path.relative_to(root)}: not linked from any skill or shared document.')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors = check(args.root)
    for error in errors:
        print(error)
    if not errors:
        print('Plugin paths, skill identities and local links are valid; licensing is consistent.')
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
