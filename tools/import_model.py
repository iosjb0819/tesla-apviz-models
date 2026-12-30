#!/usr/bin/env python3
"""Puts a finished model package into a model repository, as models/<id>/resources/.

  BASE=<stock ap_visualization.zip> import_model.py REPO ID PACKAGE [--preview DIR]

PACKAGE can be:
  - a complete ap_visualization.zip (stock assets + model merged), or
  - an incremental zip / folder that only contains files under Ego/ and .import/,
  - a folder with the same layout as ap_visualization.zip.

Only files under Ego/ and .import/ are taken. For a complete package it must keep every stock file
and replace at least one of them. For an incremental package at least one file must replace a stock file,
so the model would actually be shown. Files are copied with the same paths as inside ap_visualization.zip,
then pack.py is run. The entry for ID must be in apviz.json already, and requires.base_sha256 must
contain BASE's SHA-256.

--preview DIR copies spin_*.jpg and shot_*.jpg from DIR into models/<id>/preview/.
Preview pictures are not rendered here (needs Godot 3.2.2 + Xvfb, see docs/format.md).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get('BASE')


def read_package(path):
    """Returns ({relpath: (key, bytes)}, is_full_hint) where key identifies content changes."""
    files = {}
    if os.path.isdir(path):
        for d, _, fs in os.walk(path):
            for f in fs:
                full = os.path.join(d, f)
                rel = os.path.relpath(full, path).replace(os.sep, '/')
                data = open(full, 'rb').read()
                files[rel] = (hashlib.sha256(data).digest(), data)
        return files, None
    with zipfile.ZipFile(path) as z:
        bad = z.testzip()
        if bad:
            sys.exit(f'package zip is corrupt: {bad}')
        for i in z.infolist():
            if i.is_dir():
                continue
            n = i.filename
            while n.startswith('./'):
                n = n[2:]
            data = z.read(i.filename)
            files[n] = (hashlib.sha256(data).digest(), data)
    return files, None


def main():
    argv = sys.argv[1:]
    args, preview = [], None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--preview' and i + 1 < len(argv):
            preview = argv[i + 1]
            i += 2
        elif a in ('--no-pictures', '--no-preview'):
            i += 1
        else:
            args.append(a)
            i += 1
    if len(args) != 3 or not BASE:
        sys.exit(__doc__)
    repo, name, package = args
    if not os.path.isfile(BASE):
        sys.exit(f'BASE file not found: {BASE}')
    if not (os.path.isfile(package) or os.path.isdir(package)):
        sys.exit(f'package not found: {package}')
    manifest = os.path.join(repo, 'apviz.json')
    entry = next((m for m in json.load(open(manifest, encoding='utf-8'))['models'] if m['id'] == name), None)
    if not entry:
        sys.exit(f'write the entry "{name}" in {manifest} first (see tools/new_model.py)')
    home = f'models/{name}'
    if entry.get('root') != f'{home}/resources' or entry.get('pictures') != f'{home}/preview':
        sys.exit(f'"root" has to be "{home}/resources", "pictures" "{home}/preview"')
    base_sha = hashlib.sha256(open(BASE, 'rb').read()).hexdigest()
    if base_sha not in entry['requires']['base_sha256']:
        sys.exit(f'"base_sha256" does not have {base_sha} (add it to requires.base_sha256 in apviz.json)')

    with zipfile.ZipFile(BASE) as base:
        old = {i.filename: hashlib.sha256(base.read(i.filename)).digest()
               for i in base.infolist() if not i.is_dir()}
    now, _ = read_package(package)
    if not now:
        sys.exit('package is empty')
    non_ego = [n for n in now if not n.startswith(('Ego/', '.import/'))]
    is_full = bool(non_ego)
    if is_full:
        gone = [n for n in old if n not in now]
        if gone:
            sys.exit(f'not possible: files of the stock package missing, e.g. {gone[:5]}')
        changed = sorted(n for n, (h, _) in now.items() if old.get(n) != h)
    else:
        changed = sorted(now)
    bad = [n for n in changed if not n.startswith(('Ego/', '.import/')) or '..' in n.split('/')]
    if bad or not changed:
        sys.exit(f'not possible: files outside Ego/ and .import/ {bad[:5]}, {len(changed)} changed')
    replaced = [n for n in changed if n in old]
    if not replaced:
        sys.exit('not possible: nothing of the car\'s own is replaced, so the model would never be shown')

    root = os.path.join(repo, home, 'resources')
    shutil.rmtree(root, ignore_errors=True)
    os.makedirs(root, exist_ok=True)
    for n in changed:
        p = os.path.join(root, n)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(now[n][1])
    print(f'{"full" if is_full else "incremental"} package: {len(changed)} files, '
          f'{len(replaced)} of them in place of the car\'s own')

    if preview and os.path.isdir(preview):
        pdir = os.path.join(repo, home, 'preview')
        os.makedirs(pdir, exist_ok=True)
        n_copy = 0
        for f in sorted(os.listdir(preview)):
            if f.startswith(('spin_', 'shot_')) and f.endswith('.jpg'):
                shutil.copy2(os.path.join(preview, f), os.path.join(pdir, f))
                n_copy += 1
        print(f'preview: {n_copy} jpg copied from {preview}')

    subprocess.run([sys.executable, os.path.join(HERE, 'pack.py'), repo], check=True)
    print(f'preview pictures: {home}/preview/ (spin_00..71.jpg, shot_*.jpg), then run: python tools/pack.py {repo}')


if __name__ == '__main__':
    main()
