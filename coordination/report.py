"""Offline Project POY handoff helper. No network, mail, git or job submission."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import sys

ROLES = ('euler', 'ribeiro')
STATUS = ('complete', 'blocked', 'counterexample', 'inconclusive')
FIELDS = ('hypothesis', 'method', 'observation', 'evidence', 'reproduce',
          'counterevidence', 'uncertainty', 'opinion', 'decision_requested')
ID = re.compile(r'E[0-9]{2,}-[0-9]{2,}')
SHA = re.compile(r'[0-9a-f]{40}(?:[0-9a-f]{24})?')


def template(role, batch, base):
    if not ID.fullmatch(batch) or not SHA.fullmatch(base):
        raise ValueError('expected E01-01 style ID and full lowercase base SHA')
    return dict(version=1, batch=batch, role=role, base=base, revision='',
                utc='', status='', coverage=[], cpu_seconds=None, gpu_seconds=None,
                model_turns=None, **dict.fromkeys(FIELDS, ''))


def validate(data):
    if not isinstance(data, dict) or data.get('role') not in ROLES:
        raise ValueError('invalid worker')
    expected = template(data['role'], data.get('batch', ''), data.get('base', ''))
    if set(data) != set(expected) or data['version'] != 1:
        raise ValueError('schema mismatch')
    if not SHA.fullmatch(data['revision']) or data['status'] not in STATUS:
        raise ValueError('invalid tested revision or status')
    dt.datetime.strptime(data['utc'], '%Y-%m-%dT%H:%M:%SZ')
    coverage = data['coverage']
    if (not isinstance(coverage, list) or not coverage or
            any(k not in ('A', 'B', 'C', 'shared') for k in coverage)):
        raise ValueError('supply architecture IDs or shared')
    for name in ('cpu_seconds', 'gpu_seconds', 'model_turns'):
        if type(data[name]) is not int or data[name] < 0:
            raise ValueError(f'{name} must be a nonnegative integer')
    for name in FIELDS:
        value = data[name]
        if (not isinstance(value, str) or not 1 <= len(value.strip()) <= 500
                or not value.isprintable()):
            raise ValueError(f'{name} must be one printable line, 1–500 characters')
    return data


def render(records, mail=False):
    if not 1 <= len(records) <= 2:
        raise ValueError('use one report per role')
    for row in records:
        validate(row)
    if len({(d['batch'], d['base']) for d in records}) != 1:
        raise ValueError('batch or base mismatch, reconcile before comparing')
    if len({d['role'] for d in records}) != len(records):
        raise ValueError('duplicate role')
    batch = records[0]['batch']
    if mail:
        lines = [f'Subject: [POY] {batch} research update', '']
    else:
        lines = [f'# Review {batch}', f"Base {records[0]['base']}"]
    missing = set(ROLES) - {d['role'] for d in records}
    if missing:
        lines.append('Awaiting ' + ', '.join(sorted(missing)))
    for d in sorted(records, key=lambda x: x['role']):
        lines.extend(['', (' ' if mail else '## ') + d['role'] + ' / ' + d['status']])
        url = 'https://github.com/plumsirawit/project-poy/commit/' + d['revision']
        lines.append(url)
        if mail:
            lines.extend([d['opinion'], d['decision_requested']])
        else:
            lines.append(d['utc'] + ' / ' + ', '.join(d['coverage']))
            for key in FIELDS:
                lines.append('- ' + key.replace('_', ' ').capitalize() + ' — ' + d[key])
    if not mail:
        cpu, gpu, turns = (sum(d[k] for d in records) for k in
                           ('cpu_seconds', 'gpu_seconds', 'model_turns'))
        lines.extend(['', f'Reported CPU {cpu}s / GPU {gpu}s / model turns {turns}'])
        if batch == 'E01-01' and (cpu > 3600 or gpu or any(
                d['cpu_seconds'] > 1440 or d['model_turns'] > 2 for d in records)):
            lines.append('REVIEW REQUIRED — initial worker allocation exceeded')
        lines.append('Decision pending. This digest grants no authority to continue.')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    new = sub.add_parser('new')
    new.add_argument('role', choices=ROLES)
    new.add_argument('batch')
    new.add_argument('base')
    for action in ('check', 'digest', 'email'):
        sub.add_parser(action).add_argument('files', nargs='+', type=Path)
    args = parser.parse_args()
    if args.action == 'new':
        print(json.dumps(template(args.role, args.batch, args.base), indent=2))
    else:
        result = render([json.loads(p.read_text(encoding='utf-8')) for p in args.files],
                        args.action == 'email')
        print('Format OK. Review content and resource use separately.'
              if args.action == 'check' else result)


if __name__ == '__main__':
    try:
        main()
    except (OSError, TypeError, ValueError) as exc:
        sys.exit(f'Invalid report: {exc}')
