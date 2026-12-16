#!/usr/bin/env python3
"""Repo checks: files parse, and nothing here can write to a drive."""
import ast, json, pathlib, sys, tomllib

root = pathlib.Path(__file__).resolve().parent.parent
fail = []

# telegraf config parses as TOML and only reads holding registers
conf = tomllib.loads((root / 'telegraf/subdrive.conf').read_text())
for inp in conf['inputs']['modbus']:
    for req in inp.get('request', []):
        if req.get('register') != 'holding':
            fail.append('telegraf: unexpected register type %r' % req.get('register'))

# the dashboard is valid JSON and uses the datasource variable only
dash = json.loads((root / 'grafana/pump.json').read_text())
for p in dash['panels']:
    for t in p.get('targets', []):
        if t.get('datasource', {}).get('uid') != '${datasource}':
            fail.append('dashboard: panel %r has a fixed datasource' % p['title'])

# the probe tool only ever sends function 03/04
src = (root / 'tools/mbprobe.py').read_text()
tree = ast.parse(src)
consts = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and any(getattr(t, 'id', '') == 'READ_FUNCTIONS' for t in n.targets)]
if not consts or ast.literal_eval(consts[0].value) != (3, 4):
    fail.append('mbprobe: READ_FUNCTIONS must be exactly (3, 4)')
for bad in ('0x05', '0x06', '0x0f', '0x10', ', 5,', ', 6,', ', 15,', ', 16,'):
    if bad in src.lower():
        fail.append('mbprobe: suspicious write function code %r' % bad)

if fail:
    print('\n'.join(fail))
    sys.exit(1)
print('ok')
