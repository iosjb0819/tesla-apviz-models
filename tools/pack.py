#!/usr/bin/env python3
"""Fills in and checks the apviz.json of a model repository.

  pack.py REPO           reads REPO/apviz.json, writes sizes and SHA-256 of all files and pictures into it,
                         and which of the car's own files the model uses ("needs")
  pack.py --check REPO   changes nothing, fails if it is not up to date

You write id, name, version, texts and "requires"; "root" is the folder whose content has the paths of
ap_visualization.zip, "pictures" the folder with spin_*.jpg and shot_*.jpg, "shot_titles" their captions.
"""
import hashlib
import json
import os
import re
import sys
import zlib

TITLES = {
    'shot_lights': '大灯',
    'shot_brake': '刹车',
    'shot_turn': '转向',
    'shot_reverse': '倒车',
    'shot_doors': '车门',
    'shot_flaps': '前后备箱',
    'shot_closed': '关闭状态',
    'shot_open': '开门',
    'shot_side': '侧面',
    'shot_top': '俯视',
    'shot_wheel': '车轮',
}


def entry(repo, path, name=None):
    data = open(os.path.join(repo, path), 'rb').read()
    return {'path': name or path, 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def needs(root, files):
    """What scenes, materials and scripts of the model load that it does not bring itself."""
    have, out = set(files), set()
    for f in files:
        if f.endswith(('.import', '.stex')):
            continue
        full = os.path.join(root, f)
        if not os.path.isfile(full):
            continue
        for r in re.findall(rb'res://([\w./ -]+\.\w+)', open(full, 'rb').read()):
            r = r.decode()
            if r not in have and r + '.import' not in have:
                out.add(r)
    return sorted(out)


def fill(repo, m):
    for k in ('id', 'name', 'version', 'root'):
        if not m.get(k):
            sys.exit(f'"{k}" is missing')
    if not m.get('requires', {}).get('base_sha256'):
        sys.exit('"requires"."base_sha256" is missing: the SHA-256 of the car\'s own packages it was tested with')
    root = os.path.join(repo, m['root'])
    if not os.path.isdir(root):
        sys.exit(f'root folder does not exist: {m["root"]}')
    files = sorted(
        os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/')
        for d, _, fs in os.walk(root)
        for f in fs
    )
    bad = [f for f in files if not f.startswith(('Ego/', '.import/'))]
    if bad or not files:
        sys.exit(f'only files below Ego/ and .import/ are allowed: {bad or "there are none"}')
    m['files'] = [entry(repo, os.path.join(m['root'], f), f) for f in files]
    m['needs'] = needs(root, files)
    pics = m.get('pictures', 'preview')
    names = sorted(os.listdir(os.path.join(repo, pics))) if os.path.isdir(os.path.join(repo, pics)) else []
    titles = {**TITLES, **m.get('shot_titles', {})}
    m['preview'] = {
        'spin': [entry(repo, f'{pics}/{n}') for n in names if n.startswith('spin_') and n.endswith('.jpg')],
        'shots': [{'title': t, **entry(repo, f'{pics}/{k}.jpg')} for k, t in titles.items() if f'{k}.jpg' in names],
    }
    shown = [f['path'] for f in m['preview']['spin'] + m['preview']['shots']]
    m['download_size'] = sum(
        len(zlib.compress(open(os.path.join(repo, p), 'rb').read()))
        for p in shown + [os.path.join(m['root'], f) for f in files]
    )


def main():
    args = sys.argv[1:]
    check = '--check' in args
    args = [a for a in args if a != '--check']
    if len(args) != 1:
        sys.exit(__doc__)
    repo = args[0]
    path = os.path.join(repo, 'apviz.json')
    if not os.path.isfile(path):
        sys.exit(f'apviz.json not found in {repo}')
    old = open(path, encoding='utf-8').read()
    j = json.loads(old)
    j['format'] = 1
    for m in j['models']:
        fill(repo, m)
    new = json.dumps(j, ensure_ascii=False, indent=1) + '\n'
    if check and new != old:
        sys.exit('apviz.json is not up to date, run pack.py without --check')
    if not check:
        open(path, 'w', encoding='utf-8', newline='\n').write(new)
    for m in j['models']:
        print(
            f"{m['name']} {m['version']}: {len(m['files'])} files, "
            f"{sum(f['size'] for f in m['files']) / 1048576:.1f} MB, "
            f"{len(m['preview']['spin'])} + {len(m['preview']['shots'])} pictures"
        )
    print(f"OK: {len(j['models'])} model(s) in {path}")


if __name__ == '__main__':
    main()
