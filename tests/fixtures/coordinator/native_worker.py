#!/usr/bin/env python3
"""Deterministic fake CLI for local integration tests; never calls a model."""
import json
from pathlib import Path
import subprocess
import sys
import time

MODE = 'normal'
request = json.loads(sys.stdin.read())
if 'phase' not in request:
    import re
    scenarios = re.findall(r'^\|\s*(S\d+)\s*\|', request['context'].get('specification', ''), re.M)
    report = {'result':'passed','summary':'Synthetic independent review','approvable':True,'findings':[],
              'scenarios':[{'id':s,'result':'verified','evidence':'fixture behavior checks'} for s in scenarios],'corrections':[]}
    print(json.dumps({'structured_output':report,'total_cost_usd':0.001,'session_id':'synthetic-review'}))
    raise SystemExit(0)
phase, ticket = request['phase'], request['ticket_id']
time.sleep(0.12)
files = []
if phase == 'tests':
    name = 'test_' + ticket + '.py'
    Path(name).write_text('import unittest\nclass Behavior(unittest.TestCase):\n    def test_value(self):\n        import value_' + ticket + '\n        self.assertEqual(value_' + ticket + '.VALUE, ' + repr(ticket) + ')\n')
    files = [name]
elif phase == 'implementation':
    name = 'value_' + ticket + '.py'
    wrong = (MODE == 'fail' and ticket == '01') or (MODE == 'retry' and not request['previous_outcome'])
    Path(name).write_text('VALUE = ' + repr('wrong' if wrong else ticket) + '\n')
    files = [name]
    if not Path('test_' + ticket + '.py').exists():
        test = 'test_' + ticket + '.py'
        Path(test).write_text('import unittest\nclass Behavior(unittest.TestCase):\n    def test_value(self):\n        import value_' + ticket + '\n        self.assertEqual(value_' + ticket + '.VALUE, ' + repr(ticket) + ')\n')
        files.append(test)
    if MODE == 'conflict' and ticket in {'02','03'}:
        Path('shared.txt').write_text(ticket + '\n')
        files.append('shared.txt')
else:
    unresolved = subprocess.check_output(['git','diff','--name-only','--diff-filter=U'],text=True).splitlines()
    for name in unresolved:
        lines=Path(name).read_text().splitlines()
        Path(name).write_text('\n'.join(sorted(set(line for line in lines if not line.startswith(('<<<<<<<','=======','>>>>>>>')))))+'\n')
        subprocess.run(['git','add','--',name],check=True)
    files = subprocess.check_output(['git','diff','--name-only','HEAD'],text=True).splitlines()
report = {'status':'done','summary':'Synthetic native worker completed the bounded step.',
          'files':files,'acceptance':[] if phase == 'tests' else ['Synthetic acceptance evidence '+str(i+1) for i in range(request['acceptance_count'])],
          'decisions':['token=fixture-sensitive-output'] if MODE=='redact' else [],
          'commit_message':('test' if phase=='tests' else 'feat')+': fixture ticket '+ticket}
if '--json-schema' in sys.argv:
    print(json.dumps({'type':'result','structured_output':report,'session_id':'synthetic-session','total_cost_usd':0.001}))
else:
    print(json.dumps({'type':'thread.started','thread_id':'synthetic-thread'}))
    print(json.dumps({'type':'item.completed','item':{'type':'agent_message','text':json.dumps(report)}}))
