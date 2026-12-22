"""Prepare selected local inputs without changing the user's index or checkout."""
import os
from pathlib import Path
import tempfile
import uuid

import harnesses as h


def prepare(repository, paths):
    repository = Path(repository).resolve()
    if not paths:
        raise h.Error('select the local input paths during Dayshift')
    for path in paths:
        h.safe_file(path)
        if not (repository / path).resolve().is_relative_to(repository):
            raise h.Error('local input path escapes the repository')
    parent = h.git(repository, 'rev-parse', 'HEAD')
    with tempfile.TemporaryDirectory(prefix='nightcrawler-index-') as directory:
        index = Path(directory) / 'index'
        env = dict(os.environ, GIT_INDEX_FILE=str(index))
        def git(*args, data=None):
            result = h.capture(['git', '--literal-pathspecs', *args], repository, 60, data, env=env)
            if result['exit_code']:
                raise h.Error('input snapshot failed: ' + h.redact(result['stderr'].decode(errors='replace')))
            return result['stdout'].decode().strip()
        git('read-tree', parent)
        git('add', '-A', '--', *paths)
        tree = git('write-tree')
        commit = git('commit-tree', tree, '-p', parent, data=b'Nightcrawler selected input snapshot\n')
    reference = 'refs/nightcrawler-input/' + str(uuid.uuid4())
    h.git(repository, 'update-ref', reference, commit, '')
    return {'repository': str(repository), 'checkout_head': parent, 'base_commit': commit,
            'input_ref': reference, 'input_tree': tree, 'paths': paths, 'prepared_at': h.now()}


if __name__ == '__main__':
    import argparse
    import json
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repository', type=Path); parser.add_argument('paths', nargs='+')
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.repository, args.paths), indent=2))
    except (h.Error, OSError, ValueError) as error:
        print(h.redact(str(error)), file=sys.stderr); raise SystemExit(2)
