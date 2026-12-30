#!/usr/bin/env python3
"""Check plugin paths, skill identity and local Markdown links; never execute work."""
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
        for key in ('name', 'version'):
            if manifests[0].get(key) != manifests[1].get(key):
                errors.append(f'Plugin manifests disagree on {key}.')
    linked = set()
    sources = [root / 'README.md', *(root / 'skills').rglob('*.md'), *(root / 'shared').rglob('*.md')]
    for source in sources:
        if not source.exists():
            continue
        for link in re.findall(r'\]\(([^)]+)\)', '\n'.join(prose(source.read_text()))):
            link, _, anchor = link.strip('<>').partition('#')
            if link and not re.match(r'^[a-z][a-z0-9+.-]*:', link, re.I):
                target = source.parent / unquote(link)
                if source.name != 'README.md' and target.resolve() != source.resolve():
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
        print('Plugin paths, skill identities and local links are valid.')
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
