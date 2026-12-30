#!/usr/bin/env python3
"""Imports models from another apviz subscription repository into this repository.

  merge_repo.py REPO SOURCE [--ids id1,id2] [--bump patch|minor|major] [--dry-run]

SOURCE can be:
  - a local folder of a subscription repository (contains apviz.json)
  - https://github.com/<user>/<repo>[ @branch ]  (downloaded as a tarball, no git needed)
  - https://gitlab.com/<group>/<repo>[ @branch ]

Only models that do not exist in REPO yet are added unless --bump is given, in which case
models with the same id are replaced and their version is bumped.
Copies models/<id>/resources/ and models/<id>/preview/ and brings apviz.json up to date.
"""
import argparse
import json
import os
import shutil
import sys
import tarfile
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))


def fetch_repo(url):
    u = url.split('://', 1)[1].lstrip('/')
    branch = None
    if '@' in u:
        u, branch = u.rsplit('@', 1)
    host, _, path = u.partition('/')
    host = host.lower()
    parts = path.strip('/').split('/')
    if host == 'github.com' and len(parts) == 2:
        owner, repo = parts
        repo = repo[:-4] if repo.endswith('.git') else repo
        branch = branch or 'main'
        tar_url = f'https://codeload.github.com/{owner}/{repo}/tar.gz/refs/heads/{branch}'
    elif host == 'gitlab.com' and len(parts) >= 2:
        repo = parts[-1][:-4] if parts[-1].endswith('.git') else parts[-1]
        group = '/'.join(parts[:-1])
        branch = branch or 'main'
        tar_url = f'https://gitlab.com/{group}/{repo}/-/archive/{branch}/{repo}-{branch}.tar.gz'
    else:
        sys.exit(f'unsupported repository link: {url}')
    tmp = tempfile.mkdtemp(prefix='apviz-src-')
    tgz = os.path.join(tmp, 'src.tar.gz')
    print(f'downloading {tar_url}')
    req = urllib.request.Request(tar_url, headers={'User-Agent': 'apviz-merge-repo'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(tgz, 'wb') as f:
            shutil.copyfileobj(r, f)
    except Exception as e:
        shutil.rmtree(tmp, ignore_errors=True)
        sys.exit(f'download failed: {e}')
    dst = tempfile.mkdtemp(prefix='apviz-repo-')
    try:
        with tarfile.open(tgz, 'r:gz') as t:
            members = t.getmembers()
            prefix = members[0].name.split('/')[0] + '/' if members else ''
            for m in members:
                if prefix and not m.name.startswith(prefix):
                    continue
                m.name = m.name[len(prefix):] if prefix else m.name
                if m.name:
                    t.extract(m, dst, filter='data')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return dst


def bump_version(v, level):
    base = v.split('-', 1)[0]
    parts = base.split('.')
    try:
        nums = [int(x) for x in parts]
    except ValueError:
        return v + '-new'
    while len(nums) < 2:
        nums.append(0)
    if level == 'major':
        nums = [nums[0] + 1] + [0] * (len(nums) - 1)
    elif level == 'minor':
        nums[1] += 1
        nums = nums[:2] + [0] * (len(nums) - 2)
    else:
        nums[-1] += 1
    return '.'.join(str(n) for n in nums)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('repo')
    p.add_argument('source')
    p.add_argument('--ids', default='', help='comma separated model ids to import (default: all missing)')
    p.add_argument('--bump', choices=['patch', 'minor', 'major'], help='replace existing models and bump their version')
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args()

    src = a.source
    tmpdir = None
    if src.startswith(('http://', 'https://')):
        tmpdir = fetch_repo(src)
        src = tmpdir
    manifest = os.path.join(src, 'apviz.json')
    if not os.path.isfile(manifest):
        sys.exit(f'no apviz.json in source: {src}')
    srcj = json.load(open(manifest, encoding='utf-8'))
    dst_manifest = os.path.join(a.repo, 'apviz.json')
    dstj = json.load(open(dst_manifest, encoding='utf-8'))
    have = {m['id']: m for m in dstj['models']}
    wanted = [s.strip() for s in a.ids.split(',') if s.strip()]

    for m in srcj['models']:
        mid = m['id']
        if wanted and mid not in wanted:
            continue
        if mid in have:
            if not a.bump:
                print(f'skip {mid}: already in this repository (use --bump to replace)')
                continue
            level = a.bump
        else:
            level = None
        entry = {
            k: m[k] for k in ('id', 'name', 'version', 'author', 'description', 'changes', 'requires')
            if k in m
        }
        entry['root'] = m.get('root', f'models/{mid}/resources')
        entry['pictures'] = m.get('pictures', f'models/{mid}/preview')
        entry['requires'] = {k: v for k, v in entry['requires'].items() if v is not None}
        if m.get('shot_titles'):
            entry['shot_titles'] = m['shot_titles']
        if level:
            entry['version'] = bump_version(m['version'], level)
        print(f'{"replace" if level else "add"} {mid}: {entry["name"]} {m["version"]}'
              + (f' -> {entry["version"]}' if level else ''))
        if a.dry_run:
            continue
        for folder in ('resources', 'preview'):
            rel = entry['root'] if folder == 'resources' else entry['pictures']
            s = os.path.join(src, m.get('root' if folder == 'resources' else 'pictures', f'models/{mid}/{folder}'))
            d = os.path.join(a.repo, rel)
            if os.path.isdir(s):
                shutil.rmtree(d, ignore_errors=True)
                shutil.copytree(s, d)
        if level:
            dstj['models'][[i for i, x in enumerate(dstj['models']) if x['id'] == mid][0]] = entry
        else:
            dstj['models'].append(entry)

    if a.dry_run:
        if tmpdir and os.path.isdir(tmpdir):
            shutil.rmtree(tmpdir, ignore_errors=True)
        print('dry run, nothing written')
        return
    open(dst_manifest, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(dstj, ensure_ascii=False, indent=1) + '\n'
    )
    subprocess_run = __import__('subprocess').run
    subprocess_run([sys.executable, os.path.join(HERE, 'pack.py'), a.repo], check=True)
    if tmpdir and os.path.isdir(tmpdir):
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    main()
