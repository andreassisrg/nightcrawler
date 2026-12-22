"""Optional existing-OS scheduler adapter. Nothing is installed on import."""
import hashlib
from pathlib import Path
import shlex
import subprocess
import sys

import harnesses as h


def entry(root, mode='tick', minutes=1):
    root = Path(root).resolve()
    if mode not in {'tick', 'feedback-tick'} or not isinstance(minutes, int) or not 1 <= minutes <= 59:
        raise h.Error('unsupported scheduler mode/interval')
    identity = hashlib.sha256((str(root) + mode).encode()).hexdigest()[:20]
    command = shlex.join([sys.executable, '-B', str(h.ROOT / 'tools/nightcrawler.py'), mode, str(root)])
    if '\n' in command or '\r' in command or '%' in command:
        raise h.Error('cron path contains unsupported newline/percent')
    return identity, '*/' + str(minutes) + ' * * * * ' + command + ' >/dev/null 2>&1 # nightcrawler:' + identity


def configure(root, enabled, authorization, mode='tick', minutes=1, transport=None):
    if not authorization:
        raise h.Error('scheduler changes need explicit standing or task authorization')
    identity, line = entry(root, mode, minutes)
    def native(argv, data=None):
        return subprocess.run(argv, input=data, capture_output=True, timeout=15)
    call = transport or native
    old = call(['crontab', '-l'])
    stderr = old.stderr.decode(errors='replace')
    if old.returncode not in (0, 1) or (old.returncode == 1 and 'no crontab' not in stderr.lower()):
        raise h.Error('could not read the existing crontab; no schedules changed')
    text = old.stdout.decode()
    marker = '# nightcrawler:' + identity
    lines = [value for value in text.splitlines() if not value.endswith(marker)]
    if enabled:
        lines.append(line)
    updated = '\n'.join(lines) + ('\n' if lines else '')
    if updated != text:
        result = call(['crontab', '-'], updated.encode())
        if result.returncode:
            raise h.Error('OS scheduler rejected the requested configuration')
    # Evidence is the actual API result, not just the proposed line.
    observed = call(['crontab', '-l'])
    if enabled and line not in observed.stdout.decode().splitlines():
        raise h.Error('installed schedule could not be confirmed')
    record = {'identity': identity, 'root': str(Path(root).resolve()), 'mode': mode,
              'enabled': enabled, 'authorization': authorization, 'checked_at': h.now(),
              'mechanism': 'existing OS crontab', 'command': line if enabled else ''}
    path = (Path(root) / '.nightcrawler/evidence/feedback-schedule.json') if mode == 'feedback-tick' else (Path(root) / 'evidence/schedule.json')
    h.atomic_json(path, record)
    return record


if __name__ == '__main__':
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path); parser.add_argument('--authorization', required=True)
    parser.add_argument('--mode', choices=['tick', 'feedback-tick'], default='tick')
    parser.add_argument('--minutes', type=int, default=1); parser.add_argument('--disable', action='store_true')
    args = parser.parse_args()
    try:
        print(json.dumps(configure(args.root, not args.disable, args.authorization, args.mode, args.minutes), indent=2))
    except (h.Error, OSError, ValueError) as error:
        print(h.redact(str(error)), file=sys.stderr); raise SystemExit(2)
