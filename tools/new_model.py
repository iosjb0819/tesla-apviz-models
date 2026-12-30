#!/usr/bin/env python3
"""Adds a skeleton entry for a model into apviz.json.

  new_model.py REPO ID NAME --car MODEL_3 --base SHA256[,SHA256...]
               [--author NAME] [--version 1.0] [--description TEXT] [--changes TEXT]

The entry gets id, name, version, author, texts, requires, root and pictures.
After that put the model's files under models/<id>/resources/ and run pack.py.
"""
import argparse
import json
import os
import sys

DEFAULT_DESC = '两句话以内：是什么车，有哪些动作。'
DEFAULT_CHANGES = '首版。'


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('repo')
    p.add_argument('id')
    p.add_argument('name')
    p.add_argument('--car', default='MODEL_3', help='car id(s), e.g. MODEL_3 or MODEL_Y (default: MODEL_3)')
    p.add_argument('--base', required=True, help='SHA-256 of the stock ap_visualization.zip tested with, comma separated')
    p.add_argument('--author', default='')
    p.add_argument('--version', default='1.0')
    p.add_argument('--description', default=DEFAULT_DESC)
    p.add_argument('--changes', default=DEFAULT_CHANGES)
    a = p.parse_args()

    if not a.id.isalnum() or not a.id.islower():
        sys.exit('id must be lowercase letters and digits only, e.g. rb22')
    path = os.path.join(a.repo, 'apviz.json')
    if os.path.isfile(path):
        j = json.load(open(path, encoding='utf-8'))
    else:
        j = {'format': 1, 'models': []}
    if any(m.get('id') == a.id for m in j['models']):
        sys.exit(f'model "{a.id}" already exists in {path}')

    home = f'models/{a.id}'
    bases = [s.strip() for s in a.base.split(',') if s.strip()]
    if not bases or any(len(b) != 64 for b in bases):
        sys.exit('--base must be one or more 64-char SHA-256 hex strings')
    cars = [c.strip() for c in a.car.split(',') if c.strip()]
    entry = {
        'id': a.id,
        'name': a.name,
        'version': a.version,
        'author': a.author,
        'description': a.description,
        'changes': a.changes,
        'requires': {'cars': cars, 'base_sha256': bases},
        'root': f'{home}/resources',
        'pictures': f'{home}/preview',
    }
    j['models'].append(entry)
    os.makedirs(os.path.join(a.repo, home, 'resources'), exist_ok=True)
    os.makedirs(os.path.join(a.repo, home, 'preview'), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(json.dumps(j, ensure_ascii=False, indent=1) + '\n')
    print(f'entry "{a.id}" added: author/description/changes can be edited in {path}')
    print(f'next: put files under {home}/resources/ and run: python tools/import_model.py . {a.id} <package.zip>')


if __name__ == '__main__':
    main()
